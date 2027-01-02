# Intelligence product and operations

## Install and connect

Install only the product with `uv tool install ./packages/code-intel`. Add `[semantic]` for local embedding models, `[graph]` for graph algorithms, `[http]` for a local HTTP server, or `[service]` for the team backend. The base wheel contains no agent, TUI, swarm, or model-provider SDK. Optional embedding models may download weights on first use; keyword mode does not require them.

`attocode-code-intel init --client all --project /path/to/repo` installs managed connection settings and agent guidance. Supported clients are `codex`, `claude`, and `cursor`. Use `--dry-run` to review the managed entry and instructions. Repeating installation is idempotent; unrelated settings and TOML comments remain intact. Malformed configuration is rejected before writes. Removal restores a previous entry saved by the installer and removes its instruction block when no managed connection remains:

```sh
attocode-code-intel init --client codex --remove
attocode-code-intel init --client codex --remove --remote
```

If you edited the installed entry, removal asks you to preserve those edits rather than overwriting them. The installer saves its entry history in `.attocode-intelligence-install.json` beside the client configuration. For a Claude project, the file is `.attocode/claude-install.json`, so it stays out of the project root. Keep that file private, especially when replacing an entry that contained a credential. New configurations reference environment variables for credentials.

`doctor` reads the installed configuration, initializes a real MCP session, discovers tools, verifies the selected workspace, and runs a bounded project query. Run it separately for each client and use `--remote` to check the remote entry. This verifies the generated protocol connection; enabling project trust, restarting the application, and accepting client MCP prompts remain client actions.

The server accepts `--project`, `--profile daily|full|lean`, `--no-watch`, `--watch-debounce`, and `--transport stdio|http|streamable-http|sse`.
Lean is an opt-in local profile for stdio or HTTP. Remote profiles remain daily and full.

SSE and the historical CLI commands remain compatibility paths. New installations use stdio locally and native Streamable HTTP remotely.
`--local-only` remains accepted for old invocations. The new stdio gateway always uses local files and does not load the old remote proxy configuration.

## Daily workflow and result contract

From 0.1.45, an answer without rows says what is known, for example text matches that are not checked.
See the [0.1.45 release notes](intelligence-0.1.45.md).

From 0.1.44, the background index jobs pause while a tool call runs. See the [0.1.44 release notes](intelligence-0.1.44.md).

From 0.1.43, the server accepts common wrong argument names, searches without an index, and finds more references.
0 references do not prove that a symbol is unused. See the [0.1.43 release notes](intelligence-0.1.43.md).

From 0.1.42, the opt-in stdio-to-HTTP client bridge redacts `mcp.client.streamable_http` log payloads while the bridge runs.
Typed results, protocol errors and cancellation remain unchanged. See the [0.1.42 release notes](intelligence-0.1.42.md).

From 0.1.41, service rate-limit responses report the rounded-up wait until the oldest live request expires.
Admission, configured limits, and service-only activation remain unchanged. See the [0.1.41 release notes](intelligence-0.1.41.md).

From 0.1.40, stdio and native HTTP resource discovery follow the active tool
profile. Local daily retains project and symbol templates. Local lean exposes
only guidelines. Full and remote daily/full retain all three templates. Direct
reads still enforce profile availability and repository authorization. See the
[0.1.40 release notes](intelligence-0.1.40.md).

From 0.1.39, saved raw trigram indexes are checked before first reuse after a
quiescent restart. Eligible source changes, old caches or mismatching index/map
proofs cause a rebuild. Verified unchanged caches remain reusable. Incomplete
replacements cannot be certified; persistent rebuild failures retain the existing
selective fallback scope. See the [0.1.39 release notes](intelligence-0.1.39.md)
for verification and limits.

From 0.1.38, tracked source changes in a live gateway session invalidate
previously ready trigram snapshots. Content searches rebuild before choosing
indexed or full-scan behavior; semantic prefilters refuse stale reloads.
Never-indexed behavior is preserved. If rebuilding fails, extractable-trigram
queries scan index-eligible regular text, so threshold-sensitive scope can narrow
until a rebuild succeeds. Tracking retains its existing file eligibility and
size boundaries. See the [0.1.38 release notes](intelligence-0.1.38.md).

