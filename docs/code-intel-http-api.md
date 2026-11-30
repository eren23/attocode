# Code Intelligence HTTP API

The HTTP server exposes native Streamable HTTP MCP at `/mcp/` and REST operations at `/api/v2/operations/{name}`.
Native MCP and REST operations use the same operation gateway.
The endpoint tables below separately describe the existing v1/v2 REST compatibility routes.

For team deployment, read [self-hosting and migration](intelligence.md#self-host-the-team-service). For available MCP operations, use the [generated tool catalog](intelligence-tools.md).

## Quick Start

### Option 1: CLI

```bash
# Install the HTTP dependencies
uv tool install 'attocode-code-intel[http]'
# For the team backend: uv tool install 'attocode-code-intel[service]'

# Start the HTTP server for a project
attocode-code-intel --transport http --project /path/to/repo
```

The server starts at `http://127.0.0.1:8080`. Open `http://127.0.0.1:8080/docs` for interactive Swagger UI.

### Option 2: Docker

```bash
cd docker/code-intel

# Set a key before exposing the container port
export ATTOCODE_API_KEY="$(openssl rand -hex 32)"
# Point PROJECT_DIR to the repo you want to analyze
PROJECT_DIR=/path/to/repo docker compose up
```

See [Docker Deployment](#docker-deployment) for details.

### Option 3: Programmatic

```python
from attocode_intel.api.app import create_app
from attocode_intel.config import CodeIntelConfig

config = CodeIntelConfig(project_dir="/path/to/repo", host="127.0.0.1", port=8080)
app = create_app(config)

# Run with uvicorn
import uvicorn
uvicorn.run(app, host=config.host, port=config.port)
```

---

## Authentication

Authentication depends on the server mode.

| Mode | Authentication |
| --- | --- |
| Local, without `ATTOCODE_API_KEY` | Requests do not need a credential. The default bind address is loopback. |
| Local, with `ATTOCODE_API_KEY` | Protected routes require the configured static key in the `Authorization` header. |
| Service, with `DATABASE_URL` | Protected routes require a valid access JWT or service API key. A legacy static key cannot access team repositories. |

A server without authentication accepts any caller that can reach it.
The resolver accepts `Bearer <key>` and raw credentials in the `Authorization` header.
Service repository reads also require repository access. User JWTs require accepted organization membership.
Service API keys require the applicable read or write scope.

The following example uses local static-key authentication.

```bash
# Start with auth
ATTOCODE_API_KEY=my-secret-key attocode-code-intel --transport http --project /path/to/repo

# Authenticated request
curl -H "Authorization: Bearer my-secret-key" http://localhost:8080/api/v1/projects
```

---

## Configuration

Common environment variables are listed below. The CLI uses its `--host` and `--port` options for the bind address. See [self-hosting](intelligence.md#self-host-the-team-service) for team service configuration.

| Variable | Default | Description |
|----------|---------|-------------|
| `ATTOCODE_PROJECT_DIR` | `""` | Default project directory to index on startup |
| `ATTOCODE_HOST` | `127.0.0.1` | Server bind address |
| `ATTOCODE_PORT` | `8080` | Server port |
| `ATTOCODE_API_KEY` | `""` | Static key for local mode. Service mode uses JWTs or service API keys. |
| `ATTOCODE_CORS_ORIGINS` | `""` | Comma-separated allowed CORS origins. The default allows no other web origin. |
| `ATTOCODE_LOG_LEVEL` | `info` | Log level (`debug`, `info`, `warning`, `error`) |
| `ATTOCODE_RATE_LIMIT_RPM` | `300` | Base rate limit (RPM). Notify gets 10x, auth gets 0.1x |
| `WORKER_MAX_JOBS` | `10` | Max concurrent worker jobs |

---

## Rate Limiting

Rate limits are tiered by endpoint category. The base rate is controlled by `ATTOCODE_RATE_LIMIT_RPM` (default: 300 RPM):

| Category | Multiplier | Effective Default |
|----------|-----------|-------------------|
| Standard endpoints | 1x | 300 RPM |
| Notify endpoints (`/notify/*`) | 10x | 3,000 RPM |
| Auth endpoints (`/auth/*`) | 0.1x | 30 RPM |

Rate limit headers (`X-RateLimit-Limit`, `X-RateLimit-Remaining`, `X-RateLimit-Reset`) are included in every response. When exceeded, the server returns `429 Too Many Requests`.

---

## Org Isolation

In service mode, all repositories are scoped to the authenticated user's organization. API requests only return data belonging to the user's org — there is no cross-org data leakage. Org membership is established during the `connect` or registration flow.

---

## Endpoint Reference

All project-scoped endpoints use the pattern `/api/v1/projects/{project_id}/...`. Register a project first to obtain a `project_id`.

### Health

| Method | Path | Description |
|--------|------|-------------|
| `GET` | `/health` | Basic health check |
| `GET` | `/ready` | Readiness probe (checks for registered projects) |

```bash
curl http://localhost:8080/health
# {"status": "ok"}
```

### Projects

| Method | Path | Description |
|--------|------|-------------|
| `POST` | `/api/v1/projects` | Register a project |
| `GET` | `/api/v1/projects` | List all registered projects |
| `GET` | `/api/v1/projects/{id}` | Get project details |
| `POST` | `/api/v1/projects/{id}/reindex` | Trigger full reindex |

```bash
# Register a project
curl -X POST http://localhost:8080/api/v1/projects \
  -H "Content-Type: application/json" \
  -d '{"path": "/path/to/repo", "name": "my-project"}'
# {"id": "a1b2c3d4", "name": "my-project", "path": "/path/to/repo", "status": "ready", ...}

# List projects
curl http://localhost:8080/api/v1/projects
```

### Analysis

| Method | Path | Parameters | Description |
|--------|------|-----------|-------------|
| `GET` | `/{id}/map` | `include_symbols`, `max_tokens` | Token-budgeted repository map |
| `GET` | `/{id}/summary` | `max_tokens` | High-level project overview |
| `POST` | `/{id}/bootstrap` | `task_hint`, `max_tokens` | All-in-one codebase orientation |
| `GET` | `/{id}/hydration` | — | Progressive AST / embedding indexing status (JSON) |
| `GET` | `/{id}/symbols` | `path` (required) | List symbols in a file |
| `GET` | `/{id}/search-symbols` | `name` (required) | Fuzzy symbol search |
| `GET` | `/{id}/dependencies` | `path` (required) | File dependencies (forward/reverse) |
| `GET` | `/{id}/impact` | `files` (required, repeatable) | Transitive impact analysis |
| `GET` | `/{id}/cross-refs` | `symbol` (required) | Symbol cross-references |
| `GET` | `/{id}/file-analysis` | `path` (required) | Detailed single-file analysis |
| `POST` | `/{id}/dependency-graph` | `start_file`, `depth` | Dependency graph from a starting file |
| `GET` | `/{id}/hotspots` | `top_n` | Risk/complexity hotspots |
| `GET` | `/{id}/conventions` | `sample_size`, `path` | Coding conventions detection |
| `POST` | `/{id}/explore` | `path`, `max_items`, `importance_threshold` | Hierarchical directory drill-down |
| `POST` | `/{id}/security-scan` | `mode`, `path` | Security analysis |
| `POST` | `/{id}/notify` | `files` | Notify about changed files |

> All paths above are relative to `/api/v1/projects`. For example, `/{id}/map` means `/api/v1/projects/{project_id}/map`.

```bash
# Get repo map
curl "http://localhost:8080/api/v1/projects/a1b2c3d4/map?max_tokens=6000"

# Bootstrap orientation
curl -X POST http://localhost:8080/api/v1/projects/a1b2c3d4/bootstrap \
  -H "Content-Type: application/json" \
  -d '{"task_hint": "fix auth bug", "max_tokens": 8000}'

# Impact analysis
curl "http://localhost:8080/api/v1/projects/a1b2c3d4/impact?files=src/auth.py&files=src/config.py"
```

### Notify (File Changes)

| Method | Path | Description |
|--------|------|-------------|
| `POST` | `/api/v1/notify/file-changed` | Notify about changed files (202 async) |
| `POST` | `/api/v1/notify/flush` | Force-flush pending debounced notifications |
| `POST` | `/api/v1/notify/bulk-sync` | Bulk sync up to 500 files (bypasses debouncer) |
| `POST` | `/api/v1/notify/blame` | Push blame data for DB-backed blame |
| `POST` | `/api/v1/notify/commits` | Push commit metadata |

#### Idempotency

The notify endpoint supports an optional `idempotency_key` field to prevent duplicate processing:

```bash
curl -X POST http://localhost:8080/api/v1/notify/file-changed \
  -H "Content-Type: application/json" \
  -d '{"paths": ["src/app.py"], "idempotency_key": "hook-abc123"}'
```

- Keys are cached for 5 minutes (TTL). Duplicate requests within the window return `{"accepted": 0, "message": "Duplicate ..."}`.
- Empty or omitted `idempotency_key` skips deduplication.

#### Optimistic Concurrency (If-Match)

The `if_match` field enables optimistic concurrency control against the branch version counter:

```bash
curl -X POST http://localhost:8080/api/v1/notify/file-changed \
  -H "Content-Type: application/json" \
  -d '{"paths": ["src/app.py"], "branch": "main", "if_match": 42}'
```

If the branch version doesn't match, the write is rejected with a version mismatch error.

#### WebSocket Replay

WebSocket clients can pass `last_event_id` as a query parameter to replay missed events on reconnect:

```
ws://localhost:8080/ws/repos/{repo_id}/events?token=...&last_event_id=1234567890-0
```

- `last_event_id=$` (default) — receive only new events
- `last_event_id=0` — replay all available events from the stream
- `last_event_id=<specific-id>` — resume from a specific stream position

Each event includes a `_stream_id` field that clients should track for reconnection.

---

### Search

| Method | Path | Parameters | Description |
|--------|------|-----------|-------------|
| `POST` | `/{id}/search` | `query`, `top_k`, `file_filter` | Semantic search (vector + keyword RRF) |

```bash
curl -X POST http://localhost:8080/api/v1/projects/a1b2c3d4/search \
  -H "Content-Type: application/json" \
  -d '{"query": "authentication middleware", "top_k": 10}'
```

### Graph

| Method | Path | Parameters | Description |
|--------|------|-----------|-------------|
| `POST` | `/{id}/graph/query` | `file`, `edge_type`, `direction`, `depth` | BFS traversal over dependency edges |
| `POST` | `/{id}/graph/related` | `file`, `top_k` | Find structurally related files |
| `GET` | `/{id}/graph/communities` | `min_community_size`, `max_communities` | Detect file communities |
| `POST` | `/{id}/graph/context` | `files`, `depth`, `max_tokens`, `include_symbols` | Subgraph capsule with neighbors |

```bash
# BFS traversal
curl -X POST http://localhost:8080/api/v1/projects/a1b2c3d4/graph/query \
  -H "Content-Type: application/json" \
  -d '{"file": "src/core/loop.py", "edge_type": "IMPORTS", "direction": "outbound", "depth": 2}'

# Relevant context for a set of files
curl -X POST http://localhost:8080/api/v1/projects/a1b2c3d4/graph/context \
  -H "Content-Type: application/json" \
  -d '{"files": ["src/auth.py"], "depth": 1, "max_tokens": 4000}'
```

### Learning

| Method | Path | Parameters | Description |
|--------|------|-----------|-------------|
| `POST` | `/{id}/learnings` | `type`, `description`, `details`, `scope`, `confidence` | Record a learning |
| `GET` | `/{id}/learnings/recall` | `query` (required), `scope`, `max_results` | Recall relevant learnings |
| `POST` | `/{id}/learnings/{learning_id}/feedback` | `helpful` | Mark learning as helpful/unhelpful |
| `GET` | `/{id}/learnings` | `status`, `type`, `scope` | List all learnings |

> All paths above are relative to `/api/v1/projects`.

```bash
# Record a learning
curl -X POST http://localhost:8080/api/v1/projects/a1b2c3d4/learnings \
  -H "Content-Type: application/json" \
  -d '{"type": "gotcha", "description": "Config module is lazy-loaded", "scope": "src/config/"}'

# Recall learnings
curl "http://localhost:8080/api/v1/projects/a1b2c3d4/learnings/recall?query=config+loading"
```

### LSP

| Method | Path | Parameters | Description |
|--------|------|-----------|-------------|
| `POST` | `/{id}/lsp/definition` | `file`, `line`, `col` | Go-to-definition |
| `POST` | `/{id}/lsp/references` | `file`, `line`, `col`, `include_declaration` | Find all references |
| `POST` | `/{id}/lsp/hover` | `file`, `line`, `col` | Hover info (type + docs) |
| `GET` | `/{id}/lsp/diagnostics` | `file` (required) | Errors and warnings |

> All paths above are relative to `/api/v1/projects`.

```bash
# Go-to-definition
curl -X POST http://localhost:8080/api/v1/projects/a1b2c3d4/lsp/definition \
  -H "Content-Type: application/json" \
  -d '{"file": "src/auth.py", "line": 42, "col": 10}'

# Get diagnostics
curl "http://localhost:8080/api/v1/projects/a1b2c3d4/lsp/diagnostics?file=src/auth.py"
```

### Structured v2 navigation in service mode

The same LSP paths under `/api/v2/projects/{id}/lsp` return structured responses.
With a local language server, definition, references and hover report
`source: "language_server"`. For database-backed repositories, they report
`source: "symbol_index"`: only a unique declaration line with `col=0` is
supported. Database records lack column and binding information; a cursor in a
function body or an ambiguous declaration returns an explicit error instead of
an enclosing function's identity.

- Definition returns `location`; hover returns `content`, `file`, `line`, `col`.
- References returns `locations` and `total` (the delivered count), honors
  `include_declaration`, and is scoped to the selected branch. These are
  name-matched candidates, as described in `note`, not resolved semantic links.
  Returned columns are `0` (unknown); at most 500 locations are delivered and
  truncation is reported in `error`.
- Diagnostics returns the requested `file`, an empty list, `total: 0` and an
  explicit unsupported error without a language server. Empty results are not
  evidence that the file is clean.
- `/api/v2/projects/{id}/cross-refs` preserves `caller_qualified_name` from both
  local and database indexes. Empty caller names mean top-level or unattributed
  references; they do not establish a missing call edge.

These service-mode response repairs are in the current source; they are not
part of the published 0.1.6 artifact.

### Database indexing and hotspot limits

A full reindex refreshes the references for each content hash once, including
content shared by multiple paths or branches. Successful replacement removes
legacy duplicates; a failed replacement preserves the prior set and increments
`errors` in the indexing report. A successful empty extraction removes old rows.
The outer transaction controls commit; other branches using that same content
observe the committed replacement. This does not change the parser's existing
name-based reference limitations.

Incremental updates now extract Python, JavaScript and TypeScript references before
publishing each changed file's manifest entry. Extraction or insertion errors leave
that file on its prior version and increment `errors`; other successful files in the
batch can still commit. Unchanged bytes remain a no-op. Reindex old unchanged files
fully to backfill references missing from earlier versions. Rename notifications
must include both the removed and added paths; deletion removes the branch path,
not shared content used by another branch. Read/permission errors and invalid Git
refs are errors, not deletions. Cross-reference results retain distinct paths that
share content, up to the existing 500-reference response bound.

The DB-backed v2 `impact` endpoint resolves Python/JS/TS imports against the current
branch manifest, including relative paths and the existing TS/JS alias resolver.
This keeps unchanged importers connected after a target's content changes and
preserves distinct paths sharing content. It reads supported source bodies in
batches of 32 instead of relying on stale cached dependency SHAs or a first-500-file
cutoff. Work scales with the branch's supported source content; this is a correctness
tradeoff, not a latency improvement claim. Import extraction remains syntactic and
partial (`absence_proven=false`), not semantic call resolution. Other dependency-cache
consumers, including hotspots, do not acquire this current-path resolution here.

The database-backed v2 `hotspots` endpoint scores the selected branch's content
graph: both endpoints of a counted dependency must occur in its manifest.
Connectivity normalization combines the counts for the same content hash.
Identical-content paths are displayed separately with the same content-derived
metrics; they do not multiply the underlying content-graph edges. Scores remain
heuristics, and line counts remain estimates from stored byte size.

### History

| Method | Path | Parameters | Description |
|--------|------|-----------|-------------|
| `GET` | `/api/v2/projects/{id}/evolution` | `path` (required), `symbol`, `since`, `max_results` | Change history for a file or symbol |
| `GET` | `/api/v2/projects/{id}/recent-changes` | `days`, `path`, `top_n` | Recently modified files and change frequency |

```bash
# File evolution
curl "http://localhost:8080/api/v2/projects/$PROJECT_ID/evolution?path=src/auth.py&since=2026-01-01" \
  -H "Authorization: Bearer $TOKEN"

# Recent changes (last 14 days)
curl "http://localhost:8080/api/v2/projects/$PROJECT_ID/recent-changes?days=14&top_n=10" \
  -H "Authorization: Bearer $TOKEN"
```

### Cross-Repository Search

| Method | Path | Parameters | Description |
|--------|------|-----------|-------------|
| `POST` | `/api/v2/orgs/{org_id}/search` | `query`, `repo_ids`, `top_k`, `file_filter` | Semantic search across all repos in an org |

Requires service mode (Postgres + pgvector). Searches all repositories in the user's org, or a subset specified by `repo_ids`. Results are sorted globally by cosine similarity.

```bash
# Search across all repos in an org
curl -X POST "http://localhost:8080/api/v2/orgs/$ORG_ID/search" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"query": "authentication middleware", "top_k": 20}'

# Search specific repos only
curl -X POST "http://localhost:8080/api/v2/orgs/$ORG_ID/search" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"query": "database migration", "repo_ids": ["repo-uuid-1", "repo-uuid-2"], "file_filter": "*.py"}'
```

### Graph Visualization

| Method | Path | Parameters | Description |
|--------|------|-----------|-------------|
| `GET` | `/api/v2/projects/{id}/graph-viz` | `root`, `depth`, `max_nodes` | D3-compatible graph data (nodes + links + communities) |

Returns graph data in D3 force-directed format. If `root` is provided, performs BFS from that file up to `depth` hops. Otherwise returns the top files ranked by importance. Community detection data is included.

```bash
# Get full graph (top 100 files by importance)
curl "http://localhost:8080/api/v2/projects/$PROJECT_ID/graph-viz" \
  -H "Authorization: Bearer $TOKEN"

# BFS from a root file
curl "http://localhost:8080/api/v2/projects/$PROJECT_ID/graph-viz?root=src/api/app.py&depth=3&max_nodes=50" \
  -H "Authorization: Bearer $TOKEN"
```

### Metrics

| Method | Path | Parameters | Description |
|--------|------|-----------|-------------|
| `GET` | `/api/v1/metrics` | `format` (`json` or `prometheus`) | Aggregated query and performance metrics |

Unauthenticated endpoint for monitoring infrastructure. See the [Observability guide](guides/observability.md) for details.

```bash
# JSON format
curl http://localhost:8080/api/v1/metrics

# Prometheus text exposition format
curl "http://localhost:8080/api/v1/metrics?format=prometheus"
```

### Service Mode Endpoints

These endpoints provide DB-backed capabilities for remote repos (no local git clone required). Available only in service mode (Postgres + Redis).

| Method | Path | Description |
|--------|------|-------------|
| `GET` | `/api/v2/projects/{id}/diff?from=X&to=Y` | Branch diff with line-level hunks (DB-backed) |
| `GET` | `/api/v2/projects/{id}/blame/{path}` | Blame data (DB-backed for remote repos) |
| `POST` | `/api/v2/projects/{id}/security-scan` | Security scan (DB-backed for remote repos) |
| `POST` | `/api/v1/repos/{repo_id}/branches/merge` | Merge branch overlay |
| `GET` | `/api/v2/projects/{id}/commits` | Commit log (DB-backed) |
| `GET` | `/api/v2/projects/{id}/commits/{sha}` | Commit detail with changed files |

```bash
# Branch diff with line-level hunks
curl "http://localhost:8080/api/v2/projects/$PROJECT_ID/diff?from=main&to=feature/auth" \
  -H "Authorization: Bearer $TOKEN"

# Blame for a file
curl "http://localhost:8080/api/v2/projects/$PROJECT_ID/blame/src/app.py" \
  -H "Authorization: Bearer $TOKEN"

# Merge a branch
curl -X POST "http://localhost:8080/api/v1/repos/$REPO_ID/branches/merge" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"source_branch": "feature/auth", "target_branch": "main", "delete_source": true}'

# Commit log
curl "http://localhost:8080/api/v2/projects/$PROJECT_ID/commits" \
  -H "Authorization: Bearer $TOKEN"

# Commit detail with changed files
curl "http://localhost:8080/api/v2/projects/$PROJECT_ID/commits/abc123def" \
  -H "Authorization: Bearer $TOKEN"
```

---

## Docker Deployment

The `docker/code-intel/` directory contains a ready-to-use Docker setup.

### Build and Run

```bash
cd docker/code-intel

# Set a key before exposing the container port
export ATTOCODE_API_KEY="$(openssl rand -hex 32)"

# Analyze the current directory
docker compose up --build

# Analyze a specific project
PROJECT_DIR=/path/to/repo docker compose up --build

# Keep the same key for later starts
PROJECT_DIR=/path/to/repo docker compose up --build
```

### Volume Mounts

| Mount | Container Path | Mode | Purpose |
|-------|---------------|------|---------|
| `$PROJECT_DIR` (or `.`) | `/project` | Read-only | Source code to analyze |
| `code-intel-cache` named volume | `/project/.attocode/cache` | Read-write | Persistent analysis caches and knowledge |
| `code-intel-index` named volume | `/project/.attocode/index` | Read-write | Persistent AST index storage |

The read-only mount ensures the server cannot modify your source code. The named volumes preserve cache and index data across container restarts.

### Customizing the Port

```bash
ATTOCODE_PORT=9090 docker compose up
```

---

## OpenAPI Docs

When the HTTP server is running, interactive API docs are available at:

- **Swagger UI**: `http://localhost:8080/docs`
- **ReDoc**: `http://localhost:8080/redoc`

These are auto-generated from the route definitions and Pydantic models.

---

## Client Examples

### Python (httpx)

```python
import httpx

BASE = "http://localhost:8080/api/v1"
HEADERS = {"Authorization": "Bearer my-key"}  # omit if no auth

# Register project
r = httpx.post(f"{BASE}/projects", json={"path": "/my/repo"}, headers=HEADERS)
project_id = r.json()["id"]

# Get repo map
r = httpx.get(f"{BASE}/projects/{project_id}/map?max_tokens=6000", headers=HEADERS)
print(r.json()["result"])

# Semantic search
r = httpx.post(
    f"{BASE}/projects/{project_id}/search",
    json={"query": "error handling", "top_k": 5},
    headers=HEADERS,
)
print(r.json()["result"])
```

### JavaScript (fetch)

```javascript
const BASE = "http://localhost:8080/api/v1";
const headers = {
  "Content-Type": "application/json",
  Authorization: "Bearer my-key", // omit if no auth
};

// Register project
const res = await fetch(`${BASE}/projects`, {
  method: "POST",
  headers,
  body: JSON.stringify({ path: "/my/repo" }),
});
const { id: projectId } = await res.json();

// Get repo map
const mapRes = await fetch(
  `${BASE}/projects/${projectId}/map?max_tokens=6000`,
  { headers }
);
const { result } = await mapRes.json();
console.log(result);
```

### curl

```bash
# Full workflow: register + analyze
PROJECT_ID=$(curl -s -X POST http://localhost:8080/api/v1/projects \
  -H "Content-Type: application/json" \
  -d '{"path": "/my/repo"}' | jq -r '.id')

curl "http://localhost:8080/api/v1/projects/$PROJECT_ID/summary"
curl "http://localhost:8080/api/v1/projects/$PROJECT_ID/hotspots?top_n=10"
```

---

## Native HTTP MCP and shared operations

Connect an MCP client to `/mcp/`. Supply the credential through the client's secret or environment-variable support.
For service repositories, use these headers:

| Header | Meaning |
| --- | --- |
| `Authorization` | `Bearer <access-JWT-or-service-API-key>` |
| `X-Attocode-Workspace` | Default authorized repository UUID |
| `X-Attocode-Profile` | `daily` or `full`. Remote `lean` is unavailable. |

An explicit tool `workspace` overrides the header default. Resource URIs accept the same selection:

```text
attocode://project/helper.py?workspace=REPOSITORY_UUID&revision=BRANCH_OR_COMMIT
attocode://symbols/helper_name?workspace=REPOSITORY_UUID&revision=BRANCH_OR_COMMIT
attocode://learnings?workspace=REPOSITORY_UUID
```

URL-encode query values and resource names when needed. Omit `revision` to select the repository's configured default branch.
Service reads use committed Git snapshots. Uncommitted server-checkout edits do not enter those snapshots.
An explicit workspace still requires authorization. Template discovery follows the active profile and its backing operations.
The guidelines resource remains available in every profile.

For REST consumers, send the operation arguments as JSON. Set `ATTOCODE_TOKEN` to a service API key or access JWT.

```bash
curl --request POST 'https://intel.example.com/api/v2/operations/symbols' \
  --header "Authorization: Bearer $ATTOCODE_TOKEN" \
  --header 'Content-Type: application/json' \
  --data '{"workspace":"REPOSITORY_UUID","revision":"main","path":"helper.py"}'
```

REST operations ignore `X-Attocode-Workspace` and `X-Attocode-Profile`.
In service mode, include `workspace` in the operation body. The optional `revision` selects a branch or commit.
Read the [operation and result contract](intelligence.md#daily-workflow-and-result-contract) for validation, provenance, and analysis limits.

HTTP cancellation routing stays off by default. Its optional client context, server authentication, and process-affinity requirements remain separate.
See [HTTP cancellation](intelligence.md#optional-http-cancellation). Protocol checks do not establish native-host UI acceptance or delivery after restart.

## Differences from MCP

| Aspect | Local stdio MCP | Native HTTP MCP | REST |
| --- | --- | --- | --- |
| Invocation | MCP `tools/call` and resources | MCP methods at `/mcp/` | JSON operations at `/api/v2/operations/{name}` and compatibility routes |
| Workspace | Explicit path, client roots, or startup project | Local path or service repository UUID. Only service mode uses the header default. | Operation body or route parameters |
| Source | Local working tree | Local mode reads the working tree. Service mode reads authorized committed snapshots. | Shared operations read the local working tree or a service committed snapshot. |
| Authentication | Local process access | Server mode determines credentials | Server mode determines credentials |
| Discovery | Active MCP catalog | Active MCP catalog | Swagger `/docs` and ReDoc `/redoc` |

Legacy SSE remains a compatibility transport. New local integrations use stdio, and new remote integrations use native Streamable HTTP MCP.
## MCP Tools Reference

Tool availability depends on the profile and local/remote mode. Use the [generated tool catalog](intelligence-tools.md) and the `capabilities` operation.

---

## Phase 3a — Reproducibility & State Tracking

Phase 3a added server-side reproducibility endpoints: snapshot CRUD,
repo-scoped GC, cross-org repo move, and pin fields on every v2 search
response. This section documents those routes. For the stdio-MCP side of
the same features (and a walkthrough), see the
[Code-Intel Reproducibility Guide](guides/code-intel-reproducibility.md).

### Snapshots

Snapshots are content-addressed manifest records under the `repo_snapshots`
and `repo_snapshot_components` tables (migration 018). The manifest hash
follows an OCI v1.1 image-manifest shape so Phase 3b's OCI push/pull
adapter can ship the underlying blobs to a registry without changing the
database schema.

**Limitations in Phase 3a:** these endpoints **describe** the state but do
not yet materialize a downloadable tarball of the underlying content /
symbol / embedding blobs. Phase 3b will stitch client-side snapshot
tarballs (from the stdio `snapshot_create` tool) into these manifest
records and add a push/pull adapter.

#### POST /api/v1/orgs/{org_id}/repos/{repo_id}/snapshots

Create a snapshot record for a repo's current state. Admin-only.

**Request body** (`SnapshotCreateRequest`):

```json
{
  "name": "release-candidate-1",
  "description": "Pre-release baseline before cutover",
  "branch": "",
  "commit_oid": "",
  "dry_run": false
}
```

- `branch` — empty means "use the repo's `default_branch`". Pass a branch
  name to snapshot against a non-default branch.
- `commit_oid` — optional explicit pin to a git commit. Empty = current.
- `dry_run` — if `true`, the endpoint returns the computed manifest hash
  and components without writing to the database.

**Response (`dry_run=false`)** — `SnapshotResponse`:

```json
{
  "id": "3f0a...",
  "repo_id": "1c2d...",
  "org_id": "9e8f...",
  "branch_id": "7b6a...",
  "name": "release-candidate-1",
  "description": "Pre-release baseline before cutover",
  "manifest_hash": "1f9a2b3c4d5e6f708192a3b4c5d6e7f809102132435465768796a7b8c9d0e1f2",
  "total_bytes": 78123456,
  "component_count": 4,
  "commit_oid": null,
  "created_at": "2026-04-11T00:35:17Z",
  "components": [
    {
      "name": "content",
      "media_type": "application/vnd.attocode.content-manifest.v1+json",
      "digest": "sha256:...",
      "size_bytes": 45123456,
      "extra": {}
    },
    {
      "name": "symbols",
      "media_type": "application/vnd.attocode.symbols-manifest.v1+json",
      "digest": "sha256:...",
      "size_bytes": 0,
      "extra": {"row_count": 12842}
    },
    {
      "name": "dependencies",
      "media_type": "application/vnd.attocode.deps-manifest.v1+json",
      "digest": "sha256:...",
      "size_bytes": 0,
      "extra": {"edge_count": 4231}
    },
    {
      "name": "embeddings.bge-base-en-v1.5:v1",
      "media_type": "application/vnd.attocode.embeddings-manifest.v1+json",
      "digest": "sha256:...",
      "size_bytes": 0,
      "extra": {"row_count": 1247}
    }
  ]
}
```

Note that non-content components report `size_bytes=0` and push the
cardinality into `extra.row_count` or `extra.edge_count`. That's the Batch
A size-semantics fix — `size_bytes` always means real bytes.

**Response (`dry_run=true`)** — `SnapshotDryRunResponse`: same shape minus
the persistent `id`, with an additional `dry_run: true` field. Useful for
computing what a snapshot would contain without committing it.

#### GET /api/v1/orgs/{org_id}/repos/{repo_id}/snapshots

List snapshots for a repo (most recent first). Member auth.

**Query parameters:**

| Param | Type | Default | Notes |
|---|---|---|---|
| `limit` | int | 20 | 1 – 100 |
| `offset` | int | 0 | Standard pagination |

**Response** — `SnapshotListResponse`:

```json
{
  "snapshots": [ /* SnapshotResponse[] */ ],
  "total": 5,
  "limit": 20,
  "offset": 0,
  "has_more": false
}
```

#### GET /api/v1/orgs/{org_id}/repos/{repo_id}/snapshots/{snapshot_id}

Fetch a single snapshot with its full component list. Member auth.

**Response** — `SnapshotResponse` (same shape as the create response).

#### DELETE /api/v1/orgs/{org_id}/repos/{repo_id}/snapshots/{snapshot_id}

Delete a snapshot record. Admin-only. Returns `204 No Content`.

---

### Garbage Collection

Repo-scoped GC. Phase 3a-fix Batch A added the `repo_id` scoping —
previously `ContentStore.gc_unreferenced` and `EmbeddingStore.gc_orphaned`
issued unqualified global `DELETE`s, which was a tenancy bug. Now every
delete joins through `branches.repo_id` to the target repo.

#### POST /api/v1/orgs/{org_id}/repos/{repo_id}/gc

Run or preview GC for a repo. Member auth for `dry_run=true`, admin auth
for `dry_run=false`.

**Request body** (`GCRunRequest`):

```json
{
  "dry_run": true,
  "types": ["content", "embedding"],
  "min_age_minutes": 5,
  "embedding_min_age_minutes": 60
}
```

- `types` — empty list means "all known types". Valid values: `"content"`,
  `"embedding"`. Unknown types return 422.
- `min_age_minutes` — content entities younger than this are ignored
  (prevents GC of in-flight writes). Defaults to 5 minutes.
- `embedding_min_age_minutes` — separate age gate for embeddings (they're
  more expensive to regenerate, so the default is 60 minutes).

**Response** — `GCRunResponse`:

```json
{
  "repo_id": "1c2d...",
  "dry_run": true,
  "results": [
    {"kind": "content", "removed": 12},
    {"kind": "embedding", "removed": 3}
  ],
  "removed_total": 15
}
```

On `dry_run=true`, `removed` is a preview count. On `dry_run=false`, it's
the actual deletion count.

#### GET /api/v1/orgs/{org_id}/repos/{repo_id}/gc/stats

Non-destructive count of entities eligible for GC. Member auth. Useful for
dashboards or for deciding whether a GC run is worth scheduling.

**Response** — `GCStatsResponse`:

```json
{
  "repo_id": "1c2d...",
  "types": {
    "content": 12,
    "embedding": 3
  }
}
```

---

### Cross-org repo move

#### PATCH /api/v1/orgs/{org_id}/repos/{repo_id}

Rename a repo, retarget its `clone_url`, or move it to a different org.
Admin auth on **both** the source and target orgs (Phase 3a-fix Batch F
m4). Name uniqueness is enforced in the target org.

**Request body:**

```json
{
  "name": "renamed-repo",
  "clone_url": "https://github.com/new-owner/renamed-repo.git",
  "target_org_id": "other-org-uuid"
}
```

All three fields are optional. Passing `target_org_id` triggers the
cross-org move path; the caller must be an admin of both orgs, and no
other repo named `name` may already exist in the target org.

**Response:** the updated repo record.

---

### Pin fields on search responses

Every `/api/v2/projects/{project_id}/search` response now carries two
additional fields:

```json
{
  "query": "authentication middleware",
  "results": [ /* SearchResultItem[] */ ],
  "total": 12,
  "pin_id": "pin_1f9a2b3c4d5e6f708192",
  "manifest_hash": "1f9a2b3c4d5e6f708192a3b4c5d6e7f809102132435465768796a7b8c9d0e1f2"
}
```

- `pin_id` — a deterministic, content-addressed identifier for the index
  state this response was computed against. Format: `pin_<hex20>`.
- `manifest_hash` — the full 64-char SHA-256 of the canonical per-store
  manifest. Same hash the stdio MCP's `_stamp_pin` footer emits.

**Contract:**

- Empty strings in either field mean the pin computation failed — the
  server swallows exceptions from locked SQLite files and similar
  transient issues rather than failing the whole search. Clients should
  treat empty fields as "no pin was returned, proceed with the results
  anyway".
- A populated `pin_id` **is** persisted on the server side. In local
  mode, it's written to the bound service's
  `.attocode/cache/pins.db`, so a subsequent stdio `pin_resolve` /
  `verify_pin` call round-trips. In DB mode, pins are computed against
  the repo's stored manifest state via
  `api/routes/_pin_helper.py::build_retrieval_pin`.
- A multi-project API process serving repos A and B will mint pins into
  each repo's own `pins.db` — never cross-contaminated. This was Codex
  round-4 P2 #2; the fix threads `self._svc.project_dir` through the
  provider so `ATTOCODE_PROJECT_DIR`-based fallback can't leak pins
  across tenants.

**Using the pin fields from a client:**

```python
resp = client.post("/api/v2/projects/abc/search", json={"query": "auth"})
data = resp.json()

# Carry the pin through a multi-step agent session:
agent_context["last_pin_id"] = data["pin_id"]

# Later: verify the index hasn't drifted before re-issuing the same query
verify_resp = stdio_mcp_client.call(
    "verify_pin", {"pin_id": agent_context["last_pin_id"]}
)
```

### Implementation references

- Snapshots: `packages/code-intel/src/attocode_intel/api/routes/snapshots.py`
- GC: `packages/code-intel/src/attocode_intel/api/routes/gc.py`
- Cross-org move: `packages/code-intel/src/attocode_intel/api/routes/orgs.py::patch_repo`
- Pin helper: `packages/code-intel/src/attocode_intel/api/routes/_pin_helper.py`
- Providers: `packages/code-intel/src/attocode_intel/api/providers/db_provider.py` and
  `local_provider.py`
- Migration: `packages/code-intel/src/attocode_intel/migrations/versions/018_repo_snapshots.py`
