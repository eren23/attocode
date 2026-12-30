"""The server accepts the argument names and limits that coding agents send."""
import json

import pytest
from attocode_intel.gateway import OperationGateway, create_mcp_server
from attocode_intel.output import response_tokens
from mcp import types
from mcp.shared.memory import create_connected_server_and_client_session

NAME = 'REGRESSION: the server refuses an argument name that agents send'
LIMIT = 'REGRESSION: the server refuses a low token limit'
ROOTS = 'REGRESSION: two spellings of one folder count as two projects'


@pytest.fixture(autouse=True)
def local_only(monkeypatch):
    monkeypatch.setenv('ATTOCODE_INTEL_PRECISION', 'off')
    monkeypatch.setenv('ATTOCODE_INTEL_RANKING_PROVIDER', 'off')
    monkeypatch.setenv('ATTOCODE_NL_EMBEDDING_MODE', 'none')


@pytest.fixture
def repo(tmp_path):
    root = tmp_path / 'repo'
    root.mkdir()
    (root / 'helper.py').write_text('def helper(): return 1\n\n\ndef other(): return 2\n\n\n'
                                    f'def wide(): return "{"long source line " * 60}"\n')
    (root / 'caller.py').write_text('from helper import helper\nhelper()\n')
    (root / 'test_helper.py').write_text('from helper import helper\n\n\ndef test_helper(): assert helper() == 1\n')
    return root


async def call(name, arguments, project='', roots=()):
    async def list_roots(_context):
        return types.ListRootsResult(roots=[types.Root(uri=root.as_uri()) for root in roots])

    gateway = OperationGateway(str(project), 'daily', watch=False)
    try:
        async with create_connected_server_and_client_session(
                create_mcp_server(gateway), list_roots_callback=list_roots if roots else None) as session:
            return await session.call_tool(name, arguments)
    finally:
        await gateway.close()


@pytest.mark.parametrize(('name', 'arguments', 'expected'), [
    ('inspect_symbol', {'symbol': 'helper'}, 'caller.py'),
    ('inspect_symbol', {'name': 'helper'}, 'caller.py'),
    ('inspect_symbol', {'name': 'helper', 'file': 'helper.py'}, 'caller.py'),
    ('impact_analysis', {'files': ['helper.py']}, 'caller.py'),
    ('impact_analysis', {'changed_files': 'helper.py'}, 'caller.py'),
    ('impact_analysis', {'symbol_name': 'helper', 'file_path': 'helper.py'}, 'caller.py'),
    ('suggest_tests', {'changed_files': ['helper.py']}, 'test_helper.py'),
    ('suggest_tests', {'file_path': 'helper.py'}, 'test_helper.py'),
    ('notify_file_changed', {'file_path': 'helper.py'}, 'metadata'),
    ('notify_file_changed', {'file_path': 'helper.py', 'path': 'helper.py'}, 'metadata'),
    ('symbols', {'file_path': 'helper.py'}, 'other'),
], ids=lambda value: '-'.join(value) if isinstance(value, dict) else value)
async def test_names_that_agents_send(repo, record_property, name, arguments, expected):
    result = await call(name, arguments, repo)
    record_property('is_error', str(result.isError).lower())
    assert not result.isError, NAME
    assert expected in result.content[0].text


async def test_correct_name_wins(repo):
    result = await call('inspect_symbol', {'symbol_name': 'helper', 'name': 'other'}, repo)
    assert json.loads(result.content[0].text)['data']['definition']['qualified_name'] == 'helper'


@pytest.mark.parametrize(('arguments', 'message'), [
    ({}, "'changed_files' is a required property"),
    ({'changed_files': 3}, "3 is not of type 'array'"),
    ({'symbol_name': 'helper'}, "'changed_files' is a required property"),
], ids=['missing', 'type', 'other-meaning'])
async def test_wrong_calls_get_a_short_error(repo, arguments, message):
    result = await call('impact_analysis', arguments, repo)
    assert result.isError and result.content[0].text == f'Input validation error: {message}'


@pytest.mark.parametrize(('name', 'arguments', 'ceiling'), [
    ('inspect_symbol', {'symbol_name': 'wide', 'max_tokens': 300}, 2000),
    ('notify_file_changed', {'files': ['helper.py'], 'max_tokens': 1}, 512),
])
async def test_low_token_limit_is_raised(repo, record_property, name, arguments, ceiling):
    result = await call(name, arguments, repo)
    record_property('is_error', str(result.isError).lower())
    assert not result.isError, LIMIT
    assert response_tokens(result) <= ceiling


async def test_two_spellings_of_one_folder(repo, record_property):
    alias = repo.parent / 'alias'
    alias.symlink_to(repo, target_is_directory=True)
    result = await call('inspect_symbol', {'symbol_name': 'helper'}, roots=[repo, alias])
    record_property('is_error', str(result.isError).lower())
    assert not result.isError, ROOTS
    assert 'caller.py' in result.content[0].text


async def test_two_projects_still_need_a_workspace(repo):
    second = repo.parent / 'second'
    second.mkdir()
    result = await call('inspect_symbol', {'symbol_name': 'helper'}, roots=[repo, second])
    assert result.isError and 'Multiple workspace roots' in result.content[0].text


async def test_core_tools_are_marked_for_direct_loading(repo, record_property):
    gateway = OperationGateway(str(repo), 'daily', watch=False)
    try:
        marked = {tool.name for tool in gateway.catalog(mcp=True) if (tool.meta or {}).get('anthropic/alwaysLoad')}
    finally:
        await gateway.close()
    record_property('marked', str(len(marked)))
    assert marked == {'inspect_symbol', 'impact_analysis', 'suggest_tests'}, 'REGRESSION: core tools need a tool search'