From 0.1.37, a query normalized to one keyword token of at least three
characters retains existing file-level path candidates after a `fast_search`
content index is ready. Filename and directory tokens need not appear in raw
contents. File filters and scoring still apply; symbol/body, multi-token and
short-token policies are unchanged. The derived map is rebuilt during guarded
keyword generation/cache reload without changing persisted formats. See the
[0.1.37 release notes](intelligence-0.1.37.md).

From 0.1.36, selected local class-source search windows receive a bounded
identity check after ranking. A verified whole window uses its unique innermost
containing class; crossing or ambiguous class windows display file identity.
Order, scores, source text and window coordinates are preserved. Unavailable,
mismatching or budget-excluded source retains its previous evidence. This does
not change retrieval or establish a search-quality or speed gain. See the
[0.1.36 release notes](intelligence-0.1.36.md).

1. Bootstrap with the current task and a token budget. Check source, revision, coverage, and truncation.
2. Locate definitions using `search_symbols` and keyword or semantic search. Inspect references, dependencies, and relevant context.
3. Before changing shared code, inspect impact and test suggestions. Review explicitly selected files to avoid treating an empty Git diff as a review.
4. Local filesystem changes invalidate affected indexes automatically. Explicit notifications are available for clients and tools.
5. Record stable conventions and gotchas, recall them in later tasks, and archive outdated entries. Check entries marked stale against their current source.

`max_tokens` bounds the entire readable response, including its provenance header. MCP also returns structured data and metadata; consumers that serialize both should budget that representation separately. Coverage distinguishes a partial index from a complete one. `discovered_files` and `discovery_truncated` disclose discovery limits; `ATTOCODE_INTEL_MAX_FILES` sets the standalone selection limit (100,000 by default). The gateway retains up to eight workspaces and closes idle state when another workspace needs a slot. Zero results from an incomplete index do not establish that references or dependencies are absent. Static test suggestions and reviews do not replace running tests.

MCP tools and `POST /api/v2/operations/{tool}` use the same catalog, validation, workspace resolver, and operation gateway. `workspace` is a local root or a remote repository UUID; `revision` selects a remote branch/commit. Resources under `attocode://project/`, `attocode://symbols/`, and `attocode://learnings` accept workspace/revision query parameters and use the same authorization path.

MCP advertises a resource template only when the selected profile includes its backing tool. Local daily exposes project and symbol templates. Local lean exposes only the guidelines resource. Local full and remote daily/full retain all three templates. The guidelines resource remains available in every profile.

The daily profile is intentionally small. The full catalog preserves advanced local analysis, rules, history, reproducibility, and maintenance tools. Remote catalogs omit operations that modify snapshot files, local configuration, or local artifacts. Read operations for snapshots and pins remain available; create/restore/overlay workflows run locally. Python rule plugins are loaded only for local workspaces. `capabilities` lists tools available for the selected transport and profile.

## Self-host the team service

From the repository root:

```sh
export SECRET_KEY="$(openssl rand -hex 32)"
docker compose -f docker/code-intel/docker-compose.service.yml up --build -d
```

The default image installs `attocode-code-intel[service]` and the dashboard. Embedding dependencies are opt-in with `--build-arg ATTOCODE_INTEL_EXTRAS=service,semantic`; choose the appropriate CPU/GPU model runtime for that image. PostgreSQL stores organizations, repositories, indexing metadata, and shared knowledge. Redis coordinates workers; repository clones and detached commit snapshots share a persistent volume. Schema migrations run at API startup and abort startup on failure.

Use the dashboard to create an account and organization, connect repositories, monitor indexing, and create API keys. Organization members must have accepted invitations. API keys require `intelligence:read` or historical `read` for analysis, and `intelligence:write` or historical `write` for knowledge mutations. Empty scope lists do not grant intelligence access. User JWTs are checked against organization membership. A static legacy API key cannot access team repositories.

