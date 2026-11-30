"""Exercise real SQL queries and Git snapshots, including cached cross-tenant requests."""

from __future__ import annotations

import asyncio
import os
import subprocess
import uuid
from contextlib import asynccontextmanager
from datetime import UTC, datetime
from types import SimpleNamespace

import pytest
from attocode_intel.api.auth.context import AuthContext
from attocode_intel.db.models import Organization, OrgMembership, Repository, User
from attocode_intel.gateway import OperationGateway
from attocode_intel.knowledge import KnowledgeEntry
from attocode_intel.remote import RemoteResolver, authorized_repo, remote_identity
from fastapi import HTTPException
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine
from sqlalchemy.ext.compiler import compiles


@compiles(JSONB, "sqlite")
def _sqlite_json(element, compiler, **kw):
    return "JSON"


@pytest.fixture
async def team(tmp_path, monkeypatch):
    engine = create_async_engine(
        os.environ.get("TEST_DATABASE_URL", "sqlite+aiosqlite:///:memory:")
    )
    tables = [
        Organization.__table__,
        User.__table__,
        OrgMembership.__table__,
        Repository.__table__,
        KnowledgeEntry.__table__,
    ]
    async with engine.begin() as conn:
        for table in tables:
            await conn.run_sync(lambda sync, table=table: table.create(sync, checkfirst=True))
    sessions = async_sessionmaker(engine, expire_on_commit=False)

    async def get_session():
        async with sessions() as session:
            yield session

    monkeypatch.setattr("attocode_intel.db.engine.get_session", get_session)
    identities, repos = [], []
    async with sessions() as session:
        for name in ("alpha", "beta"):
            root = tmp_path / name
            root.mkdir()
            (root / "helper.py").write_text(f"def {name}_only(): return 1\n")
            (root / "caller.py").write_text(
                f"from helper import {name}_only\n{name}_only()\n"
            )

            def git(*args, root=root):
                return subprocess.run(
                    ["git", "-C", str(root), *args], check=True, capture_output=True, text=True
                ).stdout.strip()

            git("init", "-b", "main")
            git("add", "helper.py", "caller.py")
            git(
                "-c",
                "user.name=Test",
                "-c",
                "user.email=test@example.com",
                "-c",
                "core.hooksPath=/dev/null",
                "commit",
                "-m",
                "fixture",
            )
            org = Organization(
                id=uuid.uuid4(), name=name, slug=f"{name}-{uuid.uuid4()}", settings={}
            )
            user = User(id=uuid.uuid4(), email=f"{uuid.uuid4()}@example.com")
            session.add_all([org, user])
            await session.flush()
            session.add(
                OrgMembership(org_id=org.id, user_id=user.id, accepted_at=datetime.now(UTC))
            )
            repo = Repository(
                id=uuid.uuid4(),
                org_id=org.id,
                name=name,
                clone_path=str(root),
                default_branch="main",
                settings={},
            )
            session.add(repo)
            identities.append(
                AuthContext(user.id, org.id, ["intelligence:read", "intelligence:write"], "api_key")
            )
            repos.append(repo)
        await session.commit()
    gateway = OperationGateway(
        profile="full",
        resolver=RemoteResolver(SimpleNamespace(git_clone_dir=str(tmp_path / "snapshots"))),
    )

    async def call(identity, repo, name, **args):
        token = remote_identity.set(identity)
        try:
            return await gateway.execute(name, {"workspace": str(repo.id), **args})
        finally:
            remote_identity.reset(token)

    yield SimpleNamespace(
        identities=identities, repos=repos, call=call, gateway=gateway, sessions=sessions
    )
    await gateway.close()
    async with sessions() as session:
        for repo in repos:
            from sqlalchemy import delete

            await session.execute(delete(KnowledgeEntry).where(KnowledgeEntry.repo_id == repo.id))
            await session.execute(delete(Repository).where(Repository.id == repo.id))
            await session.execute(delete(OrgMembership).where(OrgMembership.org_id == repo.org_id))
            await session.execute(delete(Organization).where(Organization.id == repo.org_id))
        for identity in identities:
            await session.execute(delete(User).where(User.id == identity.user_id))
        await session.commit()
    await engine.dispose()


async def test_remote_isolation_commits_and_revoked_membership(team):
    a, b = team.identities
    ra, rb = team.repos
    first, second = await asyncio.gather(
        team.call(a, ra, "symbols", path="helper.py"), team.call(b, rb, "symbols", path="helper.py")
    )
    assert "alpha_only" in first.content[0].text and "beta_only" not in first.content[0].text
    assert "beta_only" in second.content[0].text
    assert first.structuredContent["metadata"]["revision"] != "working-tree"
    # Uncommitted edits in the server checkout never enter the committed snapshot.
    from pathlib import Path

    Path(ra.clone_path, "helper.py").write_text("def secret_uncommitted(): pass\n")
    again = await team.call(a, ra, "symbols", path="helper.py")
    assert "secret_uncommitted" not in again.content[0].text
    with pytest.raises(HTTPException) as denied:
        await team.call(a, rb, "symbols", path="helper.py")
    assert denied.value.status_code == 404
    with pytest.raises(ValueError, match="inside"):
        await team.call(a, ra, "symbols", path="../../private.py")
    from sqlalchemy import delete

    async with team.sessions() as session:
        await session.execute(delete(OrgMembership).where(OrgMembership.user_id == a.user_id))
        await session.commit()
    with pytest.raises(HTTPException):
        await team.call(a, ra, "symbols", path="helper.py")


async def test_shared_knowledge_permissions_crud_and_staleness(team):
    a, b = team.identities
    ra, rb = team.repos
    created = await team.call(
        a,
        ra,
        "record_learning",
        type="convention",
        description="Keep helpers pure",
        scope="helper.py",
    )
    row = created.structuredContent["data"]
    assert row["author_id"] == str(a.user_id) and not row["stale"]
    found = await team.call(a, ra, "recall", query="helpers")
    assert found.structuredContent["data"][0]["id"] == row["id"]
    read_only = AuthContext(a.user_id, a.org_id, ["intelligence:read"], "api_key")
    with pytest.raises(HTTPException) as denied:
        await team.call(
            read_only, ra, "update_learning", learning_id=row["id"], description="changed"
        )
    assert denied.value.status_code == 403
    with pytest.raises(ValueError, match="not found"):
        await team.call(b, rb, "update_learning", learning_id=row["id"], description="cross tenant")
    updated = await team.call(
        a, ra, "update_learning", learning_id=row["id"], description="Helpers are deterministic"
    )
    assert updated.structuredContent["data"]["description"] == "Helpers are deterministic"
    from pathlib import Path

    Path(ra.clone_path, "helper.py").write_text("def alpha_only(): return 2\n")
    subprocess.run(
        [
            "git",
            "-C",
            ra.clone_path,
            "-c",
            "user.name=Test",
            "-c",
            "user.email=test@example.com",
            "-c",
            "core.hooksPath=/dev/null",
            "commit",
            "-am",
            "change",
        ],
        check=True,
        capture_output=True,
    )
    stale = await team.call(a, ra, "list_learnings")
    assert stale.structuredContent["data"][0]["stale"]
    await team.call(a, ra, "update_learning", learning_id=row["id"], status="archived")
    active = await team.call(a, ra, "list_learnings")
    assert active.structuredContent["data"] == []


async def test_empty_key_scopes_and_invitation_are_not_access(team):
    a = team.identities[0]
    repo = team.repos[0]
    with pytest.raises(HTTPException) as denied:
        await authorized_repo(str(repo.id), AuthContext(a.user_id, a.org_id, [], "api_key"))
    assert denied.value.status_code == 403
    from sqlalchemy import update

    async with team.sessions() as session:
        await session.execute(
            update(OrgMembership).where(OrgMembership.user_id == a.user_id).values(accepted_at=None)
        )
        await session.commit()
    with pytest.raises(HTTPException) as denied:
        await authorized_repo(str(repo.id), a)
    assert denied.value.status_code == 404


async def test_remote_catalog_reports_only_supported_operations(team):
    from attocode_intel.remote import remote_profile

    names = {tool.name for tool in team.gateway.catalog()}
    assert {"record_learning", "security_scan", "snapshot_list", "pin_resolve"} <= names
    assert not {"snapshot_restore", "notify_file_changed", "clear_all"} & names
    token = remote_profile.set("daily")
    try:
        daily = {tool.name: tool for tool in team.gateway.catalog(mcp=True)}
    finally:
        remote_profile.reset(token)
    assert {"recall", "record_learning", "update_learning"} <= set(daily)  # team knowledge stays
    assert "revision" in daily["semantic_search"].inputSchema["properties"]