Remote repository registration accepts HTTP(S) and SSH Git URLs. Clients cannot bind repositories to server filesystem paths or file URLs. Local filesystem analysis uses local MCP; existing operator-managed repository paths remain readable by authorized requests.

Put the service behind HTTPS for remote use. Configure `ATTOCODE_BASE_URL` and the existing OAuth settings if using OAuth login. PostgreSQL and Redis in the compose file bind only to loopback; application traffic uses port 8080. Back up PostgreSQL and the repository volume together. Keep `SECRET_KEY` stable across restarts and consistent between API and worker. Persist model caches separately if model downloads on container replacement are undesirable.

```sh
export ATTOCODE_API_KEY="your-team-key"
attocode-code-intel init --client codex --server https://intel.example.com --repo REPOSITORY_UUID
attocode-code-intel doctor --client codex --remote
```

Remote configuration uses the separate `attocode-code-intel-remote` entry. `X-Attocode-Workspace` selects its default repository and `X-Attocode-Profile` selects `daily` or `full`. An explicit tool workspace overrides the default but always requires authorization. Detached Git worktrees identify exact commits; the server checkout is not changed. Repository symlinks that escape a snapshot are rejected. No source files are uploaded by the new local integration.

Snapshot directories are currently retained until operator cleanup. Monitor the repository volume on servers analyzing many revisions. Stop the service before pruning detached worktrees; use Git worktree commands so Git metadata stays consistent. This is a self-hosted product foundation; billing, managed hosting, and automatic storage quotas are outside this release.

## Optional HTTP cancellation

Available from 0.1.34; 0.1.33 does not include this feature.

HTTP MCP stays stateless. Enable `ATTOCODE_MCP_HTTP_CANCEL=1` on an authenticated
server to route an explicit cancellation notification to an active tool call. This is
off by default and requires service authentication or a configured `ATTOCODE_API_KEY`.

Generate a random UUID4 for each client instance and send it as
`X-Attocode-Cancellation-Id` on both the tool-call POST and cancellation POST.
Use the same credential, workspace and profile headers on both. The notification
uses the original JSON-RPC ID, preserving its string or integer type. Do not reuse
an ID within that cancellation context. Generate a new UUID4 if the client resets
its ID counter; a delayed notification cannot distinguish requests that reused an
ID in the same context. Credential or permission changes also separate routing:
new authority does not cancel a call started under the previous authority.

Example notification:

```json
{"jsonrpc":"2.0","method":"notifications/cancelled","params":{"requestId":"inspect-42"}}
```

Only tool calls participate in routing; other MCP methods keep their ordinary behavior.
Clients without that header retain ordinary stateless behavior. An invalid supplied
context receives 400 after authentication. Unknown or completed IDs have no effect;
a duplicate active ID in one context gets a JSON-RPC error. The pinned SDK may
return a cancellation error for the original call, which clients should ignore.

Routing is local to one server process: run one HTTP worker or provide affinity for
the cancellation context. There is no cross-process registry or delivery guarantee
after a process restart. Disconnecting a client is separate from explicit cancellation.
Cancellation does not undo completed writes or interrupt arbitrary synchronous work;
existing precision deadlines still apply. Limits of 256 live cancellable requests and 32
per credential/workspace/profile bound routing state; they are not server-wide quotas.

<a id="opt-in-client-cancellation-bridge-unreleased"></a>

### Opt-in client cancellation bridge

Available from 0.1.35; 0.1.34 does not include this client bridge. It is an optional
stdio-to-HTTP connection for authenticated remote servers. Existing remote
configurations still use native HTTP by default.

```sh
attocode-code-intel init --client codex --server https://your-server.example \
  --repo YOUR_REPOSITORY_ID --token-env ATTOCODE_API_KEY --http-cancellation --dry-run
```