async def test_compact_remote_inspection_and_cursor_authorization(team):
    import json
    from pathlib import Path

    from attocode_intel.output import response_tokens
    from attocode_intel.remote import remote_profile
    from sqlalchemy import delete

    a, b = team.identities
    repo = team.repos[0]
    Path(repo.clone_path, "helper.py").write_text("def alpha_only(): return 1\nalpha_only()\nalpha_only()\n")
    subprocess.run(["git", "-C", repo.clone_path, "-c", "user.name=Test", "-c", "user.email=test@example.com",
                    "-c", "core.hooksPath=/dev/null", "commit", "-am", "references"], check=True, capture_output=True)

    async def call(identity, name, **args):
        identity_token = remote_identity.set(identity)
        profile_token = remote_profile.set("daily")
        try:
            return await team.gateway.execute_mcp(name, {"workspace": str(repo.id), **args})
        finally:
            remote_profile.reset(profile_token)
            remote_identity.reset(identity_token)

    inspected = await call(a, "inspect_symbol", symbol_name="alpha_only")
    assert inspected.structuredContent is None and response_tokens(inspected) <= 2000
    content = json.loads(inspected.content[0].text)
    assert content["metadata"]["source"] == "remote"
    assert content["metadata"]["revision"] != "working-tree"
    assert content["data"]["definition"]["file_path"] == "helper.py"
    page = await call(a, "cross_references", symbol_name="alpha_only", page_size=1)
    cursor = json.loads(page.content[0].text)["data"]["next_cursor"]
    assert cursor
    with pytest.raises(HTTPException):
        await call(b, "cross_references", symbol_name="alpha_only", cursor=cursor)
    with pytest.raises(ValueError, match="inside"):
        await call(a, "inspect_symbol", symbol_name="alpha_only", file_path="../../private.py")
    async with team.sessions() as session:
        await session.execute(delete(OrgMembership).where(OrgMembership.user_id == a.user_id))
        await session.commit()
    with pytest.raises(HTTPException):
        await call(a, "cross_references", symbol_name="alpha_only", cursor=cursor)


def test_team_repository_sources_cannot_select_server_files(monkeypatch):
    from attocode_intel.api.repository_source import validate_remote_source
    monkeypatch.setattr("attocode_intel.api.deps.get_config", lambda: SimpleNamespace(is_service_mode=True))
    for source in ("/private/repository", "file:///private/repository", "../another-org/repo"):
        with pytest.raises(HTTPException):
            validate_remote_source(clone_url=source)
    with pytest.raises(HTTPException):
        validate_remote_source(local_path="/private/repository")
    validate_remote_source(clone_url="https://github.com/example/repo.git")
    validate_remote_source(clone_url="git@example.com:team/repo.git")


@pytest.fixture
def native_http_session(team, monkeypatch, tmp_path, http_cancel):
    @asynccontextmanager
    async def session():
        import httpx
        from attocode_intel.api.app import create_app
        from attocode_intel.api.auth.jwt import create_access_token
        from attocode_intel.config import CodeIntelConfig

        monkeypatch.setenv("ATTOCODE_MCP_HTTP_CANCEL", "1" if http_cancel else "0")
        config = CodeIntelConfig(
            database_url="postgresql+asyncpg://unused",
            secret_key="test-signing-key-for-native-http",
            git_clone_dir=str(tmp_path / "http-snapshots"),
        )
        app = create_app(config)
        identity = team.identities[0]
        headers = {
            "Authorization": "Bearer " + create_access_token(identity.user_id, identity.org_id),
            "X-Attocode-Workspace": str(team.repos[0].id),
            "X-Attocode-Profile": "daily",
            "X-Attocode-Cancellation-Id": str(uuid.uuid4()),
            "Accept": "application/json, text/event-stream",
        }

        # JWT and repository authorization use real components. Revocation has separate coverage.
        async def not_revoked(*args):
            return False

        monkeypatch.setattr("attocode_intel.api.auth._is_token_revoked", not_revoked)
        transport = app.state.mcp_transport
        try:
            async with (
                transport.manager.run(),
                httpx.AsyncClient(
                    transport=httpx.ASGITransport(app=app), base_url="http://testserver"
                ) as client,
            ):
                response = await client.post("/mcp/", headers=headers, json={
                    "jsonrpc": "2.0", "id": 0, "method": "initialize",
                    "params": {
                        "protocolVersion": "2025-11-25", "capabilities": {},
                        "clientInfo": {"name": "test", "version": "1"},
                    },
                })
                assert response.status_code == 200, response.text
                assert response.json()["result"]["serverInfo"]["name"] == "attocode-code-intel"
                yield client, headers, transport
        finally:
            await transport.gateway.close()

    return session


@pytest.mark.parametrize("http_cancel", [False, True])
async def test_native_http_auth_profiles_resources_and_legacy_knowledge(
    team, native_http_session, http_cancel
):
    async with native_http_session() as (client, headers, _transport):
        ra, rb = team.repos
        body = {
            "jsonrpc": "2.0",
            "id": 1,
            "method": "initialize",
            "params": {
                "protocolVersion": "2025-11-25",
                "capabilities": {},
                "clientInfo": {"name": "test", "version": "1"},
            },
        }
        assert (await client.post("/mcp/", json=body)).status_code == 401
        assert (await client.post("/mcp/", json=body, headers=headers)).status_code == 200
        body.update(id=2, method="tools/list", params={})
        tools = (await client.post("/mcp/", json=body, headers=headers)).json()["result"][
            "tools"
        ]
        assert "analyze" not in {tool["name"] for tool in tools}
        body.update(
            id=3, method="tools/call", params={"name": "symbols", "arguments": {"path": "helper.py"}}
        )
        result = (await client.post("/mcp/", json=body, headers=headers)).json()["result"]
        assert not result.get("isError"), result
        assert "alpha_only" in result["content"][0]["text"]
        body.update(
            id=4, method="resources/read",
            params={"uri": f"attocode://project/helper.py?workspace={rb.id}"},
        )
        denied = (await client.post("/mcp/", json=body, headers=headers)).json()
        assert denied["error"]["message"] == "404: Repository not found", denied
        # Old HTTP writers and the new operation readers share PostgreSQL knowledge.
        response = await client.post(
            f"/api/v1/projects/{ra.id}/learnings",
            headers=headers,
            json={"type": "convention", "description": "Shared across transports"},
        )
        assert response.status_code == 200, response.text
        response = await client.post(
            "/api/v2/operations/list_learnings", headers=headers, json={"workspace": str(ra.id)}
        )
        assert response.status_code == 200, response.text
        assert response.json()["data"][0]["description"] == "Shared across transports"
        for index, profile in enumerate(("daily", "full")):
            profile_headers = {**headers, "X-Attocode-Profile": profile}
            body.update(id=10 + index * 3, method="resources/templates/list", params={})
            response = await client.post("/mcp/", json=body, headers=profile_headers)
            templates = response.json()["result"]["resourceTemplates"]
            assert [item["uriTemplate"] for item in templates] == [
                "attocode://project/{path}{?workspace,revision}",
                "attocode://symbols/{name}{?workspace,revision}",
                "attocode://learnings{?workspace,revision}",
            ]
            body.update(id=11 + index * 3, method="resources/read",
                        params={"uri": "attocode://learnings"})
            response = await client.post("/mcp/", json=body, headers=profile_headers)
            assert "Shared across transports" in response.json()["result"]["contents"][0]["text"]
            body.update(id=12 + index * 3, method="resources/read",
                        params={"uri": f"attocode://learnings?workspace={rb.id}"})
            denied = (await client.post("/mcp/", json=body, headers=profile_headers)).json()
            assert denied["error"]["message"] == "404: Repository not found", denied
        response = await client.post(
            "/api/v2/operations/symbols",
            headers=headers,
            json={"workspace": str(ra.id), "path": 123},
        )
        assert response.status_code == 422