Remove `--dry-run` to write the configuration, then restart the host's MCP server.
Claude Code and Cursor use the same flag with their respective `--client` value.
Set the named token variable in the host environment; config stores its name,
not its value. Codex forwards that variable to the stdio child through `env_vars`.
The server still requires authentication and `ATTOCODE_MCP_HTTP_CANCEL=1`, plus
one worker or affinity for the cancellation context.

The bridge owns a fresh UUID4 for each live upstream SDK session. It forwards
stdio cancellation of an active `tools/call` using the SDK's actual HTTP request
ID, preserving the credential, workspace and profile. Local and HTTP IDs may
differ. It makes one best-effort notification enqueue attempt with a one-second
budget, then preserves caller cancellation. The SDK owns the subsequent HTTP POST
and keeps its normal HTTP timeouts. A delayed notification can block later writes,
and a transport failure can close the upstream session and bridge. Delivery can
race request registration or fail; there is no acknowledgement or cancellation-latency guarantee. Existing
precision deadlines, cooperative cancellation and write limitations still apply.

The bridge forwards tools list/call, resource list/templates/read and prompt
list/get when the upstream advertises those groups. It preserves typed payloads,
metadata, cursors, structured content and errors. It does not relay sampling,
elicitation, tasks, subscriptions, change notifications or progress. Disconnects,
process restarts and cross-worker delivery have no new guarantee.

For an existing bridge entry, `doctor --client codex --remote` starts a new probe
connection; it cannot verify the host's already-running MCP session. Use
`init --client codex --remote --remove` to remove the owned entry and restore any
previous entry, subject to the existing edited-configuration check.

## Knowledge and migration

Existing local learnings and ADR SQLite databases remain usable. Different local agents use the same `.attocode` stores, with serialized operations and file locks. Team learnings and ADRs use PostgreSQL `knowledge_entries` (migration 020), with repository identity on every query, author, status, source commit, and file anchors. Changed/deleted anchors mark an entry stale without deleting it. Remote bootstrap recalls relevant shared learnings.

Local knowledge stays private until explicitly shared. `share --learning ID --server URL --repo UUID --dry-run` previews only the selected learning; omitting `--dry-run` sends it. It does not send source files. Existing server-side SQLite learnings are not silently copied into PostgreSQL: review and share selected entries from the old project path using this command. ADRs can be exported with the existing Markdown exporter and recorded through `record_adr` after review.

The dashboard and native MCP use `/api/v2/operations` for shared knowledge. Historical v1/v2 project knowledge endpoints retain their formats and use the same PostgreSQL store in service mode. New consumers should use operations; existing file-sync/watch/connect commands retain their explicitly invoked legacy upload semantics and are not installed by `init`.

The active package imports as `attocode_intel`. Old agent aliases and entry points are preserved only in the [agent archive](legacy-agent.md). The root is a development workspace for the standalone product; migrated engine tests reject imports from the archived agent. Existing global installations and local indexes are not changed by this repository transition.

## Release and evaluation

Standalone releases use `intel-v*` tags, separately from archived agent `v*` tags. CI builds the wheel, checks imports without the agent distribution, tests stdio/HTTP MCP, knowledge and repository authorization against PostgreSQL, and runs synthetic 100/1,000/10,000-file daily workflows. The evaluation emits cold/warm startup latency, lookup latency, output tokens, and dependency coverage; thresholds are explicit in the script. Results are uploaded as CI artifacts.

To run locally:

```sh
uv run pytest -c packages/code-intel/pyproject.toml --confcutdir=packages/code-intel/tests packages/code-intel/tests
uv run python packages/code-intel/evals/daily.py --sizes 100 1000 10000 --output /tmp/intelligence-eval.json
uv build --package attocode-code-intel
```

Set `TEST_DATABASE_URL` to a disposable PostgreSQL database to exercise the same SQL tests on PostgreSQL; otherwise the scoped CRUD tests use SQLite as a fast relational fixture. The dedicated CI service runs PostgreSQL and all migrations. Real Codex/Claude/Cursor application sessions should also be smoke-tested before promoting a release; protocol tests alone cannot prove client UI behavior.