@pytest.mark.parametrize("http_cancel", [False, True])
@pytest.mark.parametrize("profile", ["daily", "full"])
@pytest.mark.parametrize("uri,expected", [
    pytest.param("attocode://project/helper.py", "alpha_only", id="project"),
    pytest.param("attocode://symbols/alpha_only", "caller.py", id="symbols"),
])
async def test_native_http_resource_reads_are_tenant_scoped(
    team, native_http_session, http_cancel, profile, uri, expected
):
    async with native_http_session() as (client, headers, _transport):
        headers = {**headers, "X-Attocode-Profile": profile}
        own, foreign = team.repos
        for request_id, selected in enumerate((uri, f"{uri}?workspace={own.id}"), 10):
            response = await client.post("/mcp/", headers=headers, json={
                "jsonrpc": "2.0", "id": request_id, "method": "resources/read",
                "params": {"uri": selected},
            })
            assert response.status_code == 200, response.text
            text = response.json()["result"]["contents"][0]["text"]
            assert expected in text, text
            assert "beta_only" not in text, text

        response = await client.post("/mcp/", headers=headers, json={
            "jsonrpc": "2.0", "id": 12, "method": "resources/read",
            "params": {"uri": f"{uri}?workspace={foreign.id}"},
        })
        assert response.status_code == 200, response.text
        denied = response.json()
        assert denied["error"]["message"] == "404: Repository not found", denied

        response = await client.post("/mcp/", headers=headers, json={
            "jsonrpc": "2.0", "id": 13, "method": "resources/read", "params": {"uri": uri},
        })
        assert response.status_code == 200, response.text
        text = response.json()["result"]["contents"][0]["text"]
        assert expected in text, text
        assert "beta_only" not in text, text


@pytest.mark.parametrize("http_cancel", [False, True])
@pytest.mark.parametrize("profile,reason", [
    pytest.param("unknown-profile", "profile must be daily, full or lean", id="unknown"),
    pytest.param(
        "lean", "lean is an experimental local profile; remote profiles are daily or full",
        id="remote-lean",
    ),
])
async def test_native_http_invalid_profiles_are_rejected(
    native_http_session, http_cancel, profile, reason
):
    async with native_http_session() as (client, headers, _transport):
        invalid_headers = {**headers, "X-Attocode-Profile": profile}
        requests = [
            ("tools/list", {}, "tools"),
            ("resources/templates/list", {}, "resourceTemplates"),
            ("resources/read", {"uri": "attocode://project/helper.py"}, "contents"),
        ]
        for index, (method, params, result_key) in enumerate(requests):
            body = {"jsonrpc": "2.0", "id": 20 + index * 2, "method": method, "params": params}
            response = await client.post("/mcp/", headers=invalid_headers, json=body)
            assert response.status_code == 200, response.text
            rejected = response.json()
            assert rejected["error"]["message"] == reason, rejected

            response = await client.post("/mcp/", headers=headers, json={**body, "id": body["id"] + 1})
            assert response.status_code == 200, response.text
            result = response.json()["result"][result_key]
            if method == "tools/list":
                names = {tool["name"] for tool in result}
                assert "inspect_symbol" in names
                assert "hotspots" not in names
            elif method == "resources/templates/list":
                assert [item["uriTemplate"] for item in result] == [
                    "attocode://project/{path}{?workspace,revision}",
                    "attocode://symbols/{name}{?workspace,revision}",
                    "attocode://learnings{?workspace,revision}",
                ]
            else:
                assert "alpha_only" in result[0]["text"], result
                assert "beta_only" not in result[0]["text"], result


@pytest.fixture
async def resource_selection_repo(team, tmp_path):
    root = tmp_path / "selected-repo"
    root.mkdir()

    def git(*args):
        return subprocess.run(
            ["git", "-c", "core.hooksPath=/dev/null", "-C", str(root), *args],
            check=True, capture_output=True, text=True,
        ).stdout.strip()

    (root / "helper.py").write_text("def selected_helper(): return 1\n")
    (root / "base_caller.py").write_text("from helper import selected_helper\nselected_helper()\n")
    git("init", "-b", "main")
    git("add", ".")
    git("-c", "user.name=Test", "-c", "user.email=test@example.com", "commit", "-m", "base fixture")
    base = git("rev-parse", "HEAD")
    git("switch", "-c", "resource-revision")
    (root / "helper.py").write_text(
        "def selected_helper(): return 1\n\ndef revision_only(): return 2\n"
    )
    git("add", "helper.py")
    git("mv", "base_caller.py", "revision_caller.py")
    git("-c", "user.name=Test", "-c", "user.email=test@example.com", "commit", "-m", "revision fixture")
    revision = git("rev-parse", "HEAD")
    git("switch", "main")
    repo = Repository(
        id=uuid.uuid4(), org_id=team.repos[0].org_id, name="selected-repo",
        clone_path=str(root), default_branch="main", settings={},
    )
    async with team.sessions() as session:
        session.add(repo)
        await session.commit()
    try:
        yield SimpleNamespace(repo=repo, base=base, revision=revision)
    finally:
        from sqlalchemy import delete

        async with team.sessions() as session:
            await session.execute(delete(Repository).where(Repository.id == repo.id))
            await session.commit()


@pytest.mark.parametrize("http_cancel", [False, True])
@pytest.mark.parametrize("profile", ["daily", "full"])
@pytest.mark.parametrize("resource", ["project/helper.py", "symbols/selected_helper"])
async def test_native_http_resources_select_uri_workspace_and_revision(
    native_http_session, resource_selection_repo, http_cancel, profile, resource
):
    selected = resource_selection_repo
    async with native_http_session() as (client, headers, _transport):
        headers = {**headers, "X-Attocode-Profile": profile}
        uri = f"attocode://{resource}?workspace={selected.repo.id}"
        for index, (suffix, commit, caller) in enumerate([
            ("", selected.base, "base_caller.py"),
            ("&revision=resource-revision", selected.revision, "revision_caller.py"),
            (f"&revision={selected.revision}", selected.revision, "revision_caller.py"),
        ]):
            response = await client.post("/mcp/", headers=headers, json={
                "jsonrpc": "2.0", "id": 30 + index, "method": "resources/read",
                "params": {"uri": uri + suffix},
            })
            assert response.status_code == 200, response.text
            assert "result" in response.json(), response.text
            text = response.json()["result"]["contents"][0]["text"]
            assert "selected_helper" in text, text
            assert str(selected.repo.id) in text, text
            assert commit in text, text
            assert "alpha_only" not in text and "beta_only" not in text, text
            if resource.startswith("project/"):
                assert ("revision_only" in text) == (commit == selected.revision), text
            if resource.startswith("symbols/"):
                assert caller in text, text
                other = "revision_caller.py" if caller == "base_caller.py" else "base_caller.py"
                assert other not in text, text


@pytest.mark.parametrize("http_cancel", [False, True])
async def test_native_http_overlapping_resource_reads_keep_tenant_context(
    team, native_http_session, monkeypatch, http_cancel
):
    from attocode_intel.api.auth.jwt import create_access_token

    async with native_http_session() as (client, headers, transport):
        original = transport.gateway.resolver
        barrier = asyncio.Barrier(2)

        async def overlapping_resolver(workspace, revision, name):
            await asyncio.wait_for(barrier.wait(), timeout=10)
            return await original(workspace, revision, name)

        monkeypatch.setattr(transport.gateway, "resolver", overlapping_resolver)
        second = team.identities[1]
        second_headers = {
            **headers,
            "Authorization": "Bearer " + create_access_token(second.user_id, second.org_id),
            "X-Attocode-Workspace": str(team.repos[1].id),
            "X-Attocode-Profile": "full",
            "X-Attocode-Cancellation-Id": str(uuid.uuid4()),
        }
        body = {"jsonrpc": "2.0", "id": 40, "method": "resources/read",
                "params": {"uri": "attocode://project/helper.py"}}
        async with asyncio.timeout(30):
            responses = await asyncio.gather(
                client.post("/mcp/", headers=headers, json=body),
                client.post("/mcp/", headers=second_headers, json=body),
            )
        monkeypatch.setattr(transport.gateway, "resolver", original)
        for response, own, foreign in zip(responses, ("alpha_only", "beta_only"), ("beta_only", "alpha_only")):
            assert response.status_code == 200, response.text
            assert "result" in response.json(), response.text
            text = response.json()["result"]["contents"][0]["text"]
            assert own in text and foreign not in text, text
        import json

        compact = responses[0].json()["result"]["contents"][0]["text"]
        assert json.loads(compact)["metadata"]["workspace"] == str(team.repos[0].id)
        full = responses[1].json()["result"]["contents"][0]["text"]
        assert full.startswith(f"Source: remote | Workspace: {team.repos[1].id} |"), full
        for selected_headers, foreign in ((headers, team.repos[1]), (second_headers, team.repos[0])):
            denied = await client.post("/mcp/", headers=selected_headers, json={
                **body, "id": 41,
                "params": {"uri": f"attocode://project/helper.py?workspace={foreign.id}"},
            })
            assert denied.status_code == 200, denied.text
            assert denied.json()["error"]["message"] == "404: Repository not found", denied.text
