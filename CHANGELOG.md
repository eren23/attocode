# Changelog

Notable changes to Attocode Intelligence are recorded here; earlier entries include the archived agent.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [Intelligence 0.1.45] - 2027-01-02

### Fixed

- Find Python modules next to the importing file, `from package import module`, and Go files of the same package in `impact_analysis`.
- Use the short name when a full name has no reference, and show unchecked text matches when nothing is found.
- Show production callers before tests, and keep at least one test or dependent file at a low token limit.
- Name the checkout that an answer describes when the repository has other worktrees.
- Keep a session in the usage report when one log row has no time.

### Changed

- The server instructions say that the tools are optional, and when they help.

## [Intelligence 0.1.44] - 2026-12-31

### Fixed

- Pause the search and symbol index jobs while a tool call runs. The second call after a start no longer competes with them.

## [Intelligence 0.1.43] - 2026-12-31

### Fixed

- Find references through default exports, dynamic imports, JSX components, functions as values and inherited path aliases.
- Accept an empty language-server answer as `verified` only after that server found references in the session.
- Return matches for `fast_search`, `regex_search` and `frecency_search` with `path` when the server uses an index.
- Count two spellings of one folder as one project.
- Preserve client settings that the installer cannot read or parse. Report the path and exit with status 1.

### Changed

- Accept known wrong argument names and single values in place of lists. Raise token limits that are too low for a result.
- Scan files directly in `fast_search` when no current index exists. Repositories with more than 20,000 files still build the index.
- Mark `inspect_symbol`, `impact_analysis` and `suggest_tests` with `anthropic/alwaysLoad`. This is a trial for Claude Code.
- State that 0 references do not prove that a symbol is unused.

## [Intelligence 0.1.42] - 2026-12-02

### Fixed

- Redact `mcp.client.streamable_http` log payloads while the stdio-to-HTTP client bridge runs. Preserve severity and remove the owned filter on exit.

### Changed

- Add tests for stdio-to-HTTP client bridge lifecycle and diagnostic redaction. Add whole-second test coverage for the existing service rate-limit reset delay.

## [Intelligence 0.1.41] - 2026-12-01

### Fixed

- Report the service rate-limit delay until the oldest live request expires. Round fractional seconds up. Preserve admission and configured limits.

### Changed

- Add HTTP resource workspace/revision and tenant-context coverage. Correct HTTP installation, authentication, transport, and resource-selection guides.

## [Intelligence 0.1.40] - 2026-11-27

### Fixed

- Advertise MCP resource templates only when their backing operations belong to
  the active tool profile. Local daily retains project and symbol templates.
  Local lean advertises no templates. Full and remote daily/full retain all three.
  Guidelines remain available. Direct resource reads retain profile and
  repository authorization checks.

## [Intelligence 0.1.39] - 2026-11-20

### Fixed

- Validate saved raw trigram indexes before reuse after a quiescent restart.
  Offline tracked edits and branch switches trigger a rebuild on the first raw
  search. Check eligible paths and file identities, both index artifacts and the
  saved file map. Rebuild old or unverifiable snapshots, and avoid certifying
  incomplete replacements. Verified unchanged caches remain reusable. Ordinary
  cold builds retain best-effort behavior, and persistent replacement failures
  retain the existing selective fallback scope.

## [Intelligence 0.1.38] - 2026-11-19

### Fixed

- Refresh stale trigram search snapshots after tracked live-session source edits,
  renames, deletions and Git branch switches. Content searches rebuild before
  choosing indexed, short-query or selectivity-threshold behavior; semantic
  prefilters refuse stale reloads. Preserve never-indexed behavior and skip
  nonregular entries during index enumeration. If an optional rebuild fails,
  extractable-trigram queries conservatively scan index-eligible regular text;
  threshold-sensitive searches may have narrower scope until a rebuild succeeds.

## [Intelligence 0.1.37] - 2026-11-19

### Fixed

- Preserve existing file-path matches for one normalized keyword token of at
  least three characters after content-trigram indexing, including filenames
  such as `pyproject.toml` that need not appear in their own contents. Keep file filters, symbol/body matching, multi-token policy
  and scoring weights unchanged. Reconstruct path metadata on cache reload,
  and stop its construction when the search manager closes.

## [Intelligence 0.1.36] - 2026-11-14

### Fixed

- Selected class-source search windows now use a verified containing class name,
  or file identity when a window crosses class boundaries. Current-source
  validation happens after ranking and preserves order, scores and source
  windows, including a final blank indexed line. Unavailable or mismatching
  source retains its prior evidence; retrieval and cache identities are unchanged.

## [Intelligence 0.1.35] - 2026-11-13

### Added

- Add an opt-in stdio-to-HTTP client bridge with per-session cancellation context
  and SDK request-ID correlation. `init --http-cancellation` configures the bridge;
  existing direct HTTP defaults stay unchanged. Remote stdio doctor probes use
  the server workspace. The server cancellation flag remains off by default;
  notification enqueueing is best effort with a one-second budget. HTTP delivery
  keeps SDK timeouts and transport-failure behavior.

## [Intelligence 0.1.34] - 2026-11-12

### Added

- Authenticated HTTP servers can opt into explicit MCP cancellation with
  `ATTOCODE_MCP_HTTP_CANCEL=1` and a per-client UUID4 cancellation-context header.
  Routing is bounded and local to one process, with credential, workspace,
  profile and typed request-ID isolation. Stateless defaults stay unchanged.

### Fixed

- Cancelling a gateway navigation request now reaches its selected-symbol
  precision coroutine, restoring callbacks and pending-request state. Cancelled
  queued calls do not start work, and a running workspace stays busy until its
  worker actually finishes. Rust's five-second precision deadline, other
  languages' two-second deadline and the one-second retry cooldown are unchanged.

## [Intelligence 0.1.33] - 2026-11-10

### Fixed

- Remote settings are written to a private temporary file, flushed and replaced
  atomically. Failed writes keep previous valid config bytes; anchored directory
  operations prevent symlink redirects. Saved files have owner-only permissions.
  Linked, nonregular, malformed, invalid UTF-8 or over-1,000,000-byte existing
  config files are refused without overwriting them. Serialized output must fit
  the same limit, so saving cannot invalidate the config's own readers.

## [Intelligence 0.1.32] - 2026-11-10

### Added

- Explicit `[perl].module_roots` in `.attocode/config.toml` for conservative
  resolution over discovered workspace files. Root/lib remain the default;
  competing modules stay unresolved, and file-discovery exclusions still apply.
  Config-only changes refresh dependency caches without queuing source vectors.

### Fixed

- Saving remote settings preserves existing TOML values, including quoted Perl
  root lists and nested configuration data.

## [Intelligence 0.1.31] - 2026-11-09

### Fixed

- Default Go search uses receiver-qualified method names in keyword and source
  results, including unchanged-cache repair. Optional vector fusion preserves
  distinct definition spans and body windows, joining only an unambiguous owner.
- Future keyword/body cache formats are checked read-only before journal or
  permission changes. Metadata-only fusion keeps vector text when source-body
  search is unavailable.
- Local edit notifications retain prior vectors until a complete replacement,
  hide dirty vectors from fresh search and readiness, and remove deleted paths
  atomically. Queued edits use workspace-relative paths and preserve follow-up
  changes. Revision checks reject superseded writes; file vectors and freshness
  metadata commit together, including ordinary duplicate declarations and empty
  valid files. Notifications never initialize an optional embedding provider.
- Native Go semantic chunks retain receiver-qualified method identities, so
  methods with the same name survive optional vector indexing. Explicit index
  maintenance repairs legacy Go receiver IDs without source edits. Complete
  Go replacements are atomic and preserve old vectors on embedding failures.
- Whole-file deletion notifications retain qualified method names and method
  kinds for standalone Go receiver methods, including refresh and dirty-file
  updates. Previous-definition payloads and ordinary function/class removals
  retain their existing behavior.
- Go methods retain their explicit receiver-qualified identity and method kind
  when the receiver's type is declared in another file, including generic,
  pointer, parenthesized and Unicode receiver names. Definitions keep the
  method's own file and source range.
- Go method diffs distinguish receivers sharing a method name and report
  receiver changes as a removed method and an added method.

## [Intelligence 0.1.30] - 2026-11-09

### Fixed

- Go imports inside a declared `std` module resolve standard package paths
  through the caller's nearest owning root, restoring dependency, impact and
  import-bound test evidence. Other modules, external paths and separate
  checkouts retain their existing ownership boundaries; nested `go.mod` files,
  including empty or invalid declarations, exclude their target subtree.
- Go generic receiver methods bind to their same-file named type, including
  pointer and parenthesized receivers, while retaining written method parameter
  and result types. Type arguments cannot become owners; unsupported receiver
  shapes keep the existing standalone fallback.
- Go named types retain every declaration and alias in grouped blocks, with
  individual source ranges and documentation. Local/blank types stay out of
  module symbols. Inline interface methods, including parenthesized interfaces,
  keep their own type owner. Methods on simple named receivers, including
  pointers, bind even when written before the type declaration. Trailing comments
  do not become the next type or function's documentation.
- Go module bindings include every declared name in grouped `var`/`const`
  declarations and parenthesized blocks. Function and receiver locals, blank
  identifiers and initializer contents do not become global symbols.
- Direct and readiness-first startup validate persisted symbols against parser
  and indexer identity. Upgrades rebuild stale indexes even when source timestamps
  are unchanged; explicit forced indexing still rebuilds the complete index.
- AST diffs detect detailed parameter changes while retaining legacy parameter
  lists. Refresh updates cached source and callers for body-only edits, including
  edits with unchanged size and mtime, without inventing signature-change events.
- Go signature metadata retains grouped parameter names, written types, variadic
  component types/rest flags and result syntax for functions, receiver methods
  and interface methods. Blank and unnamed parameters introduce no binding names.
- Named C parameters retain source order and written type syntax through nested
  declarators, including pointers, arrays and callbacks. Comments, declaration
  attributes and storage class modifiers do not become types. Abstract parameter
  types, including ambiguous parenthesized syntax, do not invent names.
- Java signature metadata retains varargs parameter names, component types and
  rest flags, plus method return types and trailing array dimensions. Method
  chunks receive the complete signature; constructors keep an empty return type.
- Java call evidence retains literal `$` identifiers, including class-qualified
  calls such as `$Gson$Types.canonicalize`, with their original spelling and line.
- Published-release verification accepts an explicitly selected immutable retry
  tag and resolves release names only under `refs/tags`. A same-named branch
  cannot satisfy source provenance; original canonical tags remain required.
- Source archives exclude generated `.attocode` state while preserving the
  tracked rule fixture used by tests.
- The Registry install probe uses owned cache/config state and bounded retries
  for temporary package-version visibility failures. Other failures and wrong
  versions stop publication; attempt reports are retained.

### Added

- Four unchanged pinned Gson sources cover real Java dollar-sign declarations,
  calls, imports, selected test references and signature metadata. The native gate requires 92 cases,
  including all eight navigation checks for the added Gson workflow. Same-package
  calls without an explicit binding remain unresolved candidates.
- An unchanged pinned Redis source provides four real C parameter-signature
  witnesses, with standalone C grammar provenance and cached-restart coverage.
- An unchanged pinned CLI source provides three real Go signature witnesses,
  standalone Go grammar provenance and a complete cached restart without parsing.
  A scope witness checks that its function-local variable stays out of the global
  index before and after a cached restart.
- An unchanged pinned Go AST source checks five grouped types, 15 owned methods,
  standalone grammar identity and complete cached AST/symbol reuse without parsing.
- An unchanged pinned Go atomic source checks generic Pointer receiver ownership
  against ordinary Bool methods, including signatures and complete cache reuse.
- The same Go revision's atomic tests and standard-module declaration cover real
  dot imports, member-call syntax, import-bound test evidence and cached restart.
- Disposable Linux CI grammar caches acquire the unchanged locked 1.1.2 assets
  through the canonical upstream release API, verifying exact sizes/checksums
  after the upstream repository move. Default navigation acquisition is unchanged.

## [Intelligence 0.1.29] - 2026-11-08

### Fixed

- Perl `.t` test scripts now share the Perl language identity used by discovery,
  AST parsing and generic-parser inference. With a Perl grammar installed or
  cached, native imports and callers in these scripts participate in navigation.

### Added

- Source-pinned Carp integration checks cover a real definition, caller, importer
  and test candidate, plus scoped source inclusion through refresh and restart.
  The acquired-grammar gate now requires 83 cases, including all eight navigation
  checks within the Carp distribution workspace. Default generated-directory
  exclusions and conservative import resolution are preserved.

## [Intelligence 0.1.28] - 2026-11-06

### Changed

- Compact search summarizes duplicate lexical-index diagnostics in
  `metadata.ranking.index`, retaining readiness and coverage hints and pointing
  to the complete `data.ranking.index` record. The summary runs after evidence
  fitting and is accepted only when the serialized response stays within its
  budget and does not grow. Results, source excerpts and continuations are unchanged.

## [Intelligence 0.1.27] - 2026-11-06

### Fixed

- Namespace resolution uses a snapshot of cached file membership while building
  its index. Concurrent AST hydration could previously raise
  `RuntimeError: dictionary changed size during iteration` during symbol inspection.
  Files added or removed after the snapshot are reflected in the next namespace build.

## [Intelligence 0.1.26] - 2026-11-04

### Fixed

- Rust precision enrichment gets one shared five-second budget across server startup,
  document delivery, readiness waits and lookups. Other languages retain two seconds.
  Retries share the deadline; a longer reload still returns partial evidence.
- Cancelled language-server startup terminates the unfinished server and releases its
  owned pipes, including buffered stdin. Cleanup has a fixed 250 ms allowance, so a child
  retaining inherited pipes cannot leave the workspace worker waiting for pipe closure.
  Ordinary startup errors retain graceful shutdown.

## [Intelligence 0.1.25] - 2026-11-02

### Fixed

- Precise references for Rust are more reliable. rust-analyzer replies null to definition
  and reference requests while its file system loads after a workspace change. The client
  now asks for its `experimental/serverStatus` notification. After a null or failed reply,
  the precision check waits until the server is ready, for at most half of the remaining
  2-second deadline. After an answer (also an empty one), it does not wait, because
  rust-analyzer can answer while it reports "not ready". Servers that send no status keep
  the old retry timing.
- A null reference reply is no longer read as "0 references". Before, a resolved symbol
  with no static callers could get the status `verified` with no references when the
  server was not ready. Now it gets `no_references`, and a later request tries again.

### Security

- An `OPENAI_API_KEY` in the environment no longer sends source text to OpenAI. Before,
  when no local embedding model loaded, the embedding auto-detection selected the OpenAI
  provider only because the environment had the key. Then an explicit index call sent code
  chunks to the OpenAI API. Auto-detection now selects local providers only.
- To use OpenAI embeddings, set `ATTOCODE_EMBEDDING_MODEL=openai`. With
  `ATTOCODE_LOCAL_ONLY` (or `--local-only`), the factory refuses the OpenAI provider also
  when you select it, and semantic search uses keyword fallback. If you indexed with OpenAI
  through auto-detection, set `ATTOCODE_EMBEDDING_MODEL=openai` to keep that index.

## [Intelligence 0.1.24] - 2026-11-01

### Added

- `ATTOCODE_INTEL_RANKING_PROVIDER=openrouter` sets the hosted rerank to the settings of
  the trial: the OpenRouter endpoint, `typesafe/jev-1.13`, `OPENROUTER_API_KEY` and a
  1500 ms timeout. The remote opt-in and its workspace scope are still necessary.

### Changed

- The search guide now recommends the hosted rerank opt-in. A frozen trial with 24 short
  questions on four languages passed all 15 gates: 24 of 26 labeled files in the first five
  results against 20, no file lost, rerank p95 377 ms, $0.064 for 165 calls. The rerank stays
  off by default.

## [Intelligence 0.1.23] - 2026-11-01

### Added

- Official MCP Registry listing as `io.github.eren23/attocode-code-intel`. The
  repository has a `server.json`, the PyPI description has the ownership marker,
  and the release workflow publishes the entry after the PyPI package is verified.
- A `uvx attocode-code-intel` quick start and a generic client configuration in the
  package README.

### Fixed

- The opt-in SystemOne rerank accepts a dated snapshot of the pinned model, for
  example `typesafe/jev-1.13-20260917` for `typesafe/jev-1.13`. Before this fix,
  every hosted OpenRouter call fell back to the unreranked order. Any other model
  name is still rejected. Rerank stays off by default.

## [Intelligence 0.1.22] - 2026-10-31

### Added

- Opt-in discovery budget: set `ATTOCODE_INTEL_DISCOVERY_MAX_FILES` to an integer
  from 1 through 100,000. The default stays 50,000 files. Discovery looks for one
  more eligible file to report actual truncation, and search uses the reported
  discovery result instead of a fixed 50,000-file assumption.

### Fixed

- `ATTOCODE_FLAG_CONFIDENCE=llm` and LLM rule synthesis work from a PyPI install.
  The LLM client is now part of `attocode_intel` instead of the development-only
  `eval` package. A test rejects shipped imports of `eval` or archived agent packages.

### Changed

- The source distribution no longer includes `evals/` study designs and results;
  they remain in the tagged Git repository. Unused internal recursive-context
  code is removed.

## [Intelligence 0.1.21] - 2026-10-31

### Fixed

- Preserve configured search discovery coverage across fresh and reopened indexes;
  report the actual supplied context limit with its completed discovery generation.
- Route OCaml `.mli` files to the interface grammar and retain signature symbols.
- Exclude Go/Rust comment and literal decoys after native parse failures, preserve
  bounded declaration spans and label heuristic definitions and calls as regex.

### Evaluation maintenance

- Cover acceptance on the final line of the existing 500-line fallback window,
  both at file start and after preceding source. Native limits, dependencies,
  ranking and the 50,000-file discovery safety ceiling remain unchanged.

## [Intelligence 0.1.20] - 2026-10-29

### Fixed

- Retain native OCaml and Perl call candidates and OCaml static open-module paths.
  Offer conservative OCaml, Perl and Crystal workspace import candidates while
  preserving ambiguity, physical source paths and existing parser/source policies.

### Evaluation maintenance

- Verify scoped Perl inclusion and explicitly source-built Crystal grammars in CI.
  Require exact unskipped optional coverage and reject Python import-root aliases
  as physical optional-language targets. Preserve the causal failures and 406-case
  corrected qualification; keep 384 preflight and 397 required regressions.

## [Intelligence 0.1.19] - 2026-10-25

### Fixed

- Restore compact-search snippet text into spare serialized response space after
  fitting the complete page. Preserve existing hits, visible excerpts, source
  coordinates, provenance and continuations; bound extra fitting work globally.
  Ranking, retrieval and response limits remain unchanged.

### Evaluation maintenance

- Preserve the optional local file-context search development comparison and reject
  its candidate: one distinct visible-file gain per round misses the two-file,
  two-repository guard, with excerpt losses and ordinary-control snippet changes.
  Keep validation unissued and remove that candidate; its comparison restored
  the product to the then-published 0.1.18 baseline.
  Retain the original import abort, approved corrected launch and all raw evidence.

## [Intelligence 0.1.18] - 2026-10-24

### Fixed

- Publish ready after a failed snapshot restore is followed by a complete fallback
  rebuild. Require actual full parse/reference counts; incomplete recovery and
  minimal initialization keep their existing guards. Preserve a healthy checkpoint
  and avoid redundant background hydration after successful recovery.

### Evaluation maintenance

- Preserve the single-rebuild restart comparison and reject the candidate.
  Matched Cockroach median restart 28.62→26.72s
  (ratio 0.933, short of the required 10% reduction); every restart round
  is faster and cold ratio is 1.012. All parsing,
  source, repair and cache guards remain; preserve original evidence and retire
  temporary trial wiring. Product source remains unchanged.

- Measure unchanged-engine startup stages without profiling. Persisted index load
  takes 3.75 seconds and repair 6.48 seconds within a 14.27-second restart
  initialization task; encoding is 1.07 seconds inside repair. Preserve raw clocks,
  source and failure controls, then retire instrumentation. No speedup is adopted.
- Preserve the bounded snapshot JSON trial and reject its serializer candidate
  after missing the frozen 10% median and every-round restart guards. Product
  and validation policy remain unchanged.

- Isolate Cockroach restart costs with one source-bound online diagnostic.
  Snapshot repair and repeated bounded AST summary encoding dominate the
  initialization profile; retain raw task profiles, failure controls and
  separate process/harness clocks. Retire temporary instrumentation without
  changing product behavior or claiming an unprofiled speed improvement.

## [Intelligence 0.1.17] - 2026-10-23

### Fixed

- Allow a later explicit symbol inspection to recover from a failed selected-file
  native parse after a one-second cooldown. Immediate repeats remain bounded;
  source/parser guards, the 100 ms parse limit and Rust precision limits remain.

### Evaluation maintenance

- Resolve returned source aliases through the pinned fixture inventory before
  checking their hashes. Reject escaped, missing, cyclic and invalid traversal
  targets; retain complete raw observations when admission fails.
- Preserve the incomplete file-coverage study and omit its ranking candidate.
  Full-navigation readiness controls now require exact parse/reference counts.
- Complete a matched Cockroach restart comparison after validating each physical
  continuation route. The fingerprint shortcut misses its adoption threshold
  (36.67→35.60 seconds median restart, required ratio ≤0.75) and is omitted.
  Retain full-readiness admission, routing controls and both attempt archives.
- Complete the corrected file-coverage comparison: 438 pages yield one distinct
  judged-file gain per round (required two), zero judged losses and 30 changes
  to exact-question controls. Reject and remove the candidate; the 24 reserved
  validation questions remain unissued. Preserve the raw/source evidence.

## [Intelligence 0.1.16] - 2026-10-23

### Maintenance and verification

- Build the Docker package in a separate stage and restrict the build context.
  A same-runner comparison reduced the image by 103,270,811 bytes (11.7%) with
  equivalent installed files, dependencies and runtime contracts. A reviewed
  5% growth guard now runs in CI.
- Maintain bounded online diagnostics with durable raw responses, explicit
  source decoding and coordinates, selected-engine checks and first-failure
  stopping. Preserve incomplete and rejected attempts.
- Reduce resource-observer traversal overhead and count directory symlinks
  themselves without following targets. A pinned source-only counter comparison
  measures 153→54 ms median CPU time; resource caps and sampling are unchanged.
- The fresh contiguous-preview candidate is rejected: no judged gains, twelve
  excerpt losses and six exact-control changes. The new restart comparison stops
  incomplete on baseline reference differences, before any candidate benchmark
  phase. Neither optimization ships.
- Twelve fresh OCaml and six Rust diagnostics pass their recorded contracts;
  the historical intermittent causes remain open. Parser limits and recovery
  policy are unchanged.
- Verify candidate installs and actual PyPI upgrades from 0.1.15 on GitHub runners.

### Fixed

- Break equal symbol-search scores by source location before applying the result
  limit, so index insertion and process hash order cannot change a tied page.
- Exclude archived evaluation results from source distributions to keep package
  growth within the existing release-verification size limit.

## [Intelligence 0.1.15] - 2026-10-22

### Fixed — Language-server diagnostics

- Drain each language server's stderr stream through one owned task. Competing
  readers could steal diagnostic output or terminate the drain with a concurrent
  read error. Protocol requests, readiness deadlines and recovery policy are
  unchanged; this is not an established fix for intermittent Rust null replies.

### Fixed — Native parser isolation

- Keep cached native parsers separate for each thread. A worker parsing a new
  document can no longer resume another worker's timed-out parser state before
  its reset. The 100 ms parse limit and existing recovery behavior are unchanged.

### Fixed — Bounded precision recovery

- Continue recovery after unresolved native definition/reference replies even
  when the static index has no callers. Preserve the existing two-second deadline,
  four-attempt cap, resolved unused-symbol fast path and partial failure results.

### Diagnostics and verification

- Retain bounded Rust startup/protocol/stderr history and the first failure stage
  in CI without adding a competing reader or changing production requests.
- Run maintained candidate clean/0.1.14-upgrade verification on GitHub runners.
  After publication, verify the actual PyPI wheel/sdist and installed identities
  on a runner; retain reports and logs, including unsuccessful attempts.
- Historical intermittent Rust/OCaml causes remain unproven. Ranking defaults
  and dependency versions are unchanged; no restart-speed gain is claimed.

## [Intelligence 0.1.14] - 2026-10-22

### Fixed — Local parsing and navigation

- Record bounded native grammar failures separately from syntax errors. An
  explicitly selected missing definition gets one recovery attempt for its
  unchanged source and parser generation; failed recovery reports partial
  evidence and the existing file-refresh command. Recovered navigation is
  published only for the same complete workspace generation.
- Exclude failed reference parses from reusable AST summaries, so reopening can
  repair degraded references. Bind reusable navigation to extractor identity.
- Recover guarded Elixir definitions and ignore declaration heads as calls while
  preserving guard/body calls;
  prevent ordinary Ruby calls and dynamic `require_relative` expressions from
  becoming fabricated import paths.

### Diagnostics and verification

- Doctor reports the configured executable, version returned by its new server
  connection, and the limit that this probe cannot verify an existing host session.
- Add a maintained candidate/published release verifier with isolated clean and
  upgrade installs, installed-file hashes and bounded CLI/MCP continuation checks.
- Add cross-file navigation checks for Python, TypeScript, Go, Rust, Ruby and Elixir.
- Reject search-only JavaScript/TypeScript callback spans on consumed development:
  first-page labeled file matches fall 15→11 despite additional matching excerpts.
  An initial path-alias wiring failure is retained separately; no fresh validation
  or product ranking change follows. See the [investigation](packages/code-intel/evals/results/2026-10-21-test-case-spans.md).

## [Intelligence 0.1.13] - 2026-10-21

### Fixed — Navigation recovery after restart

- Reconcile the saved navigation index when a missing or invalid AST summary
  requires parsing again. Previously, a successful parse could recover a
  definition while symbol searches and references still used the old index.
  Valid cached summaries retain the existing fast restart path.

### Fixed — Compact search delivery

- Fill spare token budget with consecutive selected results while preserving
  already delivered evidence. Final trimming now offers a follow-up that increases
  page size or budget when it fits without displacing existing evidence; identical
  retries at the budget ceiling are suppressed. Remote retries keep the resolved
  snapshot revision.
- Recompute compact search truncation from the delivered rows and snippets;
  discard an oversized optional continuation if it would make the page fail.
- Offer a bounded deeper search when a compact page reaches the retrieval
  limit. The hint identifies a new search, preserves the fitted evidence, and
  stops automatic depth expansion at 50 results. Ranking remains unchanged.
- Evaluated and rejected definition fusion, hint weighting and morphology
  candidates under the no-loss rule; ranking defaults remain unchanged. See the
  [search repair report](packages/code-intel/evals/results/2026-10-20-search-repair.md).

### Evaluation and documentation

- Rejected exact-chunk agreement across full and clause searches on 37 consumed
  questions: distinct first-page query/file matches fall 38→36, with an individual
  excerpt loss. Fresh validation was skipped; passive traces explain the failures.
  Product ranking remains unchanged.
- Rejected explicit clause balancing after three frozen validation rounds:
  three additional first-page file matches, but a relevant test excerpt is
  displaced in every round. Ranking stays unchanged; see the
  [search repair report](packages/code-intel/evals/results/2026-10-20-search-repair.md#subsequent-first-page-experiment-explicit-clause-balancing).
- Updated the roadmap to 0.1.12 and corrected shipped status and closed experiments.
- Rejected the fixed test-support ordering candidate on consumed development
  questions: no judged test recovered at five, no individual evidence loss.
  Fresh validation was not started; product ranking is unchanged. See the
  [report](packages/code-intel/evals/results/2026-10-20-test-support.md).

## [Intelligence 0.1.12] - 2026-10-20

### Fixed — `doctor` reads the Claude Code local scope

- `doctor --client claude` now reads the local-scope entry in
  `~/.claude.json` (the project path key) before the project `.mcp.json`.
  `claude mcp add` writes to the local scope by default, and Claude Code
  prefers a local entry to a project entry with the same name. Before, `doctor`
  reported "not configured" for a server that Claude Code ran. The result now
  names the configuration file that `doctor` checked.

## [Intelligence 0.1.11] - 2026-10-19

### Fixed — More test file names

- These file names now count as tests: `_test.dart`, `_test.exs`, `_test.ts`,
  `_test.h`, `_tests.erl`, `Test.m`, `Tests.m` and Perl `.t` scripts. Before,
  a test outside a test folder, such as
  `pkg/analyzer/tool/generators/ast_generator_test.dart`, ranked as source.
  `Test.php` and `_test.js` do not count, because Laravel and Deno use these
  names for source code. In the cached repositories at their pinned commits,
  the rule adds 3,245 test files in six repositories (perl5 3,003, dart-sdk
  167, iTerm2 39, phoenix 17, deno 16 and otp 3) and removes none. On 20
  consumed questions in dart-sdk, otp and phoenix, no judged file or quote
  changed. In the dart-sdk workflow, `suggest_tests` now also finds
  `tool/element/element_test.dart`.
- Perl modules and scripts (`.pm`, `.pl`) in a `t/` folder now count as
  tests, for example the fixture `t/mojo/lib/Mojo/LoaderException2.pm`. Other
  files in a `t/` folder do not count, because a `t/` folder can hold data:
  cosmopolitan keeps terminfo entries in `usr/share/terminfo/t/`. In the
  cached repositories, the rule adds 276 test files in two repositories
  (perl5 237, mojo 39).
- On 8 consumed questions in perl5 and mojo, no judged file or quote
  changed, and the perl5 workflow results did not change. Two unjudged pages
  changed. A "where is it defined" control no longer shows the
  test helper `TestConnectProxy.pm` in the first five. On one "test"
  question, the fixture `LoaderException2.pm` is now the first test hit,
  because its function `throw_error` matches "error".

### Evaluation — Query-word source hit for "test" searches rejected

- For a short search with "test" or "tests", the candidate put the best
  source hit for the query after the first five test hits. On 100 consumed
  development questions, it gained three judged implementation files at 24
  with no loss. On 20 new validation questions over julia, Nim, deno, fsharp
  and perl5, it gained two with no loss. It failed the frozen p95 latency
  limit (0.110 against 0.1 seconds) in the one validation run, so the
  product does not include it. Two later repeats passed, so the failure is
  most likely host noise, but they cannot change the frozen decision. A
  second trial with the same order checked each file once and used a
  latency rule over three interleaved rounds. On 20 more new questions over
  vapor, protobuf, spring-boot, mojo and elixir, it passed the latency rule
  but lost one judged test file at 24 and gained none. See
  `packages/code-intel/evals/results/2026-10-18-query-source.md`.

### Evaluation — Loc-Bench re-measure

- Product search on `main` gives file Acc@5 0.566 on the full issue of
  Loc-Bench 560, against 0.532 at R1 (38 wins, 19 losses). With the title
  as the query, it gives 0.561 against 0.498. On SWE-bench Lite, it gives
  0.711 against 0.659. A Jev rerank of 48 files of `rrf(product+dense)`
  gives 0.823.
- `eval/matrix/function_dense.py` runs CodeRankEmbed on function units, as
  SweRank does. It gives 74.82 on the SweRank corpora and 73.93 on the
  matrix snapshots. SweRank reports 74.29. Thus the earlier 13-point gap of
  the `dense` cell came from its 40-line windows and its corpus, not from
  the harness. See
  `packages/code-intel/evals/results/2026-10-18-locbench-remeasure.md`.

### Evaluation — Function units in a lexical ranker

- BM25 over function units does not beat BM25 over 40-line windows of the
  same files on Loc-Bench 560 (0.548 against 0.557 Acc@5). Fused with
  `product`, the function list beats the window list by +0.018 (Holm p
  0.364), below the frozen +0.02 rule. Thus product search does not add
  function-body documents.
- Correction: the `fn-dense` gain over `dense` has two parts. The function
  unit gives +0.055, and the corpus rule (Python files without tests)
  gives +0.082. The corpus-rule gain fits Loc-Bench gold and is not a
  product opportunity. See
  `packages/code-intel/evals/results/2026-10-19-function-bm25.md`.

## [Intelligence 0.1.10] - 2026-10-18

### Changed — Search order for "tested" questions

- A short search with "tested" or "testing" (and no "test" or "tests") keeps
  the source-first order and shows the best test hit second. Before, the test
  file often missed the first five. Searches with "test" or "tests" do not
  change. On 16 new frozen validation questions, judged files at five went
  from 14 to 16 with no individual loss. The first form (test hits first, best
  source second) lost judged test files on development and does not ship. See
  the [results](https://github.com/eren23/attocode/blob/main/packages/code-intel/evals/results/2026-10-17-test-source-slot.md).

### Fixed — Swift and Xcode test folders

- Files under `Tests/` or `Specs/` (any letter case) and under Xcode test
  targets such as `ModernTests/` or `MyAppUITests/` are now test files. Before,
  only lowercase `test/` and `tests/` folders counted, so Swift tests ranked
  as source in default search and were absent from test-intent order. The
  singular `Test/` folder and file names such as `NoForceTryInTests.swift`
  do not count, because they can be source code. Of 36 cached pinned packs,
  only SwiftFormat (219 files), iTerm2 (130) and aspnetcore (55, all in test
  folders) change. On 12 consumed questions in SwiftFormat and aspnetcore,
  one exact-symbol control gained its judged file and quote at five, with no
  loss.

### Evaluation — Paired source for "test" searches rejected

- For a short search with "test" or "tests", the candidate moved the source
  file named by the best test hit (`FooTest.java` to `Foo.java`) to second
  place. It gained two judged files on 84 consumed development questions. On
  16 new validation questions over crystal, dart-sdk, postgrest and ring, it
  gained none and lost none. Most tests check code in a file with another
  name. The product does not include this change. See
  `packages/code-intel/evals/results/2026-10-18-paired-source.md`.

## [Intelligence 0.1.9] - 2026-10-17

### Fixed — Defects found by using Attocode on its own repository

- The tree-sitter parser now keeps Python docstrings (functions, methods and
  classes) and annotated parameter types (Python, TypeScript and Java). Before,
  the conventions report showed 0% docstrings and 0% typed parameters, and the
  keyword index did not include Python docstrings. The keyword cache schema
  changes from 3 to 4, so existing caches rebuild once.
- Impact analysis now lists impacted files in import-depth order, in the local
  service, the text report and the database provider. Before, the list was
  alphabetical, and budget trimming removed direct dependents first.
- The prose words "into", "onto" and "one" are no longer search terms. Before,
  "one" in a question matched unrelated identifiers such as `SystemOne`.
- Measured effect: the ranking gate MRR@5 goes from 0.530 to 0.555. On 12 fresh
  validation questions, file and quote judgments do not change. Docstrings move
  two pandas workflow labels out of the first five, and two earlier regression
  questions lose a visible quote. See
  `packages/code-intel/evals/results/2026-10-17-search-batch.md`.

### Evaluation — One search candidate rejected

- Hits that match fewer than two query concepts were moved after the others.
  This added two first-five files on development, but changed all four
  exact-symbol controls and lost one validation label. The product does not
  include it.

### Evaluation — Two more search candidates rejected

- File-level concept coverage (files within one concept of the best file go
  first) had a net gain of four first-five files on 16 new development
  questions. On 16 new validation questions, the net first-five gain was zero.
  It also lost judged files in three of four question sets.
- Test intent for "tested" and "testing" moved the test file into the first
  five on 5 of 8 questions. On 3 of them, it pushed the implementation file
  out of the page. The product includes neither change. See
  `packages/code-intel/evals/results/2026-10-17-file-coverage.md`.

## [Intelligence 0.1.8] - 2026-10-17

### Added — Focused change reports and class summaries

- Select exact changed paths and simple/qualified symbol names in `changes` and
  full local MCP `change_context`, before result caps. Match either rename/source
  version, distinguish unmatched/filtered scope from omissions, and preserve the
  selection through saved-report refresh. Caller/test scope remains cross-file.
- Summarize changed classes by default with bounded changed-member identities;
  retain method caller flows and offer `--class-mode expand` for class-wide
  traversal. Report nested caller/impact/test/summary limits at the top level.
  Daily/lean advertisements and ranking defaults remain unchanged.

### Evaluated — Real change-investigation workflows

- Replay three historical fixes using installed 0.1.7 CLI and full-profile MCP,
  with source-audited caller labels and saved-report edit/stage/branch controls.
  Preserve timings, capped/partial graphs, compressed observations and scorer
  rejection controls. This measures selected workflow evidence, without an agent
  outcome, native speed comparison or broad test-discovery claim; ranking defaults
  remain unchanged.

## [Intelligence 0.1.7] - 2026-10-16

### Fixed — Trigram workspace ownership

- Keep scoped `fast_search` auto-built indices in their request workspace, where
  shutdown closes them. Legacy local tools discard/close indices from another
  project before searching, preventing false empty regex results after a workspace
  switch. Failed index loads also release resources.
- Add cross-workspace and scoped-to-legacy regressions, installed-wheel coverage,
  and a combined-suite PR gate. The initial 0.1.7 tag caught this failure before
  upload; the corrected candidate preserves that failed tag and reruns release gates.

### Added — Change investigation workflow

- Local `changes` CLI and full-profile `change_context` MCP operation compare
  working, staged, unstaged or branch diffs, including renames/deletions, and
  combine changed definitions, current caller evidence, bounded import impact
  and candidate tests. Index-only/historical definitions never inherit current
  callers from a different source version.
- `trace` / `trace_flow` follow identity-scoped static caller paths with call-site
  evidence, ambiguity, cycle/depth/node limits and unresolved overload dispatch.
  Same-package Go calls link only within the same package directory/namespace.
- Export complete JSON or readable Markdown, check snapshot/source freshness,
  and refresh the original request without overwriting saved reports. Collection
  disables Git executable filters and bounds source/output size and traversal.
  Daily/lean lists and ranking defaults stay unchanged.

### Fixed — Behavioral source-exclusion penalties

- Recognized requirements such as `without leaking credentials` no longer penalize
  matching source. Keep positive retrieval terms, snippets and expansion unchanged;
  explicit source/component exclusions retain existing behavior. Unknown or noun-based
  requirements remain outside this bounded interpretation.
- Fresh authored MCP judgments show first-five file hits 20/32 → 23/32, no judged
  file/visible-evidence losses, identical pre-penalty generation and identical explicit
  scope-control result rows. Preserve exact responses, source-bound judgments and
  acceptance replay; do not claim independent user or agent benefit.

### Fixed — Distinct search evidence and query boundaries

- Preserve overloaded definitions and separate source windows across keyword cache,
  body retrieval, fusion and hydration. Keep named-owner navigation order while
  retaining additional windows; invalidate old keyword rows once for span identities.
- Match whole construct tokens and plurals during expansion, so `latest` and
  `author` no longer inject hints for `test` or `auth`.
- Measure real daily MCP delivery with explicit budgets, visible quotes and a fixed
  search-to-inspection workflow. Preserve 24 new source-bound questions and replayable
  decisions. Reject the broad negation rewrite and the first fusion candidate after
  their gates fail; the final revision passes further fresh confirmation without
  claiming a general relevance or speed gain. General behavioral negation remains limited;
  the narrower action-lead penalty fix above is included in 0.1.7.

### Evaluated — Historical engine-page search usefulness

- Reject extending file diversity to short explicit-test queries: fresh development
  and held-out judgments showed no first-five relevance gain, and each set lost a
  relevant code range from its 24-slot page. Product behavior is unchanged.
- Preserve 24 multi-answer questions, engine five/24-slot before/after results,
  timings and generation traces. Seven of thirteen first-page misses were deeper
  in the candidate pool; six were absent. Engine ranges were not proof of visible MCP evidence. The corrected consumer-path
  evaluation records the depth mismatch and preserves these consumed observations.

### Changed — Intelligence-first repository

- Archive the Python agent, swarm, TypeScript implementation, lessons and agent-only
  tests at `agent-archive-2026-10-16`, before retiring their active source trees.
- Move useful engine, evaluation, HTTP/MCP and service tests into the standalone
  package. CI rejects archived agent imports and installations during these tests.
- Make the root a development workspace for `attocode-code-intel`; remove the agent
  dependency graph and release jobs, while retaining PostgreSQL, ranking, language
  server, dashboard, Docker and clean-wheel checks.
- Update development setup and documentation for the standalone package. Semantic
  model dependencies remain optional. Existing installations and package versions
  are unchanged; this transition does not publish a release.

### Fixed — Explicit test search and transient precision recovery

- Short requests explicitly asking for tests now put recognized test files first,
  retaining each group's order and scores. A frozen twelve-question trial improved
  labeled test hits at five from 3/8 to 6/8, with four unchanged production controls.
  These are bounded source judgments, not measured agent outcomes.
- Retry transient language-server null replies and Content Modified errors within
  the existing two-second request deadline. Unresolved/error results expire after
  a short cooldown so an unchanged workspace can recover; successful results stay
  cached until source invalidation.
- Exercise 120 edit, rename, deletion, branch-switch and reopen checkpoints across
  Python, JavaScript, TypeScript, Go and Rust. Keep syntax fallback and explicit
  partial-evidence reporting when compiler precision is unavailable.

### Fixed — Kotlin test-source classification

- Recognize conventional Kotlin/Android test source-set directories under `src`,
  including helpers without test filenames. Ordinary search moves them after
  production candidates. The later explicit-test change above supersedes the
  original test-query ordering policy.
- Share path classification across test discovery and reverse-import suggestions,
  preserving import distance and avoiding production names such as `Inspection.kt`.
  Custom source-set names still require build metadata; no model or scoring weight changed.

### Evaluated — First-page navigation phrases

- Rejected one query-prefix candidate after development regressions and no fresh
  labeled-coverage gain across twelve new questions. Preserve current search
  behavior; retain source-bound questions, stage traces and acceptance tests.
  Eleven of twelve development label misses at five were already in the pool.

### Fixed — Deeper search page file coverage

- Keep available distinct files at the front of broad, unscoped search pages,
  then fill remaining slots with repeated chunks. A larger requested page no
  longer disables diversity when there are too few distinct files to fill it.
  Preserve hit counts, first-occurrence file order, scores and narrow-query behavior.
- Six fresh source-bound questions retain the same labeled-file coverage on
  identical pools; one deep page exposes 86 distinct files instead of 37. This
  fixes delivery, not relevance scoring; no ranking weights or model changed.

### Fixed — Incremental reference and impact workflows

- Extract Python/JS/TS references during incremental updates; publish changed
  manifest entries only after successful per-file SQL savepoints. Count failures,
  keep prior versions queryable, and preserve other branches' shared content.
  Read errors and invalid Git refs no longer masquerade as file deletions;
  PostgreSQL branch-lock failures propagate instead of disabling serialization.
- Resolve DB impact imports against current branch paths in bounded content batches,
  so target edits and identical-content paths do not hide importers. Fix nested
  JS/TS relative imports and stop counting exported declarations as self-calls.
  Cross-reference responses preserve multiple paths sharing content.
- Add SQL/HTTP workflows across Python, JavaScript and TypeScript covering caller
  edits, renames, deletes, branch isolation, independent-process recovery,
  parse/insert failures and retry, transitive imports, aliases and 513 importers.
  Reference matching and import reachability remain syntactic, not semantic proof.

### Fixed — Idempotent database references and branch hotspot scores

- Full indexing replaces references once per content hash instead of appending
  another copy on every run or branch. Replacement repairs legacy duplicates,
  clears a successful empty result, and uses a savepoint to retain the prior
  complete set on insertion failure. PostgreSQL writers lock the shared content
  row; reference-refresh failures increment the indexer's error count.
- Database hotspot normalization combines fan-in and fan-out for the same
  content hash, considers only edges whose endpoints are on the selected branch,
  and calculates maxima once per request. Identical-content paths remain separate
  displayed files; tied scores use a stable path order.
- Regression coverage exercises tiny committed Git inputs through full indexing
  and SQL/HTTP, including repeated and cross-branch indexing, rollback, empty
  refreshes, asymmetric graphs and a PostgreSQL writer/reader control.

### Fixed — Service navigation contracts and evaluation admission

- Repair database-backed v2 definition, references, hover and diagnostics
  response schemas. References accept `include_declaration`, bound delivery and
  report name-match limitations. Declaration-only fallbacks reject ambiguous
  names and unsupported cursor precision rather than guessing an enclosing
  function. Local language-server behavior is unchanged.
- Preserve caller qualified names in structured local and database cross-reference
  responses. Real SQL/HTTP regression checks exercise the stored parser output.
- Require the exact boolean development checks and both complete arm counts
  before a body-file validation run. Truthy strings or renamed checks no longer
  qualify. Historical experiments and ranking defaults are unchanged.
- Reconcile historical roadmap counts and release gates with the current
  evidence-backed backlog; no release or cloud run accompanies this maintenance.

### Fixed — Shared language-server document lifecycle

- Track open documents and sent versions in the language-server client so
  warmup, inspection and edit callers cannot send duplicate opens or repeated
  edit versions. Identical content is not resent; close/restart resets state.
  Strict protocol and real Rust fixtures pass. The earlier intermittent Rust
  CI failure is not proven resolved.
- A frozen body-file retrieval candidate improved development and held-out
  aggregates but failed the complete held-out gate; no ranking policy changed.
  Two bounded indexing prototypes were not adopted. See
  `packages/code-intel/evals/results/2026-10-15-protocol-body-followup.md`.

### Added — Frozen retrieval cycle and Cockroach revalidation

- Added a bounded development/validation runner with fixed dual-query fusion,
  source-backed questions, coverage diagnostics and guarded selection rules.
  Neither candidate qualified on 24 development questions; baseline-only
  validation completed the 48-question benchmark. Ranking defaults are unchanged.
- Revalidated Cockroach on merged fixes: 167.970 seconds under the unchanged
  180-second pack deadline, still a narrow margin. The worker was deleted.
  See `packages/code-intel/evals/results/2026-10-15-headroom-retrieval.md`.

### Fixed — Importance available when keyword results become ready

- Publish a complete importance snapshot before exposing the keyword index, so
  overlapping queries reuse discovery instead of reparsing the workspace.
  Rebuilds remove deleted paths; interrupted inventory reads preserve the prior
  complete snapshot. Scoring weights and ranking defaults are unchanged.
- A bounded expansion/fusion comparison found a development gain that did not
  transfer to fresh validation. No candidate policy was enabled; see
  `packages/code-intel/evals/results/2026-10-15-expansion-importance.md`.

### Fixed — File-scoped symbol navigation

- File symbol listings now retain only definitions from the requested file when
  multiple files share a qualified name. File lookup and structural persistence
  reuse a per-file index maintained across edits, restarts and LSP replacement.
- Saved retrieval-page auditing and bounded local candidate tracing distinguish
  deeper hits, unresolved page misses and incomplete labels. Ranking defaults
  are unchanged; see `packages/code-intel/evals/results/2026-10-15-retrieval-file-symbol.md`.

## Historical development notes (before Intelligence 0.1.7)

### Added — Broader bounded intelligence validation

- Standalone `attocode-code-intel` 0.1.6 published after a complete 36-pack,
  144-question, ranking and install/upgrade gate. Controller elapsed was
  21.368 minutes under the 90-minute cap; all 21 cloud workers are deleted.
  See `packages/code-intel/evals/results/2026-10-15-release-016.md` for
  measured limits, unsupported checks, source hashes and cost estimates.

- A frozen 36-repository source matrix with 144 unscoped retrieval questions,
  deterministic shards, compatible resume/aggregation and separate passed,
  failed, limited, unsupported and incomplete outcomes. Labels are development
  anchors, not exhaustive relevance judgments or agent-outcome evidence.
- A 36-language/format discovery and parser matrix; explicit worker-only optional
  grammar acquisition, real TypeScript/Rust reference checks, worker Python/Go
  server checks, all-tool input rejection and runtime operation inventories.
- Linux/macOS Python 3.12/3.13 clean wheel and persisted-index upgrade checks.

### Fixed — Module ownership and selected evidence

- Resolve declared Go modules, local Rust path dependencies, JSONC aliases,
  Java/C#/PHP/Kotlin/Scala namespaces, compilation-database includes and Swift
  target paths without running project build commands. Literal Ruby, Lua, Bash,
  Elixir and Zig imports remain conservative; dynamic cases stay unresolved.
- Bind explicit namespace/type aliases to selected members, preserve selected
  definition identity in persisted language-server references, and invalidate
  stale precise links after edits. Rust declaration references work when the
  server returns no redundant definition result.
- Recognize C++ syntax in `.h` files and bounded export annotations; improve F#,
  OCaml, Julia, Objective-C and HTML extraction. Bound grammar parsing and batch
  reference persistence to prevent pathological cold starts.
- Align discovery and refresh exclusions, allow explicit `.gitignore` negations
  for build-named source folders, and recover exact scoped identifiers within
  eligible files. No model, ranking-weight or daily-profile default changed.

### Fixed — Cold indexing cost

- Load source-validated restart summaries before discovery builds imports,
  avoiding a hidden earlier parse pass. Restart controls now intercept both
  parsing entry points and reject source edits during discovery.

- Structural restarts can reuse bounded JSON AST summaries after checking exact
  source digests and installed parser/grammar identities. Missing, invalid,
  unsupported or oversized entries retain normal parsing; complete-index and
  offline-edit repair checks still apply. The cache payload is capped at 32 MiB
  per workspace and 1 MiB per file. Generated fixtures show lower restart cost
  with an added cold-write cost. The final CockroachDB target and full gate
  passed, with a narrow margin under the unchanged 180-second deadline.

- Lexical warmup can reuse a validated immutable structural discovery inventory,
  preserving its own cap and original freshness age, with normal discovery on any
  mismatch. Body tokenization memoizes exact repeated displayed lines within a
  bounded per-file cache. Local parity and component checks pass. Unprofiled CockroachDB
  confirmation reached ready body search, but the final restart check was unfinished
  at the unchanged 180-second pack deadline; the target and release remain blocked.
- Opt-in probe schema 2 samples hot tokenizer/serializer timings every 64 calls
  while retaining exact call counts; sampled durations are explicitly not total
  phase estimates. Profiling remains off by default.
- The pinned two-mode CockroachDB diagnostic reproduced incomplete body indexing
  in both modes. Structural prehydration shortened keyword work but added earlier
  waiting; no scheduling default changed. Partial profiles identify body
  construction/SQL costs and the need to calibrate instrumentation overhead.
- Opt-in bounded indexing diagnostics separate inclusive wall/thread-CPU phase
  times and partial work counters. A supervised two-mode, one-pack probe compares
  ordinary startup with structural prehydration; it is not a release gate or
  evidence that the unresolved CockroachDB timeout is fixed.
- Keyword-cache inserts and stale/deleted body rows use bounded SQL statements
  with exact-row/replacement-order and rollback controls. Two full follow-up runs
  still failed CockroachDB warmup; 0.1.6 remains blocked, despite passing component
  tests and small contention probes.
- Bounded quality logs stream progress before child exit, and worker checkpoints
  preserve a bounded exception message alongside completed observations.
- Structural symbol/reference writes use at most 64 rows per SQL statement,
  reducing interpreter handoffs during concurrent indexing while preserving row
  order and atomic rollback. The CockroachDB release gate still needs a passing
  full run; the small contention fixture is not end-to-end performance evidence.
- Reuse bounded content-verified symbol spans between keyword and source-window
  indexing, and persist symbols/references atomically in batches of up to 100
  files. Same-metadata edits invalidate reused spans; failed writes roll back.
- Lexical indexing can reuse already-published structural ASTs only when their
  source digest matches. Go extraction visits declaration ancestor paths using
  a native query, preserving local declarations and falling back to full traversal.
  Neither change establishes a passing CockroachDB cold gate until revalidated.
- Quality supervision checks wall and monotonic deadlines and records both clocks.
  Remote setup/tests/export have worker-side TERM/KILL deadlines, independent of
  the controller connection. Worker deletion still requires the controller or
  the independent TTL reaper.

### Fixed — Workspace indexing boundaries

- Discovery and freshness tracking exclude source-file symlinks outside the
  workspace, broken links and loops. Retargeting an internal alias outside removes
  its cached symbols; internal aliases remain supported.
- Local/broad quality gates now cover seeded mixed edit sequences, small mixed
  language workspaces, and real process contention/interrupted-write recovery.
  These regression checks do not establish improved agent outcomes.

### Added — Bounded quality checks

- Shared `python -m eval.quality` quick/local/broad gates with deadlines,
  managed storage and memory monitoring, bounded logs, process cleanup and
  hash-bound reports. Six pinned workflow packs complement the existing frozen
  ranking gate; definition fixtures cover 18 programming languages.
- Optional DigitalOcean CPU controller with monthly reservations, verified
  deletion, independent TTL cleanup and offline failure-path tests. Live launch
  requires authentication, published inputs and a verified cleanup heartbeat.
- Intelligence CI cancellation, explicit job limits and seven-day artifacts.

### Fixed — Local evidence and lifecycle

- Selected metadata search hits can recover bounded exact source without
  changing ranking. Unknown receiver calls remain reference candidates instead
  of binding to a same-file method solely because its name is unique.
- Serialize lexical SQLite schema initialization with cache writes; transient
  database errors no longer permanently disable source search, and failed opens
  close their connections. Optional reindex workers stop before store shutdown.
- Closing lexical search cancels discovery, import-graph building and index
  writes, rolls back interrupted refreshes, and refuses to report successful
  shutdown while an indexer is still alive.

### Fixed — Search evidence previews

- Search previews select a contiguous window around matching query terms
  instead of always showing the start of a chunk, which could be only a
  copyright header. MCP hits retain symbol names and chunk types and report
  the actual snippet line range separately from the original chunk range.
- Compact search responses shorten previews before dropping whole hits.
  Further shortening preserves snippet coordinates and truncation flags.
  Candidate selection, ranking and scores are unchanged.
- Added a hash-bound offline audit of the existing R3 traces. It reproduces
  14/30 runs omitting a delivered labeled file; this output fix has no new
  agent-outcome evidence.

### Added — Experimental intelligence and repair pilot

- Opt-in local `lean` profile: seven watched MCP tools, conditional routing,
  accurate advanced-tool follow-ups and capabilities, and installer/doctor
  support. Daily/full defaults and remote surfaces are unchanged.
- Separate R7 repair-study harness with pinned SWE-bench inputs, writable
  Docker runtimes, strict all-test grading, immutable controls and offline
  transport checks. All 32 scored attempts are complete: reviewed outcomes
  were 14/16 native and 13/16 optional lean, with no voluntary MCP use.
  The predeclared continuation gate says stop; this is not evidence of an
  intelligence benefit.
- Bounded Codex repair diagnostic: both wiring checks and all four development
  repairs passed independent grading. Both optional runs used no MCP tools;
  the result validates execution, not an intelligence benefit.

### Changed — Code-intel release

- `attocode-code-intel` 0.1.1 includes the `src/` import fix and the `init`
  fix below.
- `attocode-code-intel` 0.1.2 also includes the `suggest_tests` fix below.
- `attocode-code-intel` 0.1.3 also includes the test suggestion changes, the
  import roots and the HTTP service import fix below.
- `attocode-code-intel` 0.1.4 also includes the fix for the crash at
  shutdown below.

### Changed — Code-intel test suggestions

- `suggest_tests` now finds test files by name in the whole repository, not
  only at fixed paths. A test whose name without its test affix is the file
  name (`test_figure.py`, `FigureTest.java`, `FigureTests.cs` for `figure`)
  ranks with the direct tests when it shares a folder name with the file.
  Test files that only contain the file name rank last. Before, a `tests/`
  folder next to the source, a Java test in another package or module, and
  C# tests were not found.
- `suggest_tests` lists test files with `git ls-files`. Thus it also finds
  tests that the index leaves out of a large repository.
- Test detection now knows .NET test projects (`App.Tests/`), C# test files
  (`ParserTests.cs`) and C/C++ test files (`parser_test.cc`).
- Candidates of the same priority now rank by the folder names that they
  share with the changed files, then by path.
- A file name of two letters now gets its exact test, for example
  `test_cp.rs` for `cp.rs`. Test files that only contain such a short name
  are not suggested.
- The `suggest_tests` result has two new fields. `evidence` gives the
  strongest evidence in the list: `direct`, `imports`, `indirect`, `names`
  or `none`. `note` says that the list comes only from file names and
  imports and is not complete. In R4 Stage 1, agents named only the listed
  tests and stopped searching. The ranking does not change.

### Fixed — Code-intel navigation

- A folder that holds a top-level Python package is now an import root,
  for example `lib/` in matplotlib or `python/` in ray. Before, only `src/`
  folders were import roots, and imports in other layouts stayed
  unresolved. The saved index snapshot has a new key, so the first start
  after an upgrade rebuilds the index once.
- The HTTP service indexer now resolves Python imports as the local index
  does: relative imports and the same import roots. Before, it dropped the
  dots of a relative import, so `from .utils import x` could link an
  unrelated top-level `utils.py`.
- Python imports now resolve in packages below any `src/` folder, for example
  `packages/<name>/src/` in a monorepo. Before, these imports stayed
  unresolved. References were only same-name candidates, files had no
  imports, and the tests that import a symbol ranked below tests that only
  share words with it. In this repository, `configure_client` now has 19
  linked references, and its own test ranks first.
- A wheel `packages` entry such as `packages/lib/src/pkg` now adds
  `packages/lib/src/` as a source folder. Before, it added `packages/`.
- The saved index snapshot has a new key. The first start after an upgrade
  rebuilds the index once with the new import resolution.
- `suggest_tests` no longer fails with `RuntimeError: dictionary changed size
  during iteration` while the index builds in the background. Reference and
  definition lookups now hold the index lock, as the writers do. In an
  offline check on 116 tasks, 14 calls on large repositories failed with
  this error.
- The server no longer crashes with a segmentation fault when it stops
  while the background indexer writes to the index. Shutdown waits for the
  indexer for 5 seconds only. On a very large repository, the indexer can
  still be inside a write, and closing the SQLite connection under it
  crashed Python. Closing the index and the vector store now waits for the
  write in progress. In an offline check on 383 repositories, 5 large
  repositories crashed at shutdown.

### Fixed — Code-intel CLI

- `init --client claude` no longer names a `CLAUDE.md` guidance file that it
  does not write. The `guidance` field is `null` when the client gets no
  managed instruction block.

### Added — Code-intel evals

- [R6 review results](packages/code-intel/evals/results/2026-10-13-r6-review-test-note.md):
  with a note stating the limits of `suggest_tests`, the server showed no measured review benefit
  on 29 new tasks (Recall@5 difference +0.007, 95% range −0.046 to +0.052).
  The predefined no-harm rule was met narrowly. All 174 runs completed;
  agents chose no additional server tool.
- `study.py freeze --mode review` freezes an agent change-review study (R4
  Stage 1). The snapshot has the change in the work tree, not in the
  history. The agent names the existing tests that check the change, and
  `summary` scores test Recall@5. All setups get `Bash`. Claude Code runs
  read-only commands such as `git diff` and denies other commands. A
  denied Bash call does not fail the run, and the wiring check proves the
  limit before scored runs start.

### Fixed — Code-intel evals

- The agent studies looked for quota messages in all client output,
  also in tool results. A repository diff that quoted "rate limit
  exceeded" thus marked a completed run as quota exhausted and stopped
  the session. The check now ignores tool calls and tool results.
- Review mode applied the change with `git apply --intent-to-add`. With
  Git 2.50, this command writes an index that holds only the changed
  files. Thus `git diff` showed each changed file as a new file, `git
  status` showed the rest of the tree as deleted, and `git ls-files`,
  which `suggest_tests` uses, listed only the changed files. Review mode
  now applies the change with `git apply` and marks only the new files
  with `git add --intent-to-add`.

## [0.2.30] - 2026-10-11

### Changed — Packaging

- `attocode` depends on `attocode-code-intel>=0.1.0,<0.2` from PyPI again.
  The `attocode` wheel no longer includes a copy of `attocode_intel`, its
  dependencies or its license. The `attocode-code-intel` command now comes
  from the dependency. Two installed packages no longer own the same files.

### Changed — Code-intel search

- Search puts test files after the other files, unless a short query asks
  for tests (the word "test" or "tests" in at most 20 distinct words). A long
  issue often says "test" about its reproduction, so it does not count. The
  order in each group stays the same. Test suggestions and the repo map
  still get the order before this step. On the saved lists of the R1 eval
  matrix, file Acc@5 gained on every benchmark and lost on none: SWE-bench
  Lite +0.059, Loc-Bench +0.020, LCA +0.027, SWE-bench-Live +0.013 and
  SWE-PolyBench +0.013. On the graded pack, where some tests are relevant,
  gNDCG@5 gained 0.031 (11 queries better, 2 worse).

### Security — Code-intel HTTP server

- The local HTTP API allows no other web origin by default. Before, CORS
  allowed all origins, and without `ATTOCODE_API_KEY` any web page could read
  the code index through `127.0.0.1`. Set `ATTOCODE_CORS_ORIGINS` to allow an
  origin.
- The HTTP server refuses a host that is not a loopback address unless
  `ATTOCODE_API_KEY` is set. Service mode signs in its users, so the rule
  does not apply to it. SSE has no sign-in, so it serves only loopback addresses. The
  local Docker compose file asks for `ATTOCODE_API_KEY`, because it opens the
  port to other computers.

### Changed — Code-intel server

- The server command uses the daily profile when `--profile` is not given.
  Before, a server that a person added by hand listed all tools (about 144).
  `init` already wrote `--profile daily`. Use `--profile full` for all tools.
- A new `.attocode/` folder gets a `.gitignore` with `*`, so the index stays
  out of commits. A folder that exists keeps its own rules.
- For a Claude project, `init` keeps its install record in
  `.attocode/claude-install.json`, not in the project root. The record can
  hold an earlier entry with a credential. `init --remove` also reads the
  old file and deletes it.
- `--local-only` says in its help that it has no effect. The flag stays for
  old client configurations.

- The local daily profile is smaller. It no longer lists the five learning
  tools (`recall`, `record_learning`, `list_learnings`, `learning_feedback`,
  `update_learning`). The remote daily profile keeps them for team knowledge.
  Use `--profile full` for learnings in a local session.
- Local tools no longer list the `revision` argument. A local server always
  reads the working tree, and a revision gave an error.
- The tool list of the local daily profile has 19 tools and 21,072
  characters, against 24 tools and 29,147 characters. In an agent pilot,
  each model request carried the full tool list, but the agent called these
  tools in only 4 of 58 runs.
- The MCP tool list is about half as long. The descriptions of the daily
  tools say what each tool does and when to use it, without implementation
  details. The published input schemas leave out pydantic titles and the
  null branch of optional arguments. Validation still accepts an explicit
  null. The local daily list gives `max_tokens` and `workspace` without long
  descriptions, and the server instructions are shorter.
- The local daily tool list has 11,554 characters, against 21,053, and the
  server instructions 571, against 1,051. In the enriched agent study, the
  server added about 9,100 tokens to each model request. By the
  characters, this change removes about 4,100 of them.
- The local daily tool list leaves out `hydration_status` and
  `cross_repo_search`, and `notify_file_changed` while the server watches
  the project. A local agent does not need these tools, and they stay
  callable. The list has 16 tools, against 19. This removes about 1,400
  characters (about 550 tokens) from each model request.
- `init --client claude` writes no instructions to `CLAUDE.md`, and it
  removes a block that an older version wrote there. Claude Code shows the
  server instructions to the model, so that copy added about 250 tokens to
  each request. Codex and Cursor still get their instruction files.
- A live check measured the tokens that the server adds to the first model
  request of Claude Code: 9,126 before the two changes above, and 4,381
  after them (52% fewer). The check sends one short request for each setup
  (`packages/code-intel/evals/token_overhead.py`).

### Changed — Code-intel CLI

- `attocode-code-intel --help` lists the commands: `init`, `doctor`,
  `install`, `share`, and the commands for people (`query`, `symbols`,
  `impact`, `hotspots`, `deps`). Before, the help showed only the server
  options. `attocode-code-intel commands` shows all commands.
- `doctor` with all clients shows "not configured" for a client without
  configuration, and fails only when no client is ready. Before, one
  missing client failed the run. A timeout now says "the server did not
  answer in 30 s". Before, the message was empty.
- `install <target>` falls back to `python -m attocode_intel.entrypoint`
  when `attocode-code-intel` is not on the PATH. Before, the fallback started
  the older server, which lists all tools and has no profiles.
- The messages name the standalone package: `attocode-code-intel <command>`
  in the help, and `uv tool install 'attocode-code-intel[semantic]'` for
  the semantic extra. `setup` gives a clear error outside a clone of the
  attocode repository.

### Fixed — Code-intel server

- The server no longer selects the home directory as its project. Before, a
  server started in a folder without project markers found `~/.attocode`,
  the user settings folder, and used the whole home directory. It then
  indexed and watched every file in the home directory. One such server ran
  for 3.6 days at full CPU and built a 3.3 GB index. The server also ignores
  a client root that is the home directory. Without a project, tools return
  "No repository selected". Use `--project ~` to select the home directory.
- At startup, a `.git` file (as in a git worktree) now also marks the project
  root. The server and the tools now use the same root rule.
- A stdio server now exits when the client process that started it exits.
  Before, a tool call that did not end kept an orphaned server running.

### Fixed — Code-intel search

- A plural word in a query can again match the same word in code. The
  query terms cut a final "s" from words of five or more letters, but the
  keyword, body and whole-file BM25 searches match whole words, and their
  indexes keep the plural. Thus "settings" or "kwargs" in an issue did not
  match `settings` or `kwargs`. These searches now also get each word as
  written. The R1 harness research found this.
- Search no longer depends on the order in which the file system lists a
  folder. File discovery and the trigram index now walk folders in name
  order. Before, files of equal importance kept the `os.scandir` order, so
  macOS and Linux could rank the same tree differently, and a large
  repository could keep other files at the file cap.
- The first `semantic_search` of a new server can now return results. A new
  server builds its search indexes in memory on the first search, and before
  this fix that search answered "warming" with no results. Now it waits up to
  0.75 s for the index and then searches again, as `bootstrap` already did.
  In a test on two repositories with 93 and 390 files, the first search
  returned 10 results instead of none. Larger repositories still answer
  "warming" on the first search.
- The index build after a server start now discovers the files once, not
  three times. Before, each of the keyword, importance and body steps
  discovered the files and built the dependency graph again. On repositories
  with 1,144 to 3,425 files, the time to a ready index fell from 10 to 36 s to
  3 to 9 s. Search results do not change.
- Any tool call of a server now starts the search index build in the
  background, after the call itself. A later search then finds a ready index.
  A search that comes before the index is ready now waits up to 15 s, not
  0.75 s. On repositories with 1,144 to 3,425 files, the first search returned
  10 results in 2.4 to 7.4 s, instead of "warming" with no results.
  `cross_repo_search` keeps the 0.75 s wait for each workspace. The server
  does not build the index at process start, so a session that never calls
  the server does no indexing.

### Changed — Code-intel documentation

- The package README is for a first-time user. It has a 3-step quickstart,
  the 16 tools of the daily profile, the commands for people, what we
  measured (search quality, and no gain in the agent studies), and limits
  and troubleshooting. Its links are absolute, so they also work on PyPI.
- The details of search ranking, the experimental rerankers, the response
  format and the index moved without change to
  `docs/intelligence-search.md`.

### Fixed — Agent

- The agent no longer uses the home directory as the project root because
  of `~/.attocode`.

### Changed — Code-intel release

- The standalone release (`intel-v*` tags) no longer needs the agent speed
  evidence of `release_gate.py`. The agent studies found no speed or
  accuracy gain, so that gate could not pass. A release now needs the
  product tests, the navigation gate, the ranking gate and a clean wheel
  install. `release_gate.py` stays for a release that claims agent speed.
- The wheel check starts the installed command as a stdio server, lists the
  daily tools and runs one search. CI runs it on Linux and macOS.
- The CLI, the MCP server and the HTTP API read the version from
  `attocode_intel.__version__`. A test checks that it matches
  `pyproject.toml`. The package metadata has classifiers (beta) and
  keywords for PyPI.

### Internal — Code-intel search

- `SearchScoringConfig` now holds the fusion constants of
  `search_candidates`: `chunk_rrf_k`, `body_weight`, `body_max_tokens`,
  `file_bm25_min_tokens`, `file_rrf_k` and `file_fusion_depth`. The defaults
  are the old constants, so search results do not change.
- `search_candidates(trace=...)` records the file order of each stage.
- The SystemOne reranker and the eval trials get file excerpts from one
  function, `focused_evidence.file_excerpt()`.

### Changed — Evaluation

- One scorer, `eval/matrix/`, replaces `eval/graded_score.py`,
  `eval/ranking_quality.py`, `eval/locbench560/score.py`, and
  `eval/locbench560/compare.py`. `run.py import-legacy` converts earlier pools
  and trials into one `results.jsonl`. `run.py report` writes one Markdown
  report. It gives the same means as the published Loc-Bench and blind-pack
  results.
- The scorer stops when a cell has no row for an instance, unless you give
  `--partial`. The old Loc-Bench scorer gave 0 to an arm without input files.
- A failed or fallback request keeps the pool order, as in the product. The
  report counts these rows and also gives each comparison without them.
- The bootstrap resamples the source repository of each instance. The old
  graded scorer used the pool `repo` field, which is the instance id in a
  Loc-Bench pack. With 10 or more repositories, a comparison also gets a
  sign-flip p-value with the Holm correction, and a minimum detectable effect.
- `run.py ingest` reads the dataset registry `eval/matrix/configs/full.yaml`
  and writes one `instances.jsonl`. The registry pins each Hugging Face
  dataset to a commit: Loc-Bench V1 (560), SWE-bench Lite in the LocAgent copy
  (274), LCA bug localization (150 in Python, Java and Kotlin), SWE-PolyBench
  Verified (382), and SWE-bench-Live MultiLang (1,077). It also pins one commit
  per repository for the case packs.
- Gold comes from `edit_functions` when a dataset has them. Otherwise, gold is
  the set of non-test files that the patch changes and that exist in the base
  tree. A renamed file counts by its old path. A new file does not count,
  because no search can return it. Two Live instances change only new files,
  so ingest excludes them.
- LCA lists changed test files as changed files. A frozen path rule in
  `eval/matrix/datasets.py` removes 127 of them, so LCA gold has 375 files.
  The rule does not use the product test classifier, so gold does not change
  when the product changes.
- `eval/matrix/core_ids.txt` holds the core mix for the paid arms: 396 ids. It
  takes 80 Loc-Bench, 40 Lite, 60 LCA, 60 PolyBench and 60 Live instances in
  proportion to their language and category, plus all 96 case-pack queries. A
  repository gives at most twice its even share. Ingest stops when a new draw
  differs from this file.
- `ingest.md` counts the gold files that product search does not parse. File
  discovery skips 108 of 3,669 Live gold files, for example under
  `node_modules/` or `output/` folders. In the graded blind pack, the product
  has no parser for 149 of 371 judged files, such as Crystal and R sources.
- New `study.py --mode localize`: Claude Code names the files that a fix for
  an issue must edit. It reads matrix instances and compares four setups:
  native tools, the attocode MCP server, the server with a first
  `semantic_search`, and the issue only. `summary` writes `runs.jsonl` with
  the matrix id as `instance_id`, and Acc@k, cost and turns for each run.
- New `python -m eval.matrix.agents`: the report of a localize study. It
  averages the trials of each task, then pairs each setup with `native` on the
  same tasks. The primary comparisons are ΔAcc@5 and the cost ratio, with the
  repository bootstrap range. With `--matrix`, the report compares the offline
  rank of the first gold file with the agent Acc@5 of each task.
- `run.py run` makes the first-stage cells of the matrix in three stages. The
  snapshot stage saves the files of each repository commit in a shared cache.
  The retrieve stage builds one index per snapshot and runs each arm once per
  query: the product search (`product`, `product_noimp`, `product_auto`), its
  stage lists (`kw`, `body`, `filebm25`, `chunkrrf`), `grep`, and `repomap`.
  The rows stage writes the results to `results.jsonl`.
- A second run uses the cached results, and a stopped shard continues from
  its last result. `run.py status` shows the coverage of each cell.
- The matrix replaces `eval/ranking_pair.py`, `eval/locbench560/first_stage.py`,
  and the pool step of `eval/locbench560/run.py`. The cell `product_noimp`
  gives the same file order as their frozen pools on 1,118 of 1,120
  Loc-Bench queries and on all 36 blind-pack queries. The two other queries
  come from a repository with Git LFS files.
- New CI ranking gate, `python -m eval.matrix.run ci`. The Ranking gate
  workflow runs it when a pull request changes `packages/code-intel/src/`,
  `eval/matrix/` or `uv.lock`. It runs the cells `product`, `kw`, `body`, `filebm25` and
  `grep` on 68 fixed queries in 25 repository snapshots. Then it compares the
  first five files of each query with `eval/matrix/ci_baseline.json`. In one
  cell, the gate fails at a net loss of 2 queries on Acc@5 or R@5, or at a
  mean MRR@5 drop of more than 0.01. It always lists the changed queries.
- `eval/mcp_bench/repos.yaml` pins each repository to a commit. Before, each
  repository was at `HEAD`. Three repositories use an older release, because
  newer code moved the gold files of their semantic and symbol tasks:
  requests 2.31.0, Express 4.22.3 and Spring Boot 3.5.16.
- The Loc-Bench lexical numbers of 0.2.29 (0.388 to 0.529) ran with the
  importance and frecency weights at zero. The product default sets the
  importance weight to 0.5. With the default weights, lexical file Acc@5 is
  0.532 on the full issue and 0.498 on the title, against 0.529 and 0.495.
  The default `auto` mode of `semantic_search` also expands the query and
  gives 0.509 and 0.489. A new results doc gives all first-stage arms.
- `run.py run --stage rerank` reorders the pool rows of the matrix with the
  rerank entries of a config. The arms are `none`, five local
  cross-encoders, `systemone-http`, `jev-choice` and `haiku45-listwise`
  (Haiku 4.5 through OpenRouter). `cache.db` in the matrix cache keeps each
  answer, and its ledger records each paid call. The stage refuses to start
  over the cap, and it refuses a remote arm on a dataset that is not public.
  A failed request or an invalid answer is a status, not the pool order. The
  report adds a rerank table with the ceiling, efficiency, MDE, cost and
  cache share.
- The rerank stage replaces `eval/model_rerank_trial.py` and the rest of
  `eval/locbench560/`. `import-legacy` loads the old Jev answers into
  `cache.db`. A replay of the Loc-Bench 560 trials gave Jev over 48 files the
  published Acc@5 of 0.7518, at a cost of $0.
- New dense first-stage cells: `dense` (CodeRankEmbed over the 40-line
  windows of the source files of product search) and `rrf(product+dense)`.
  A GPU pod makes the vectors with `python -m eval.matrix.dense`, and the
  retrieve stage ranks without a model. On the 560 Loc-Bench issues, `dense`
  gave Acc@5 0.602 and the fused cell 0.679, against 0.532 for `product`.
  The pod cost about $2.9 for the core mix and Loc-Bench 560. The first
  version ranked all files, embedded at most 1,600 lines of a file and cut
  the query at 512 tokens. It gave 0.541 and 0.664.
- New results doc `packages/code-intel/evals/results/2026-10-10-matrix-r1.md`:
  the first full run of the eval matrix (2,579 instances of 10 datasets). On
  the core mix, a Jev rerank of the first 48 product files gave file Acc@5
  0.594 against 0.425 for `product`. Neither harness check gave its
  published number.
- The warm-up of the agent study harness (`localize_study.py`) waits until a
  search reports ready indexes. Before, it waited for the symbol index only,
  so the keyword and body indexes of search were not saved. The first
  search of a timed run then built them. In 9 of 29 R2b runs, it found no
  index after its 15 s wait. On the crystal snapshot, the first search of a
  new server now answers in 0.8 s with results.
- `prepare` of the agent study harness builds the search index only when the
  study has an intel setup. A study with only `native` does not read the
  index, so its preparation is faster.
- The study harnesses hash a symlink in a snapshot by its target path. Before,
  a symlink into a git submodule that is not checked out stopped `prepare`.
- `prepare` excludes a task when the safe extraction refuses its snapshot, for
  example a link to an absolute path. Before, the error stopped `prepare`.
- New results doc `packages/code-intel/evals/results/2026-10-10-agent-r3.md`:
  agent study R3 on 10 tasks that Claude Code with Read, Grep and Glob had
  missed. A forced first code-intel search gave file Acc@5 0.200, against
  0.333 without it (range of Δ -0.300 to +0.033). Each run cost 1.40 times
  as much. By the rule that we wrote before the study, agent localization
  studies stop here.
- The R2 results doc (`2026-10-10-agent-pilot.md`) has an enriched study:
  29 tasks where offline `product` has an Acc@10 hit and the `grep` arm does
  not. With the code-intel MCP server and its first search, Claude Code gave
  the same file Acc@5 as without it (0.793). Each run cost 1.84 times as
  much. No first search lacked an index.
- New results doc `packages/code-intel/evals/results/2026-10-10-agent-pilot.md`:
  the agent pilot R2 on 29 file-localization tasks. The code-intel MCP
  server did not change the file Acc@5 of Claude Code (0.655 to 0.690 with
  Read, Grep and Glob). It made each run 1.8 to 2.1 times as expensive and
  2 to 8 seconds slower.
- The Ranking gate workflow has a `write_baseline` option for a run by hand.
  With it, the workflow uploads the `ranking-baseline` artifact also when the
  gate passes. Before, only a failed gate gave the artifact, so a ranking
  gain left the baseline old.

## [0.2.29] - 2026-10-09

### Fixed — Code-intel search

- Source-body search keeps the 20 query words that the fewest source chunks
  contain. Before, a query with more than 20 words sent the first 20 in
  alphabetical order. On 560 Loc-Bench issues, the share of issues with every
  gold file in the first 48 candidates rose from 0.759 to 0.784. Queries with
  20 words or fewer do not change.

### Changed — Code-intel search

- A query of more than 20 words, such as a pasted issue, now also ranks
  whole source files with BM25. Search fuses that file order with the lexical
  file order (equal-weight RRF, k 60, 48 files each). Docs and data files stay
  out of the whole-file index. The source-body index schema goes to version 4,
  so the next search builds the index again.
- On 560 Loc-Bench issues, lexical file Acc@5 rose from 0.388 to 0.529, with
  the importance and frecency weights at zero (see Unreleased).
  Jev over 48 files rose from 0.721 to 0.752, but over all 560 issues that
  gain is not clear. Queries with 20 words or fewer do not change.

### Changed — Evaluation

- The Loc-Bench V1 report adds a file-level BM25 arm. Jev over a fused
  lexical and BM25 candidate pool reached file Acc@5 0.757 with the full
  issue, inside the published range (0.743 to 0.870).
- Correction to 0.2.28: the report gave 0.671 for Jev over the lexical pool.
  In that run, 135 of 1,670 Jev requests failed and kept the lexical order,
  and the trial did not mark them. A second run gives 0.698. The trial now
  marks a failed `jev-choice` request as `request_failed`.

## [0.2.28] - 2026-10-08

### Added — Code-intel search navigation

- Small semantic-search pages now offer a follow-up request for deeper
  candidates already retrieved. It reruns the current index without changing
  ranking, and compact responses report the number of results actually
  delivered after output-budget trimming.
- Cross-repository candidate audits document why the follow-up helps and why
  the tested source-only view remains disabled.

### Added — Experimental code-intel ranking and evaluation

- Broad-query search now reports matched query terms and ambiguity, uses stable
  lexical ties, and gives small unscoped result pages distinct files in their
  original first-hit order. A more aggressive lexical reranker is opt-in only;
  its final held-out evaluation regressed despite development-set gains.
- An opt-in SystemOne-compatible `choice` adapter can rank bounded source-file
  shortlists via a configured local endpoint or an explicitly approved remote
  workspace. Invalid or slow model responses fall back to deterministic order.
  No model is downloaded or enabled by default.
- Frozen-candidate evaluation tools and trial reports document mixed local
  Bosun 0.6B results. They do not establish a generally better ranking model.
- The SystemOne adapter now ranks up to 24 files by default (was 12). With the
  provider on, search retrieves enough chunks to fill that shortlist, and
  `task_hint` file weights use the same ranking. A blind graded trial on six
  new repositories and a Loc-Bench issue-title check support the change.
- `eval/locbench560/` runs all 560 Loc-Bench V1 instances. With the full
  issue, Jev over 48 files raised file Acc@5 from 0.377 to 0.671. That is
  below published systems (0.743 to 0.870), and the lexical candidate pool
  sets most of the gap. The frozen-candidate trial now selects excerpt
  lines with the product's term rule.
- `bug_scan` findings go through the opt-in confidence scorer, as rule
  findings do.
- The SystemOne adapter accepts the Workers AI `{"result": ...}` response
  envelope, so it can call Cloudflare Clef models directly.

### Security — Jev scorer endpoint

- The Jev scorer's local backend accepts a non-loopback `JEV_BASE_URL` only
  from the process environment, and never in local-only mode. A repository
  `.env` can no longer send the machine's `OPENJEV_API_KEY` to another host.
- The Jev scorer does not follow redirects, so a redirect cannot carry the key
  to another URL. It also ignores an ambient proxy when the server is on
  loopback.
- The SystemOne adapter rejects a Workers AI envelope that reports a failure
  (`success` is not true, or `errors` is not empty).

## [0.2.27] - 2026-09-27

### Fixed — Code intelligence no longer crashes with tree-sitter 0.26

- The `tree-sitter` dependency is now `>=0.23,<0.26`. A new install of 0.2.26
  gets tree-sitter 0.26.0.
- tree-sitter 0.26.0 frees the row integers of `Point` objects too early. When
  a definition is after line 256, `inspect_symbol` with a `task_hint` then
  crashes the code intelligence server with a segmentation fault. The MCP
  client shows this as "Transport closed".
- To repair an existing 0.2.26 install, upgrade to 0.2.27, or install
  `tree-sitter<0.26` in the same environment.

## [0.2.26] - 2026-09-26

### Changed — The attocode wheel includes code intelligence

- The `attocode` wheel includes the `attocode_intel` package. It does not
  depend on `attocode-code-intel` from PyPI, because that package is not
  published yet.
- The `attocode-code-intel` command is available again after an upgrade from
  0.2.25.
- The wheel includes the code-intel MIT license beside the attocode license.
- Do not install `attocode-code-intel` from source in the same environment.
  Both packages then own the same files, and removing one breaks the other.

### Added — Standalone code intelligence (#96, #97, #98)

- `packages/code-intel` ships code intelligence as the standalone
  `attocode_intel` package for MCP clients and teams. The old
  `attocode.code_intel.*` modules are aliases to it.
- `inspect_symbol` returns exact source ranges, task-focused excerpts, callers,
  and candidate tests in one call.
- Completed indexes stay valid across restarts. Edits, additions, renames, and
  deletions repair the index incrementally.
- Daily-profile MCP responses are one bounded JSON text envelope with
  provenance and reference pagination. Daily-profile consumers must read this
  envelope.
- Reference results are more precise.

### Added — Measured confidence scorers (#99)

- `attocode_intel/confidence/` can replace the hardcoded finding confidences
  with a jev estimate or an LLM (Haiku) estimate.
- `ATTOCODE_FLAG_CONFIDENCE` selects `off`, `jev`, or `llm`.
  `ATTOCODE_FLAG_CONFIDENCE_MODE` selects `shadow` or `live`. The defaults are
  `off` and `shadow`, so behavior does not change unless you ask.
- Redaction removes secrets from source context before a scorer sends it to a
  third-party API.

### Added — Per-workspace confidence settings

- A workspace can turn on a scorer in `.attocode/config.toml` under
  `[confidence]` with `scorer`, `mode`, and `backend`. Feature flags override
  environment variables. Environment variables override the workspace file.
- The scorer reads credentials from the workspace `.env` or the process
  environment. It does not copy them into `os.environ`. Hosted repositories
  cannot configure credentials.
- `analyze`, `ci_scan`, and full `review_change` report how many findings the
  scorer estimated. They also report how many findings kept the baseline and
  how many the 25-call cap skipped.
- In live mode, rule queries include rules below the old confidence threshold.
  The scorer can then promote their findings.
- The scorers redact every field they send, not only the code.
- `eval/rule_accuracy/demo` holds a rebuildable calibration page and the triage
  of the 82 saved findings. Its numbers are historical evidence, not accuracy
  guarantees.

### Fixed

- `bug_scan` reported wrong line numbers. The diff parser ignored hunk headers,
  so `Finding.line` counted added lines instead of file lines. Line numbers now
  come from the new-file side of each hunk.
- The `eval/rule_accuracy` benchmark also removes `ok:`, `ruleid:`, and `nosec`
  markers from the context that model scorers see. These markers could reveal
  the expected answer.
- The global code-intel MCP server starts correctly with no arguments.

## [0.2.25] - 2026-05-31

### Added — Semantic-search retrieval quality (body-aware chunking + code embedder)

Lifts semantic-search quality by embedding function/method **bodies**, not just
signatures, and adds a code-aware embedder path plus the eval infrastructure to
measure it honestly.

- **Body-aware chunking.** Function/method chunks now carry signature **and**
  body, token-budgeted via `ATTOCODE_BODY_TOKEN_BUDGET` (default 400) through a
  new `_slice_body` extractor. Validated on a BGE `--reindex` sweep: Python/C
  retrieval reaches MRR@10 0.60–0.63 (redis 0.633, pandas 0.600), clearing the
  0.55 target. The body-token budget is a no-op across 200/400/800 on the eval
  set — the gain comes from embedding bodies at all, not from budget size.
- **Embedder doc/query asymmetry.** `embed_query` on the provider ABC; the
  nomic provider applies its `search_query:` prefix and is auto-detected first;
  the query path uses `embed_query` while document sites keep `embed`.
- **Model-mismatch guard.** Vectors built by a different embedding model are
  refused (keyword fallback) instead of served as garbage, and the condition is
  surfaced in `semantic_search_status`.
- **Ranking: path down-weight.** `tests/`, `benchmarks/`, `docs_src/`, and
  `asv_bench/` paths are de-ranked as a final scoring stage.

### Fixed — Coverage/readiness for non-Python repos

- `is_index_ready()` / `get_index_progress()` derived `total_files` from a
  hardcoded `{python, javascript, typescript}` set while the indexer embeds a
  wider set (tree-sitter: Go, Rust, C, …). A Go repo therefore reported 0%
  coverage and `vec_ready=False` despite a fully built, served vector index.
  Both now route through a shared `SemanticSearchManager._supported_languages()`.

### Added — Eval harness

- `--reindex` flag + `CodeIntelService.reindex(embeddings=True)` for a
  synchronous embedding rebuild, so index changes are actually measurable.
- Correctness guards (provenance stamp; fail-loud on 0 embedded chunks),
  per-repo progress milestones + isolation, `--json` output, and a resumable
  `eval/run_body_budget_sweep.py` budget-sweep driver.

## [0.2.24] - 2026-05-29

### Fixed — Code-Intel reliability (remote/local mode + activation)

The code-intel MCP could be left almost entirely non-functional by a stale
`[remote]` config, and the rule engine shipped without its language packs.
This restores a working local-mode baseline.

- **Graceful remote→local fallback.** A configured remote (`.attocode/config.toml`
  `[remote]`) with an expired JWT or an unreachable server previously routed
  every service-backed tool there unconditionally, so they all failed with
  "Connection refused" and no fallback. `configure_remote_service()` now gates
  on JWT expiry (`config.token_is_expired`) and a `/health` reachability probe
  (`RemoteTextService.ping`), degrades to local mode with a readable reason
  (`get_remote_degraded_reason`), and closes the prior client to avoid a socket
  leak on reconfigure.
- **IndexStore v2→v3 schema migration.** Opening an existing pre-v3
  `symbols.db` crashed (`no such column: caller_qualified_name`) because the
  v3 indexes were created before the schema-version check could migrate — which
  blocked local mode on any already-indexed repo. Stale data tables are now
  dropped before recreation on a version mismatch; data rebuilds from source on
  next index.
- **BM25 status reporting.** `cache_status_all` / `verify_all_caches` reported
  the keyword index empty/broken because the store definition queried a
  non-existent `documents` table; corrected to `kw_docs`.
- **Remote config persistence.** `save_remote_config` now escapes quotes and
  backslashes in its TOML writer (previously produced invalid TOML that was
  silently dropped on reload).

### Changed — Rule packs load by default

- **Shipped language packs are now auto-loaded.** Previously the registry
  loaded only the 109 builtin regex rules (`list_rules` → `Packs: 0`); the 10
  shipped example packs — including the ast-grep Tier-2 structural rules — were
  never loaded. `load_all_packs()` now also loads the shipped packs by default
  (≈200 rules total, 30 structural). User-installed packs of the same name
  still shadow the shipped copy; `discover_packs()` keeps its project-local-only
  contract. Opt out with `ATTOCODE_NO_SHIPPED_PACKS=1`.

## [0.2.23] - 2026-05-03

### Added — Phase 1 Code-Intel Roadmap (call graph + rule-engine evolution)

Closes the eight Phase 1 deliverables from `docs/code-intel-roadmap.md`.
Code intel gains a function-level call graph, ast-grep Tier-2 structural
rule execution, LSP-attributed call edges, rule-quality hygiene, plus
deterministic + LLM-assisted rule synthesis and evolutionary
optimization. 10 language packs (cpp, csharp, kotlin, php, ruby added
to the existing five) with 91 rules total — both regex Tier 1 and
ast-grep Tier 2 patterns.

#### New MCP tools

- `call_graph(symbol, direction, depth)` — function-level callers /
  callees traversal with cycle-safe BFS. Sources call edges from
  tree-sitter parsing plus LSP enrichment when servers are available.
- `rule_hygiene(apply, min_scans, min_samples, fp_threshold,
  drift_threshold)` — auto-prune dead rules (no matches across N+
  scans) and noisy rules (FP rate above threshold), report confidence
  drift. Persistent disable survives registry reloads.
- `synthesize_rule(positive_samples, negative_samples, language,
  rule_id, description, mode)` — generate a candidate YAML rule from
  pos/neg examples. Deterministic LCS-based regex first, falls back to
  LLM (`mode="auto"`). Both paths validate the candidate against the
  same samples before returning.
- `evolve_rules(target_rule_ids, fixtures_dir, generations,
  population_size, plateau_gens)` — genetic optimization over rules:
  mutation (regex widen/narrow, severity/confidence shifts), crossover,
  k=3 tournament selection, 10% elitism, plateau early-stop. Per-
  generation audit log to `.attocode/evolution_log.jsonl`.

#### Call graph (A1–A2, A6)

- `CrossRefIndex.call_edges` and `callers_of` maps populated by
  `add_reference()` whenever a `SymbolRef` carries a non-empty
  `caller_qualified_name`.
- `IndexStore` schema bumped 2 → 3 to persist the new column. First
  startup after upgrade clears the cache and re-indexes from source —
  warned at WARNING level and stashed on the store instance plus in
  SQLite metadata so a future readiness probe can attribute a slow
  first request to the rebuild.
- `CodeIntelService.call_graph_data` / `call_graph` for service-side
  consumption; PyCG harness rewired to validate against the new
  in-memory edge map (synthetic micro-bench hits P=R=1.0).
- LSP refs land with `caller_qualified_name` set when
  `ingest_lsp_results` receives a `query` position; LSP-attributed
  edges replace tree-sitter entries on (file, line) collision (only
  when caller info is present, so legacy callbacks don't invert the
  edge direction).
- DB-side `SymbolReference.caller_qualified_name` column added via
  Alembic migration `019_symref_caller`; full-indexer pipeline writes
  it on every reference for HTTP-API-indexed repos.

#### Rule engine (A3–A5, A7–A8)

- ast-grep Tier-2 dispatch in `executor.py`. Detects ambiguous patterns
  (e.g. Go `fmt.Println($X)` parses as `type_conversion_expression`)
  via new `UnifiedRule.structural_context` and `structural_selector`
  fields, then routes through `sg scan --inline-rules`. Multi-metavar
  (`$$$X`) capture support. Tier-1 regex fallback for languages outside
  ast-grep's grammar set or when the binary isn't on PATH.
- Five new language packs (cpp, csharp, php, ruby, kotlin), 30
  structural rules total across all 10 packs. Debug-print families
  carry `tags: [debug]` and confidence below the default `analyze`
  threshold so idiomatic CLI code doesn't surface false positives.
- `FeedbackStore` (`profiling.py`) gains scan/match counters,
  hygiene-disable tracking, and a `threading.Lock` so concurrent
  `analyze` calls don't race the JSON file.
- `synthesize_rule` (`rules/synthesis.py`): LCS-based regex synthesis
  with context-aware word boundaries plus an injectable LLM caller for
  validation-loop YAML generation. The default LLM caller raises a
  clean diagnostic when the dev meta-harness client isn't importable
  (production wheel guard).
- `evolve_rules` (`rules/evolution.py`): regex Tier-1 evolution with
  mutation operators preserving rule validity, generation-stamped
  child IDs (no population-wide id collision), seed deduplication, and
  evaluated-population integrity post-loop.

#### Tests

- 117+ new tests across rule_hygiene, call graph (in-memory + IndexStore
  round-trip + PyCG harness), structural executor, LSP call-graph
  attribution, rule synthesis, and rule evolution.
- New regression tests cover the audit findings: tier-1 fallback for
  unsupported langs, thread-safe FeedbackStore under concurrency,
  persistent disable surviving registry reloads, end-to-end MCP
  analyze with structural rules, LSP merge-on-empty-caller no-op,
  plateau-guard early-termination, A8 final-population integrity, and
  default-threshold no-noise on idiomatic CLI fixtures.

## [0.2.22] - 2026-04-16

### Added — Rule-Bench Harness + Community Pack Expansion

Extends the meta-harness with a rule-quality optimizer and significantly
expands language coverage by importing community rule packs from
permissive sources. Lets the optimizer tune existing rules (stage 1)
and generate new rules from templates (stage 2), with a per-language
floor predicate preventing the "win-Python-break-Go" regression
pattern observed in the search-bench experiments.

#### Rule-Bench Harness (`eval/meta_harness/rule_bench/`)

- **`scoring.py`** — severity-weighted F1 (critical=4x..info=0.5x),
  per-language macro-aggregation with universal-rule bucket "*",
  composite via macro mean. Skips zero-signal rules so unused rules
  don't dilute scores.
- **`corpus.py`** — `CorpusLoader` discovers labeled samples from three
  sources: `packs/community/<pack>/fixtures/`, hand-labeled
  `eval/rule_harness/fixtures/attocode/`, and the legacy CWE corpus
  under `eval/rule_accuracy/corpus/`. Reuses
  `parse_annotations` so semgrep `# ruleid:` markers normalize to
  `expect` automatically.
- **`config.py`** — `RuleBenchConfig` holds per-rule overrides
  (`enabled`, `confidence`, `severity`), pack activation flags, global
  `min_confidence`, and stage-2 `extra_rules`. `apply_to_registry`
  returns a fresh cloned `RuleRegistry` so retries and parallel
  candidates never share mutable state.
- **`evaluator.py`** — `RuleBenchEvaluator` mirrors
  `CodeIntelBenchEvaluator.evaluate(working_dir) -> EvalResult`. Lazily
  loads packs and corpus, applies the candidate's config, scores per-rule
  TP/FP/FN, aggregates to severity-weighted F1 per language. Disabled
  rules still surface in the per-rule report.
- **`predicate.py`** — `rule_accept_predicate` enforces a 5%
  per-language F1 floor on top of strict-improvement.
- **`proposer.py`** — stage-1 sweep proposer mutates 1-3 random rule
  overrides per candidate; stage-2 LLM proposer fills rule templates
  with slot validation + fixture-coverage gate (≥2 TPs, ≤1 FP).
- **`template_engine.py`** + 6 templates (`deprecated_api_call`,
  `missing_error_check`, `insecure_default_arg`, `regex_redos`,
  `string_concat_in_loop`, `unsafe_deserialization`).
- **`composite_evaluator.py`** — `CompositeBenchEvaluator` runs search +
  rule legs in parallel; composite =
  `0.3 * search + 0.5 * mcp + 0.2 * rule`. Forwards rule-leg
  `per_language` metadata so the floor predicate still rejects
  single-language regressions.

#### Meta-Harness Refactor (`eval/meta_harness/`)

- **`_llm_client.py`** — extracted shared LLM scaffolding (`call_llm`,
  `load_env`, `diff_from_defaults`) so the rule-bench proposer reuses
  the same client.
- **`meta_loop.py`** — `MetaHarnessRunner` now accepts a `BenchSpec`
  (evaluator, config_default, propose_sweep, propose_llm,
  accept_predicate, artifact_prefix); default preserves legacy
  search-bench behavior. `EvolutionEntry` gains optional
  `per_language`, `reject_reason`, `bench_metadata` fields.
- **`__main__.py`** — adds `--bench {search|rule|composite}` flag plus
  `_select_bench` factory.
- **`paths.py`** — `prefixed`/`baseline_path`/`evolution_path`/
  `best_config_path` helpers so each bench writes its own artifacts
  side-by-side.

#### Community Rule Packs (`packs/community/`)

Three permissively-licensed packs hand-ported from upstream sources,
each shipping with its own LICENSE + NOTICE + manifest declaring SPDX
license, source URL, commit, and attribution:

- **bandit-python** (Apache-2.0, 8 rules): hardcoded passwords, weak
  hashes (MD5/SHA1), weak ciphers, dynamic eval, TLS verify disabled,
  shell=True, SQL string concat
- **gosec-go** (Apache-2.0, 8 rules): hardcoded creds, bind-all
  interfaces, unsafe package use, fmt.Sprintf SQL, file path
  inclusion, weak ciphers, low TLS MinVersion, crypto/md5 import
- **eslint-typescript** (MIT, 7 rules): no-eval, no-implied-eval,
  no-new-func, no-var, eqeqeq, no-with, no-throw-literal

#### Pack Tooling (`eval/rule_harness/`)

- **`import_pack.py`** — scaffolds the legal shell for a new community
  pack (LICENSE, NOTICE, manifest, PORTING.md checklist) so porting
  starts in a license-compliant state. Sources: bandit, gosec, eslint.
- **`scripts/seed_attocode_fixtures.py`** — generates 15 fixture stubs
  from example pack rules' `examples` fields for hand-curation.
- **`fixtures/attocode/`** — 21 labeled fixtures across 6 languages
  (python, go, typescript, javascript, rust, java).

#### Schema Groundwork

- **`UnifiedRule`** gains a `references: list[str]` field for preserving
  external links from imports.
- **`PackManifest`** gains provenance fields (`source`, `source_url`,
  `source_commit`, `source_license`, `attribution`, `imported_at`,
  `upstream_rule_count`, `imported_rule_count`).
- **`testing._ANNOTATION_RE`** accepts `ruleid` as an alias for `expect`
  so semgrep test fixtures import without preprocessing.
- New `list_community_packs()` and `get_community_pack_dir()` in
  `pack_loader.py`.

#### CI

- New `pack-license-check` job runs `scripts/check_pack_licenses.py`
  on every push: every community pack must ship LICENSE + NOTICE +
  manifest with SPDX license in the permissive allowlist (Apache-2.0,
  MIT, BSD-2/3-Clause, ISC).

#### Validated Results

- Composite F1 = 0.857 across 6 languages on the baseline corpus
- Sweep mode finds +1.42% improvement candidates per iteration
- Per-language floor correctly rejects regression candidates in
  integration tests
- 207 unit + integration tests pass

#### Documentation

- New `docs/guides/rule-bench-corpus.md` — annotation format,
  community pack onboarding, hand-labeling workflow, running
  `--bench rule`, the per-language floor predicate, stage-2 templates,
  quarterly upstream-license maintenance, troubleshooting.
- `docs/guides/meta-harness-optimization.md` — new "Bench Modes"
  section.

## [0.2.21] - 2026-04-16

### Added — Search Scoring Optimization via Meta-Harness

Automated hyperparameter optimization for code-intel search scoring and context
assembly, adapted from Stanford IRIS Lab's meta-harness framework
([arXiv:2603.28052](https://arxiv.org/abs/2603.28052)). Delivers **+25.5%
search MRR** across 5 ground-truth repos (4/5 improved, 0 significant
regressions) by extracting 45 previously-hardcoded constants into tunable
configs, wiring 4 algorithmic signals that were computed but unused, adding
adaptive keyword/vector fusion, and iterating on defaults with an LLM-driven
outer loop.

#### Meta-Harness Framework (`eval/meta_harness/`)

- **`harness_config.py`** — `HarnessConfig` wrapping `SearchScoringConfig` +
  `ContextAssemblyConfig` with 50 tunable parameters, YAML I/O, range
  validation, cross-parameter constraints (e.g. `multi_term_med_threshold <
  multi_term_high_threshold`), and automatic int coercion for YAML/LLM
  round-trips
- **`evaluator.py`** — `CodeIntelBenchEvaluator` implementing the
  `attoswarm.research.evaluator.Evaluator` protocol; composite metric
  (40% search quality × 60% mcp_bench), async with thread offloading,
  service-instance caching across candidate evaluations, deterministic
  train/eval split by task-id hash
- **`meta_loop.py`** — `MetaHarnessRunner` outer loop with `sweep` (random
  Gaussian perturbation) and `llm` (Claude-driven) proposer modes; tracks
  evolution history per candidate with hypothesis annotations; saves accepted
  configs back to `best_config.yaml`
- **`proposer.py`** — OpenRouter-backed LLM proposer that analyzes per-query
  failure breakdowns (which queries had MRR < 0.5, what files were missed),
  diffs current best from defaults, and proposes 3 candidate configs per
  iteration with explicit hypotheses; falls back to `ANTHROPIC_API_KEY` or
  sweep mode if no API key is available
- **`splits.py`** — deterministic hash-based train/eval split via
  `assign_split(task_id, eval_ratio=0.3, seed=42)`
- **`git_dataset.py`** — mines commits for ground-truth queries: commit
  message → search query, changed source files → relevant files; filters
  merges, chore/revert/version-bump commits, commits touching >15 or <2
  source files, messages shorter than 3 words
- **`ablation.py`** — signal-contribution measurement; disables one signal at
  a time and reports delta vs full-signal baseline
- **`experiment_search_quality.py`** — BEFORE vs AFTER rank-sensitive
  comparison producing MRR/NDCG/P@10/R@20 per repo
- **`experiment_20repos.py`** — bulk mcp_bench comparison across all
  available benchmark repos
- **`qualitative_tasks.py`** — 5-task agent-query side-by-side top-10
  comparison for human judgment
- **`paths.py`** — centralized tracked-vs-ephemeral path handling; reference
  configs live in `eval/meta_harness/configs/` (tracked), ephemeral outputs
  in `.attocode/meta_harness/results/` (gitignored); override via
  `ATTOCODE_META_HARNESS_RESULTS` env var
- **`__main__.py`** — CLI: `baseline | run | evaluate | report`

#### Search Scoring Parameterization

- **`SearchScoringConfig`** dataclass
  (`src/attocode/integrations/context/semantic_search.py`) extracting 24
  previously-hardcoded constants: BM25 base (`bm25_k1`, `bm25_b`), symbol
  name match boosts (`name_exact_boost`, `name_substring_boost`,
  `name_token_boost`), definition-type boosts (`class_boost`,
  `function_boost`, `method_boost`), path relevance (`src_dir_boost`),
  multi-term coverage (`multi_term_high_bonus`, `multi_term_med_bonus` +
  thresholds), file-type penalties (`non_code_penalty`, `config_penalty`,
  `test_penalty`), exact phrase bonus, deduplication cap
  (`max_chunks_per_file`), two-stage retrieval (`wide_k_multiplier`,
  `wide_k_min`, `rrf_k`)
- **`ContextAssemblyConfig`** extracting 21 constants from `bootstrap()` and
  `relevant_context()` in `src/attocode/code_intel/service.py`: token
  budget ratios (`summary_ratio`, `structure_ratio`, `conventions_ratio`,
  `search_ratio` + no-hint variants), size tier thresholds
  (`small_repo_threshold`, `large_repo_threshold`), explorer params
  (`explore_max_items`, `explore_importance_threshold`), symbol caps
  (`center_symbol_cap`, `neighbor_symbol_cap`), BFS depth limit
  (`max_depth`), preview limits (`param_preview_limit`,
  `base_preview_limit`, `method_preview_limit`)
- **`CodeIntelService.set_scoring_config()` /
  `set_context_config()`** — runtime config injection, thread-safe via
  `_init_lock` and live-update of `SemanticSearchManager.scoring_config`
  when already initialized

#### Algorithmic Signals (Phase 1) — previously computed, now wired into search ranking

- **File importance boost** — `score *= (1 + importance × importance_weight)`
  after BM25 scoring, using `FileInfo.importance` (PageRank from the
  dependency graph + hub scores + entry-point heuristics) maintained by
  `CodebaseContextManager`. Default `importance_weight=0.5`; ablation-measured
  contribution +0.4%.
- **NL embedding mode default flipped** from `"none"` to `"heuristic"` —
  generates natural-language summaries before embedding, bridging the
  concept-to-code vocabulary gap (e.g. "authentication middleware" vs
  `def middleware_auth(request)`). Overridable via
  `ATTOCODE_NL_EMBEDDING_MODE`.
- **Frecency boost** — `score *= (1 + min(frecency / 100, 0.3) ×
  frecency_weight)` after fusion; uses `FrecencyTracker` with exponential
  decay (3-day half-life in AI mode). Default `frecency_weight=0.2`;
  ablation-measured contribution ~0% until access patterns accumulate.
- **Cross-encoder reranking** — lazy trigger on low top-1 fused score
  implemented, then **disabled by default** after ablation showed −1.4% on
  code queries; the default `ms-marco-MiniLM-L-6-v2` is trained on web/QA,
  not code. Enable via `rerank_confidence_threshold > 0`.

#### Dependency Proximity Boost (Phase 2)

- **`_apply_dependency_boost()`** — after fusion, collect direct imports and
  importers of the top-N seed results via `DependencyGraph.get_imports()` /
  `get_importers()`; any result in that neighborhood gets
  `score *= (1 + dep_proximity_weight)`. Addresses the "supporting files
  invisible to keyword search" failure mode. Defaults:
  `dep_proximity_weight=0.3`, `dep_proximity_seed_count=5`.

#### Adaptive Fusion (Phase 3a)

- **Cross-modal agreement-based reweighting** — measures keyword top-1
  dominance (`kw_top / kw_second` ratio) and checks whether the keyword's
  top file appears in the vector list's top-3. When both conditions hold
  (`dominance ≥ kw_dominance_threshold` AND agreement), uses sharp
  `rrf_k_keyword_high_conf=10` + smooth `rrf_k_vector_low_conf=250` so
  keyword dominates fusion. Otherwise balanced `rrf_k` for both lists.
  Resolves the Python-repos-want-keyword vs C/Go-repos-want-vector tradeoff
  automatically per query without per-repo configuration.

#### Optimized Defaults

After 5 LLM-driven optimization rounds, all scoring + context parameters
updated to empirically-validated defaults. Notable changes:

| Parameter | Before | After |
|-----------|--------|-------|
| `bm25_k1` | 1.5 | **2.2** |
| `bm25_b` | 0.75 | **0.3** |
| `name_exact_boost` | 3.0 | **5.0** |
| `name_substring_boost` | 2.0 | **3.0** |
| `class_boost` | 1.3 | **1.8** |
| `function_boost` | 1.15 | **1.4** |
| `multi_term_high_bonus` | 1.4 | **2.5** |
| `exact_phrase_bonus` | 1.2 | **3.0** |
| `max_chunks_per_file` | 2 | **8** |
| `wide_k_multiplier` | 5 | **12** |
| `wide_k_min` | 50 | **150** |
| `rrf_k` | 60 | **60** (unchanged — adaptive fusion overrides per-list) |

Ground-truth configs saved at
`eval/meta_harness/configs/baseline_original.yaml` (pre-optimization state)
and `eval/meta_harness/configs/best_config.yaml` (optimized).

#### Validation

- **Per-repo MRR deltas** measured via
  `python -m eval.meta_harness.experiment_search_quality`:
  attocode +26% (0.444 → 0.562), fastapi +23% (0.217 → 0.267), pandas +42%
  (0.229 → 0.325), redis +32% (0.479 → 0.633), gh-cli −3pt (0.167 →
  0.135). Overall 30-query weighted MRR: **0.330 → 0.414 (+25.5%)**.
- **Signal ablation** via `python -m eval.meta_harness.ablation` confirms
  each kept signal's contribution and validates the reranker-off decision.
- **Qualitative comparison** via `python -m
  eval.meta_harness.qualitative_tasks` on 5 representative queries (concept,
  symbol, task, domain, structural) — AFTER returns cleaner, more focused
  top-10 (test/docs noise filtered out) in 5/5 tasks.

#### Documentation

- **`docs/guides/meta-harness-optimization.md`** — full framework guide
  covering quick-start, architecture, parameter reference, proposer modes,
  ground-truth sources, validation results, configuration artifacts,
  extension, limitations
- **`docs/guides/semantic-search.md`** updated with `SearchScoringConfig`
  reference, adaptive fusion section, algorithmic signals table
- **`docs/guides/evaluation-and-benchmarks.md`** cross-links the new guide
- **`.claude/skills/meta-harness-code-intel/SKILL.md`** — proposer guidance
  used by the LLM outer loop

### Removed

- **Azure OpenAI adapter** (`src/attocode/providers/azure.py`) — OpenAI-compatible routing remains available via the OpenAI and OpenRouter providers.
- **Pack YAML taint loader** (`src/attocode/code_intel/rules/packs/taint_loader.py`) — `TaintSourceDef` / `TaintSinkDef` / `TaintSanitizerDef` models remain in `rules/model.py` for future dataflow work; language packs continue to ship rule YAML under each pack’s `rules/` directory.
- **Centralized defaults module** (`src/attocode/defaults.py`) — execution budget presets live in `types/budget.py`; optional feature wiring uses `FeatureConfig` in `agent/feature_initializer.py`.
- **`attoswarm.replay.attocode_bridge`** — experimental Attocode replay bridge removed from the `attoswarm` package.

## [0.2.20] - 2026-04-14

### Added — Rule Engine Expansion, Benchmarking, & Ecosystem

Major expansion of the rule engine with Semgrep-style features, a publishable
code intelligence benchmark, and community rule ecosystem tooling.

#### Rule Engine (Part A)

- **Metavariable support** (`metavar.py`): `$FUNC`, `$ARG`, `$STR`, `$NUM`,
  `$EXPR`, `$TYPE`, `$...` pattern variables with type-hinted regex, back-
  references, `metavariable-regex` and `metavariable-comparison` post-match
  constraints, message interpolation, and metavar-aware autofix templates
- **Boolean combinators** (`combinators.py`): `pattern-either`, `pattern-not`,
  `pattern-inside`, `pattern-not-inside` composition with indentation-aware
  scope detection and function-boundary awareness
- **Rule testing framework** (`testing.py`): `# expect:`, `# ok:` (FP guard),
  `# todoruleid:` (known-missing) annotations; `RuleTestRunner` with
  `validate_inline_test_cases` for YAML rule self-checks
- **SARIF v2.1.0 output** (`sarif.py`): GitHub Code Scanning compatible with
  CWE relationships, few-shot examples in property bags, `help.markdown`
- **CI runner** (`ci.py`): `CIRunner` with diff-only scanning via `git diff`,
  severity-based exit codes, `.attocode/ci.yaml` config, GitHub Actions
  annotations with proper `%`/newline encoding
- **Rule profiling** (`profiling.py`): per-rule timing, TP/FP feedback,
  confidence calibration (`calibrated_confidence = tp / (tp + fp)` at 5+
  samples), persistent `.attocode/rule_feedback.json`
- **Community registry** (`marketplace.py`): `validate_pack()` with manifest/
  regex/uniqueness/inline-test checks, `install_remote_pack()` with path-
  traversal sanitization, `search_packs()`, `prepare_pack_for_publish()`
- **Semgrep import** (`importers/semgrep.py`): converts Semgrep YAML rules to
  attocode format — patterns, `pattern-either`, composite `patterns`, CWE,
  severity mapping, metavariable constraints, autofix

#### New MCP Tools (8)

- `test_rules` — run annotated fixture tests against rules
- `ci_scan` — CI-style scan with SARIF/annotations/summary output
- `rule_stats` — profiling stats and calibration data
- `rule_feedback` — record TP/FP for confidence calibration
- `search_community_packs` — search community rule registry
- `install_community_pack` — install from Git with validation
- `validate_pack_tool` — validate packs before publishing
- `import_rules` — convert rules from Semgrep format

#### Benchmarking (Part B)

- **Rule accuracy benchmark** (`eval/rule_accuracy/`): corpus of 46 annotated
  files across 6 languages, 13 CWE categories; precision/recall/F1 per rule,
  per CWE, per language; CASTLE Score (triage-burden-weighted); confidence
  calibration with ECE measurement; regression detection with baseline snapshots
  - Current: **F1=0.87**, P=0.87, R=0.87 across 57 rules
  - Calibration: ECE=0.22 (confidence scores over-optimistic)
- **Publishable `code-intel-bench`** (`eval/mcp_bench/`): first code-intelligence
  MCP benchmark — 120 tasks across 8 categories (orientation, symbol search,
  semantic search, dependency tracing, impact analysis, architecture, security
  scanning, dead code), 20 repos, 3 reference adapters (attocode, ripgrep,
  ast-grep), deterministic + ground-truth scoring pipeline
- **Rule performance profiling** (`eval/rule_profiling/`): per-rule timing,
  effectiveness index, dead rule detection (82 dead rules identified in corpus)
- **LLM FP filtering** (`eval/llm_fp_filter/`): Haiku-based TP/FP classifier
  with benchmark harness against ground truth

#### Documentation

- `docs/rule-format-spec.md` — canonical YAML schema spec for agent-native rules
- `docs/explain-dont-flag.md` — positioning: "Explain, Don't Just Flag"

### Changed

- `executor.py`: dual path — composite patterns (combinators) and simple patterns
  (metavar-aware) with capture extraction and constraint checking
- `loader.py`: detects `$VAR` metavariables, `patterns`/`pattern-either` keys,
  `metavariable-regex`/`metavariable-comparison` constraints in YAML
- `model.py`: `UnifiedRule` gains `metavars`, `metavar_regex`,
  `metavar_comparison`, `composite_pattern` fields; `EnrichedFinding` gains
  `captures`; `AutoFix` gains `uses_metavars`
- `rule_tools.py`: module docstring updated, `_get_registry` restored double-
  checked locking, `format` parameter renamed to `source_format`

### Fixed

- `metavar.py`: unrecognized comparison operator now fails closed (was silently passing)
- `testing.py`: `parse_annotations` handles `OSError`; `_finding_matches_rule`
  removed overly broad substring match; `validate_inline_test_cases` matches
  per-line (consistent with executor)
- `profiling.py`: `_timers` dict accessed under lock in `start()`/`stop()`
- `sarif.py`: URI field uses forward slashes on all platforms
- `ci.py`: hunk parser uses dedicated regex; GitHub annotations encode special
  chars; `diff_only` handles absolute paths
- `marketplace.py`: `pack_name` sanitized against path traversal; manifest
  existence checked before parsing; inline `test_cases` use per-line matching
- `rule_tools.py`: `install_pack` registry reset under lock; empty
  `_get_project_dir()` returns explicit error
- `importers/semgrep.py`: `metavariable-regex` properly converted from Semgrep
  format (`{"metavariable": "$VAR", "regex": "..."}` → `{"VAR": "..."}`)

### Tests

- **1055 tests** total (up from 75 in 0.2.19 rule engine baseline)
- New test files: `test_metavar.py` (30), `test_combinators.py` (22),
  `test_sarif.py` (14), `test_ci_runner.py` (15), `test_profiling.py` (17),
  `test_testing_framework.py` (22), `test_rules_integration.py` (7),
  `test_marketplace.py` (18), `test_rule_tools.py` (16),
  `test_edge_cases.py` (32), `test_rule_accuracy.py` (16),
  `test_mcp_bench.py` (18)

## [0.2.19] - 2026-04-13

### Added — Pluggable Rule-Based Analysis Engine

PerfInsights-inspired multi-language analysis framework with language packs,
custom rules, and agent-optimized output. The connected coding agent receives
structured findings with code context, antipattern explanations, few-shot
examples, and fix suggestions — everything needed for LLMCheck-quality
triage without running a separate LLM.

- **4 new MCP tools**: `analyze`, `list_rules`, `list_packs`, `register_rule`
  (47 total MCP tools, up from 43)
- **5 language packs** (Go, Python, TypeScript, Rust, Java) with 32 rules:
  - Go: PerfInsights-inspired perf antipatterns (`fmt.Sprintf` allocation,
    `strings.ToLower` vs `EqualFold`, `defer` in loop, mutex over I/O,
    error string comparison), security (SQL injection, command injection,
    TLS verification), correctness
  - Python: mutable default args, bare except, string concat in loops,
    dict.keys() iteration, isinstance chains
  - TypeScript/JS: sequential await in loop, array push spread, console.log,
    any type, optional chaining
  - Rust: unwrap without context, clone in hot loop, todo!() left in code,
    unsafe blocks
  - Java/Kotlin: string concat in loops, catch generic Exception, SQL
    concatenation, synchronized I/O
- **Taint definitions per pack**: Go (3 sources, 10 sinks, 4 sanitizers),
  Java (2 sources, 4 sinks) — YAML-driven, extensible
- **Deterministic pre-filter pipeline**: dedup, test-file severity demotion,
  confidence threshold — reduces noise before the agent sees findings
- **Finding enricher**: 10-line code context windows, enclosing function
  detection, few-shot examples, suggested fixes in every finding
- **Plugin system**: `.attocode/plugins/<name>/` with `plugin.yaml` manifest
  and `rules/*.yaml` — user-defined analysis rules auto-loaded alongside packs
- **Custom rules**: `.attocode/rules/*.yaml` with expanded format supporting
  `explanation`, `examples`, `fix`, `category`, `confidence` fields
- **Unified rule model**: all 141 rules (109 builtin + 32 pack) share one
  `UnifiedRule` shape with Clippy-inspired categories (correctness, suspicious,
  complexity, performance, style, security, deprecated)
- **Thread-safe registry**: `RuleRegistry` with locking for concurrent MCP calls
- **65 new tests** in `tests/unit/code_intel/test_rules_engine.py`

## [0.2.18] - 2026-04-11

### Added — Code Intel Reproducibility & State Tracking

Phases 1 → 3a of the reproducibility subsystem. Local-first surface landed
complete; the HTTP API covers snapshot descriptors, repo-scoped GC, and
pin fields on search responses. Docs: [Reproducibility Guide](docs/guides/code-intel-reproducibility.md)
and [Walkthrough](docs/guides/reproducibility-walkthrough.md).

- **Retrieval pins** (Phase 1): `pin_current`, `pin_resolve`, `pin_list`,
  `pin_delete`, `verify_pin` MCP tools plus an auto-stamped `index_pin`
  footer on every ranked-result tool (`semantic_search`, `fast_search`,
  `regex_search`, `repo_map`, `frecency_search`, etc.). Pin ids are
  deterministic: `pin_<hex20>` derived from a SHA-256 manifest hash.
  Persisted to `.attocode/cache/pins.db` via `PinStore`.
- **Portable snapshots** (Phase 2a): `snapshot_create`, `snapshot_list`,
  `snapshot_delete`, `snapshot_restore`, `snapshot_diff` MCP tools.
  Bundles every SQLite store (via live backup API) + trigram files into a
  single `.atsnap.tar.gz` archive. Manifest format is forward-compatible
  with Phase 3b's OCI push/pull adapter.
- **Named overlays** (Phase 2c): `overlay_create`, `overlay_list`,
  `overlay_status`, `overlay_activate`, `overlay_delete` MCP tools for
  switching between known-good working sets without reindexing.
- **Embedding rotation** (Phase 2b): six-state state machine
  (`embeddings_rotate_start` → `_step` → `_cutover` → `_gc_old`, plus
  `_status` and `_abort`) lets you migrate to a new embedding model
  without wiping existing vectors. Staging happens in `vectors_rotating`;
  the primary `vectors` column is untouched until atomic cutover.
- **Surgical reset tools**: `clear_symbols`, `clear_embeddings`,
  `clear_trigrams`, `clear_kw_index`, `clear_learnings`, `clear_adrs`,
  `clear_all`, `cas_clear` — all default to `confirm=False` dry-run.
- **Export / import**: `export_learnings` / `import_learnings` (JSONL),
  `export_adrs_markdown` / `import_adrs_markdown` for durable
  human-readable serialization of the memory store and ADR store.
- **Status / verify**: `cache_status_all`, `embeddings_status`,
  `verify_all_caches(deep=False)`, `migrate_cache(dry_run=True, resume=True)`
  tools for inspecting the cache manifest and catching drift without
  shelling out to `sqlite3`.
- **GC + orphan scan**: `gc_preview(min_age_days=7.0)`,
  `gc_run(min_age_days=30.0, confirm=False)`,
  `orphan_scan(auto_archive=False)` for CAS cleanup and anchor repair.
- **HTTP API additions** (Phase 3a): `POST/GET/GET/{id}/DELETE
  /api/v1/orgs/{org_id}/repos/{repo_id}/snapshots` for server-side
  snapshot descriptors; `POST /gc` and `GET /gc/stats` for repo-scoped
  GC; `PATCH /repos/{id}` with `target_org_id` for cross-org moves;
  every `/api/v2/projects/{project_id}/search` response now returns
  `pin_id` and `manifest_hash` fields (matching the stdio footer format).
- **Shared primitives**: new `src/attocode/code_intel/artifacts/` package
  with `compute_action_hash`, `Provenance` dataclass, and `RetrievalPin`.
  Used by both the stdio and HTTP sides.
- **Neutral `project_dir` module**:
  `src/attocode/code_intel/project_dir.py` hosts `_get_project_dir` and
  `_walk_up` so HTTP providers can resolve project paths without
  importing `mcp` — `_shared.py` re-exports for backward compat with the
  ~25 existing call sites.
- **MCP-free `pin_store`**:
  `src/attocode/code_intel/tools/pin_store.py` hosts the pure pin
  helpers (`PinStore`, `_compute_current_manifest_hashes`,
  `compute_and_persist_pin`). `pin_tools.py` re-exports for stdio use
  but HTTP providers import directly, avoiding the `_shared.py` MCP
  runtime dependency.
- **Migrations 016–018**: embedding provenance columns
  (`embedding_model`, `embedding_model_version`, `embedding_dim`,
  `produced_at`, `blob_oid`, `action_hash`, `embedding_provenance`
  JSONB), `provenance` table, `repo_snapshots` +
  `repo_snapshot_components` tables.

### Fixed — Reproducibility invariants

- **Killed the destructive dim-change path**: `ensure_vector_column()`
  no longer calls `UPDATE embeddings SET vector = NULL` on dimension
  mismatch. Replaced with `ensure_vector_columns(primary_dim,
  shadow_dim=None)` which raises `EmbeddingDimensionMismatchError`
  instead of silently wiping data.
- **Repo-scoped GC**: `ContentStore.gc_unreferenced` and
  `EmbeddingStore.gc_orphaned` now accept an optional `repo_id` kwarg
  that scopes the `DELETE` through `branches.repo_id` via a JOIN on
  `branch_files`. The HTTP `/gc` route always passes it; background
  workers retain the global-sweep behavior.
- **Rotation lock invariant**: vector-store writes
  (`upsert`, `upsert_batch`, `clear_all`, `clear_by_model`,
  `delete_by_file`) raise `VectorStoreRotationActiveError` during any
  rotation state in `{pending, backfilling, ready_to_cutover,
  cutover_done}`. The `clear_embeddings` MCP tool has the same guard.
- **Cross-process cache invalidation**: `VectorStore` reads a
  `_rotator_cache_ver` row from `store_metadata` at the start of every
  search and bumps its local cache version if another process
  completed a cutover.
- **Deterministic snapshot manifest hash**: `_compute_manifest_hash`
  sorts components by `(name, digest)` (not just `name`) so multiple
  embedding models under `embeddings.{model}` can't produce hash flap
  from DB iteration order. Embedding components are keyed as
  `embeddings.{model}:{version}` for per-version distinctness.
- **Multi-project pin isolation**:
  `LocalSearchProvider.semantic_search` now passes
  `self._svc.project_dir` into `compute_and_persist_pin`, so an HTTP
  process serving multiple projects via `register_project` never writes
  pin rows into the wrong repo's `pins.db`. Codex round-4 P2 #2 fix.
- **`pin_tools` monkeypatch correctness**: `_stamp_pin` now resolves
  `_get_project_dir()` via LOAD_GLOBAL in the pin_tools namespace and
  passes it explicitly into the `pin_store` helpers, so test fixtures
  that monkeypatch `pin_tools._get_project_dir` flow through correctly.
  Codex round-4 P2 #1 fix.
- **Stamped pins are persisted**: `_stamp_pin` now writes to `PinStore`
  by default (previously ephemeral) and the footer prints the full
  64-char `manifest_hash` (previously truncated with `…`). Codex round-2
  M3 fix.
- **Portable snapshot manifest**: snapshot `manifest.json` stores only
  the project basename in `project_name`, never the absolute path, so
  snapshots don't leak workstation layout when shared. Codex round-2 m2.
- **Snapshot diff by (name, archive_path)**: `snapshot_diff` now keys
  the diff dict on `(name, archive_path)` tuples so trigram components
  with different archive paths don't collide. Codex round-2 M8.
- **`orphan_scan` archive semantics**: `auto_archive=True` sets
  `status='archived'` via `MemoryStore.archive_by_id` instead of
  hard-deleting, so orphaned learnings can be inspected or restored.
  Codex round-1 B2 fix.

## [0.2.17] - 2026-04-07

### Added

#### Security Scanning Expansion (35 to 101 Rules)
- 30 new OWASP Top 10 anti-pattern rules across Python, JS/TS, Go, Java/Kotlin, Ruby: SQL injection (%-formatting, concatenation), command injection, SSRF (dynamic URL construction), path traversal, insecure deserialization (marshal), weak PRNG, debug mode, hardcoded IPs, CORS wildcard, NoSQL injection, prototype pollution, open redirects, unsafe RegExp, jQuery .html() XSS, Go fmt.Sprintf SQL, Go InsecureSkipVerify, Java XXE/deserialization/weak ciphers, Ruby system/send
- 35 framework-specific rules: Django (8), Flask (5), Express (7), Spring (6), Rails (5), General (4) covering mark_safe, csrf_exempt, debug toolbar, hardcoded secrets, ALLOWED_HOSTS wildcard, insecure session cookies, send_file traversal, default CORS, template literal SQL, JWT decode without verify, actuator exposure, html_safe, permit!, GraphQL introspection, httpOnly=false, and more

#### Custom Security Rule Language
- `.attocode/rules/*.yaml` user-defined security patterns with id, pattern (regex), message, severity, cwe, languages, scan_comments, and optional fix (search/replace autofix template)
- `custom_rules.py` module: `load_custom_rules()` validates and loads YAML rule files; `get_autofix_from_rules()` extracts fix templates; rules merged into scanner pipeline at scan time
- Support for single-rule and multi-rule YAML files, graceful handling of missing PyYAML

#### Security Autofix Diff Generation
- `fix_diff` field on `SecurityFinding` dataclass with unified diff format for mechanical fixes
- `_AUTOFIX_TEMPLATES` for 4 built-in patterns: yaml.safe_load, shell=False, tempfile.mkstemp, verify=True
- Custom rule autofixes from YAML `fix` field merged into pipeline
- `format_report()` renders autofix diffs inline with findings

#### Intra-Procedural Data Flow Analysis
- `dataflow.py` taint tracking engine: tracks sources (request params, input(), sys.argv, environ) through variable assignments to sinks (SQL, shell, file I/O, HTTP, HTML) within individual functions
- Supports Python and JavaScript/TypeScript with const/let/var declaration handling
- `dataflow_scan` MCP tool: reports CWE-89 (SQLi), CWE-78 (CMDi), CWE-79 (XSS), CWE-22 (path traversal), CWE-918 (SSRF)
- Variable extraction from f-strings, .format(), %-formatting, template literals, and concatenation

#### Code-Optimized Embedding Model
- `CodeEmbeddingProvider` class with BAAI/bge-base-en-v1.5 (768-dim, ~440MB) for code-specific semantic search
- Auto-detect order: BGE (code-optimized) > all-MiniLM-L6-v2 > OpenAI > null fallback
- Explicit `"bge"` option via `ATTOCODE_EMBEDDING_MODEL=bge`

#### Semantic Search Quality Uplift
- `_expand_query()`: AST-aware query expansion with language hints and construct-related terms (e.g. "auth" expands with "login", "token", "session")
- `_summarize_code_to_nl()`: heuristic NL summarization of code symbols for BM25 index
- All search paths (vector, keyword, two-stage, fallback) now use expanded queries

#### regex_search MCP Tool
- User-facing trigram-accelerated regex search with clean file:line: text output format
- Hardcoded selectivity threshold, brute-force fallback when trigram index unavailable

#### Agent-Optimized Composite Tools
- `review_change` MCP tool: unified security + conventions on changed files; auto-detects git-modified files
- `explain_impact` MCP tool: impact analysis + community detection + temporal coupling narrative with risk assessment
- `suggest_tests` MCP tool: test file discovery via naming conventions, imports, and indirect coverage

#### Architecture Drift Detection
- `architecture_drift.py` module: loads `.attocode/architecture.yaml` boundary definitions (layers, allowed/denied rules, file-level exceptions)
- `check_drift()` compares actual dependency graph against declared rules; HIGH (deny) and MEDIUM (unlisted) severity
- `architecture_drift` MCP tool registered in server

#### Go Symbol Extraction Improvements
- `_find_go_doc_comment()`: extracts consecutive // doc comment lines preceding declarations
- `_extract_go_receiver()`: captures method receiver type as parent_class
- Go visibility detection: uppercase = public, lowercase = private
- `var_types` field on `_LangConfig`; Go config includes const_declaration, var_declaration
- Doc comments wired through to FileAST via codebase_ast.py

### Changed
- `SecurityScanner` loads custom rules and autofixes from `.attocode/rules/` at init
- `_scan_content()` checks both built-in and custom autofix templates
- BM25 index builder includes NL summaries of function/class names for better query matching
- `search()` method accepts `expand_query` parameter (default True)
- Server tool count updated from 40 to 47

### Tests
- 284 new tests across 8 test files (283 pass, 1 xfail for Go parenthesized var block)
- `test_embeddings.py` (21): CodeEmbeddingProvider, auto-detect routing, caching, NullEmbeddingProvider
- `test_new_security_rules.py` (107): all 30 new OWASP rules with positive + negative assertions
- `test_security_autofix.py` (37): autofix templates, fix_diff generation, unified diff format, report rendering
- `test_search_tools.py` (+7): regex_search matching, case sensitivity, max_results, path filter
- `test_go_symbols.py` (33): visibility, config, doc comments, method receivers, const/var, integration
- `test_dataflow.py` (22): variable extraction, function parsing, Python/JS taint, report formatting
- `test_architecture_drift.py` (23): layer classification, YAML loading, deny/allowed violations, exceptions, formatting

## [0.2.16] - 2026-04-05

### Added

#### Code-Intel Install Validation & Bundles
- `attocode code-intel probe-install <target>` — runtime MCP probing for installed file-based assistant configs; resolves `${workspaceFolder}` placeholders, supports local/user scopes, and optionally exercises `project_summary` when the install config pins a project path
- `ResolvedInstallSpec` in `installer.py` plus `resolve_install_spec()` helpers — normalizes installed MCP target configs across JSON/TOML/YAML-backed assistants so install status and probe flows share one source of truth
- `attocode code-intel bundle export` / `bundle inspect` — export portable local code-intel bundles and inspect bundle metadata, artifact presence, sizes, and SHA-256 hashes
- Bundle metadata now records schema version, creation timestamp, project name, bundled artifact inventory, and the shipping `attocode` version for release/debugging workflows

#### GlassWorm-Class Supply-Chain Detection
- 7 new anti-pattern rules in `security_scan` targeting stealth supply-chain malware (NPM/VS Code marketplace attacks):
  - `invisible_unicode_run` (HIGH, CWE-506) — detects runs of zero-width / variation-selector / tag-character steganographic payloads; scans comment lines since that is a common hiding spot
  - `js_eval_on_decoded`, `js_eval_on_buffer`, `js_eval_on_fromcharcode` (CRITICAL, CWE-94) — compound obfuscation patterns where JavaScript runs dynamic code on `atob`/`Buffer.from(..., 'base64')`/`String.fromCharCode` output
  - `python_eval_on_b64decode`, `python_exec_on_codecs_decode`, `python_exec_on_marshal_loads` (CRITICAL, CWE-94) — Python equivalents covering base64 decode, codecs/zlib/bytes.fromhex, and marshal.loads
- Additional JavaScript obfuscation heuristics: `js_dynamic_require_concat` for Shai-Hulud-style dynamic `require()` string assembly and `js_settimer_string_arg` for string-based `setTimeout`/`setInterval` execution
- `scan_comments` field on `SecurityPattern` dataclass — allows individual patterns to opt into scanning comment lines (previously all comments were globally skipped)
- Install-hook scanner in `DependencyAuditor._audit_install_hooks` — flags `package.json` `preinstall`/`install`/`postinstall` scripts containing obfuscation or remote-fetch indicators (curl-piped-to-shell, remote scripts, inline `node -e`, `child_process` require, eval/atob/base64)
- Shared `iter_pattern_matches` generator in new `src/attocode/integrations/security/matcher.py` — consolidates comment-skip, language-filter, and per-pattern iteration logic used by both the filesystem scanner and the DB-backed scanner

## [0.2.15] - 2026-04-04

### Added

#### Frecency-Boosted Search
- Frecency tracker (`integrations/context/frecency.py`) — SQLite-backed file access scoring with exponential decay (10-day human / 3-day AI half-life), git modification bonuses, and batch scoring
- `frecency_search` MCP tool — regex search with frecency-boosted ranking, two-phase file ordering (high-frecency files searched first), trigram pre-filtering
- `track_file_access`, `get_file_frecency`, `get_frecency_leaderboard`, `get_frecency_stats`, `clear_frecency` MCP tools
- Frecency leaderboard implementation with ranked output by score

#### Fuzzy Search (Smith-Waterman)
- Smith-Waterman fuzzy matcher (`integrations/context/fuzzy.py`) — typo-resistant search via local sequence alignment with affine gap penalties
- `fuzzy_search` MCP tool — line-level fuzzy matching across files with configurable score threshold
- `fuzzy_filename_search` MCP tool — find files by partial/typo'd filename
- `fuzzy_score` MCP tool — debug tool for inspecting match quality between pattern and text

#### Cross-Mode Search Suggestions
- Cross-mode search engine (`integrations/context/cross_mode.py`) — "did you mean" suggestions across file-name and content search modes
- `suggest_when_file_search_finds_nothing` MCP tool — grep fallback when filename search returns no results
- `suggest_when_grep_finds_nothing` MCP tool — filename fallback when content search returns no results
- `cross_mode_search` MCP tool — combined search across both modes

#### Query Constraints (fff-style Filters)
- Query constraint parser (`integrations/context/query_constraints.py`) — supports `git:modified`, `git:staged`, `!pattern`, `path/`, `*.ext`, `./**/*.py` filters
- `parse_query_with_constraints`, `filter_files_with_constraints`, `list_modified_files` MCP tools
- Git porcelain XY parsing — reads both index and worktree columns for accurate status

#### Query History & Combo Boosting
- Query history tracker (`integrations/context/query_history.py`) — SQLite-backed tracking of query-to-file selections with combo boost scoring (3+ selections trigger boost)
- `track_query_result`, `get_query_combo_boost`, `get_top_results_for_query`, `get_query_history_stats`, `clear_query_history` MCP tools

#### Code-Intel Testing Infrastructure
- `code_intel/testing/` package — fixtures, helpers, and mocks for MCP tool tests
- 9 new tool test modules covering ADR, analysis, dead code, distill, history, learning, LSP, navigation, readiness, search, and server tools
- Test conftest with shared project fixtures and mock services

### Fixed
- **Git argument injection** — added `--` separator before file paths in git subprocess calls (`frecency_tools.py`, `query_constraints.py`)
- **Git status parsing** — `_run_git_status()` and `list_modified_files()` now read both XY columns of porcelain output, fixing invisible working-tree-only modifications
- **Cross-mode search labels** — renamed methods to `suggest_content_matches()` / `suggest_filename_matches()` and fixed output labels that said "File search results" for grep results
- **Frecency tracker singleton** — unified to single thread-safe `get_tracker()` via `_shared.py`; removed duplicate non-locking construction
- **Gitignore-aware file walking** — `frecency_search`, `fuzzy_search`, `fuzzy_filename_search`, and cross-mode suggestions now filter via `IgnoreManager`, skipping `.gitignore`d paths
- **BM25 cache save on duplicate doc IDs** — `_save_kw_cache()` uses `INSERT OR REPLACE` to handle multiple functions with the same name in one file (e.g. test helpers), fixing silent cache save failures

### Changed

#### Semantic Search Performance: Incremental Cache + Trigram Pre-filter
- **BM25 keyword index disk cache** — `_build_keyword_index()` now persists the full inverted index to `.attocode/index/kw_index.db` (SQLite/WAL) with file mtime tracking; subsequent searches load from cache and only re-parse changed files instead of rebuilding from scratch (176x speedup on warm cache in smoke test: 5.8s → 33ms)
- **Trigram pre-filtering for keyword search** — before BM25 scoring, queries the existing trigram index with each query token (UNION semantics) to narrow candidates to files containing at least one term; skips scoring documents from non-matching files with zero accuracy loss (BM25 IDF still uses full corpus stats)
- **Numpy-accelerated vector search** — `VectorStore.search()` now uses numpy BLAS matrix-vector multiply for batch cosine similarity instead of a pure Python per-vector loop; in-memory vector cache with version-based invalidation on upsert/delete; `np.argpartition` for O(N) top-k selection. 183x speedup at 10K vectors (245ms → 1.3ms), 100K vectors searched in 15ms. Falls back to pure Python if numpy unavailable.
- `invalidate_file()` now marks entries stale in the keyword cache and clears the trigram index reference

#### Other
- `frecency_search` uses two-phase file ordering: collects candidate paths, pre-sorts by frecency score, then reads content — ensures high-frecency files appear in results regardless of alphabetical order
- Extracted `_empty_frecency()` helper to replace repeated inline `FrecencyResult` constructions
- `_get_frecency_tracker()` moved to `_shared.py` for single source of truth across tool modules

## [0.2.14] - 2026-04-01

### Added

#### Code-Intel Installer: 13 New Auto-Install Targets
- Expanded `attocode code-intel install` from 10 to 22 supported targets
- Moved OpenCode from manual instructions to full auto-install (`~/.config/opencode/config.json`)
- Added project-scoped JSON targets: Roo Code (`.roo/mcp.json`), Trae (`.trae/mcp.json`), Kiro (`.kiro/settings/mcp.json`), Firebase Studio (`.idx/mcp.json`), Continue.dev (`.continue/mcp.json`)
- Added global JSON targets: Gemini CLI (`~/.gemini/settings.json`), Amazon Q Developer (`~/.aws/amazonq/mcp.json`), GitHub Copilot CLI (`~/.copilot/mcp-config.json`), Junie (`~/.junie/mcp/mcp.json`)
- Added Amp/Sourcegraph with nested `amp.mcpServers` key (`.amp/settings.json`)
- Added YAML targets: Hermes Agent (`~/.hermes/config.yaml`, `mcp_servers` key) and Goose (`~/.config/goose/config.yaml`, `extensions` key)
- Gemini CLI, Junie, and Amp support `--global` for user-level installation

#### LSP: Completions, Call Hierarchy, and Workspace Symbols
- Added LSP completion suggestions at cursor position (`lsp_completions`) — shows available types, methods, and properties with type info and documentation
- Added LSP incoming call hierarchy (`lsp_incoming_calls`) — finds all callers of the symbol at a given position
- Added LSP outgoing call hierarchy (`lsp_outgoing_calls`) — finds all callees of the symbol at a given position
- Added LSP workspace symbol search (`lsp_workspace_symbol`) — searches symbols by name across the entire workspace via indexed workspace/symbol request
- New MCP tools: `lsp_completions`, `lsp_incoming_calls`, `lsp_outgoing_calls`, `lsp_workspace_symbol`
- New REST API endpoints (v1 text + v2 structured): `/lsp/completions`, `/lsp/workspace_symbol`, `/lsp/incoming_calls`, `/lsp/outgoing_calls`
- TypeScript call hierarchy parser in `integrations/lsp/hierarchy.py` — BFS traversal over call graph edges
- `lsp_completions_data()`, `lsp_workspace_symbol_data()`, `lsp_incoming_calls_data()`, `lsp_outgoing_calls_data()` service methods
- `CALL_HIERARCHY` feature flag gates call hierarchy tools

#### Progressive AST Hydration and Skeleton Indexing
- **Skeleton-first indexing**: AST service now indexes a lightweight skeleton (file tree + import adjacency) immediately on startup, enabling `dependency_graph`, `relevant_context`, and other graph tools to work before full parsing completes
- **Progressive hydration**: Full AST parsing (`indexing_depth="eager"`) runs in background thread pool, upgrading symbol coverage incrementally
- `hydration_status()` MCP tool and REST endpoint — returns current hydration tier, phase, parse coverage, reference coverage, and embedding status
- `ASTService.start_hydration()` background thread for auto-hydration after skeleton index
- `bootstrap` tool improved to query hydration status and include semantic search results for task context
- `hydration_snapshot` field on `IndexingStatus` — point-in-time snapshot of hydration state
- `AutoCompaction` — automatic context compaction with configurable memory threshold

#### Feature Flag System
- Feature flag registry in `integrations/feature_flags/` — environment-variable-driven flags wired into `AgentContext`
- `_init_feature_flags()` called first in `initialize_features()` so other features can query flags on init
- `feature(name)` function to check flag state from anywhere in the codebase
- `CALL_HIERARCHY` flag gates call hierarchy tool registration

#### Tool Execution Enhancements
- **Pattern Rule Engine**: `PatternRuleEngine` in `integrations/safety/pattern_rules.py` — loads CC-style permission rules from `.attocode/rules`, pattern matching over tool names and arguments
- **Tool Deferral**: `ToolDeferral` in `integrations/tool_deferral/` — defers tool calls to a later turn based on cost thresholds and context pressure
- **Lifecycle Integration**: `LifecycleManager` in `integrations/lifecycle/` — manages agent session lifecycle, shutdown hooks, and graceful teardown
- **Path Security**: `PathSecurityValidator` in `integrations/path_security/` — validates file paths against project boundaries and security policies

#### Installer and Integration Improvements
- **GSD MCP Integration**: Added `install_gsd()` and `uninstall_gsd()` for `.gsd/mcp.json` (project) and `~/.gsd/mcp.json` (global/user)
- **Dynamic Project Directory Resolution**: `_get_project_dir()` now walks up from CWD looking for `.git/` or `.attocode/` markers when `ATTOCODE_PROJECT_DIR` is not set
- **Remote Config in Server CLI**: `--serve` command now loads `~/.attocode/config.toml` remote settings when not in `--local-only` mode
- **OpenCode Installer**: Fixed to use correct `mcp` top-level key and `type: local` / `command` as single array format
- **Amazon Q, Copilot CLI, Hermes, Goose**: `--project` omitted when installing at user/global scope so the server dynamically uses the host's working directory
- **`_find_command()`**: Added `uv run` check — prefers `uv run attocode-code-intel` when `uv` is available and `pyproject.toml` declares the script
- **`--local-only` default**: `_build_server_entry()` now defaults to `local_only=True`, preventing spurious remote connection attempts in stdio MCP hosts

#### API and Service Improvements
- `RemoteTextService.hydration_status()` — mirrors the MCP `hydration_status` endpoint for remote mode
- `bootstrap` tool now accepts `task_hint` parameter for relevance-scored semantic search results
- MiniMax provider: `openai_compat` streaming support for OpenAI-compatible endpoints; `OpenAICompatProvider` base class for shared streaming handling
- Auto-compaction triggered on memory threshold in `AutoCompaction`

#### Other
- `_notify_file_changed()` tool for notifying the server about externally modified files — updates AST index and invalidates stale semantic search embeddings
- OpenAI-compatible provider in `providers/openai_compat.py`

## [0.2.13] - 2026-03-31

### Added
- **Microcompact**: Per-turn tool result decay with configurable `ToolDecayProfile` for 11 built-in tools. Low-priority results (glob, web_fetch) expire faster than high-priority ones (edit, write).
- **Fork Subagent Prompt Cache**: Subagents can inherit parent's system message byte-for-byte via `build_forked_messages()`, enabling LLM prompt cache hits (est. 60-80% input cost savings).
- **Attachment-Based Context Injection**: Dynamic content (tool listings, MCP instructions, skills) moved from system prompt into separate attachment messages for cache stability.
- **LoopDeps Protocol**: Narrow dependency interface (`LoopDeps`) for the main agent loop, enabling isolated testing via `DefaultLoopDeps`.
- **Immutable Config Snapshot**: `AttoConfig.freeze()` returns `FrozenAttoConfig` — prevents mid-turn config mutations.
- **Tool Concurrency Control**: `concurrent_safe` flag on `ToolSpec` partitions tools into parallel-safe (reads) and exclusive (bash, write, edit). Bash failures abort sibling exclusive tools.
- **Permission Mailbox**: Swarm workers can request permission for dangerous operations via `PermissionRequest`/`PermissionResponse` protocol. Coordinator auto-approves reads, auto-denies destructive ops, checks role capabilities.
- **Diminishing Returns Detection**: `DiminishingReturnsTracker` auto-fails swarm tasks producing <500 tokens/turn with zero tool calls for 3+ consecutive turns.
- **Exponential Backoff**: Task retries use exponential backoff with jitter (2^attempt seconds, capped at 60s).
- **Circuit Breaker**: `HealthMonitor.check_circuit_breaker()` prevents dispatch to models with 3+ failures in 60s window.
- **Backend/Executor Split**: `ProcessBackend` protocol separates low-level process management from agent lifecycle (`AgentExecutor`). New `get_executor()`/`get_backend()` in adapter registry.
- **Content Replacement State**: `ContentReplacementState` tracks evicted tool results for selective re-injection, prioritizing code-intel results.
- **Lazy Imports**: PEP 562 lazy loading in `code_intel/__init__.py` and `integrations/context/__init__.py` — tree-sitter and AST modules loaded on demand.
- **Side Query Enrichment**: `enrich_task_context_async()` fires parallel code-intel queries (impact, symbols, dependencies) concurrently with task dispatch. Non-blocking with configurable timeout.
- **Post-Compact PageRank Restoration**: `get_top_files_by_importance()` re-injects top-5 files by PageRank importance after context compaction.

- **MiniMax Provider**: Full OpenAI-compatible provider for MiniMax M2.7/M2.5/M2.1/M2 models. Includes think-tag stripping (streaming + non-streaming), temperature clamping (MiniMax rejects 0.0), image stripping, and `stream_options` removal.
- **Preseed Map Caching**: Repo map cached to `.attocode/cache/preseed_map.json` keyed by git HEAD + dirty file list. Cache hit ~10ms vs ~6s rebuild. Auto-invalidates on any file edit, not just commits.
- **Bootstrap Status Indicators**: TUI shows "Initializing features...", "Loading skills and tools...", "Indexing codebase..." during first-message startup.

### Changed
- Main agent loop now uses `execute_tool_calls_concurrent()` (concurrency-aware) instead of `execute_tool_calls()`.
- Compaction pipeline runs `microcompact()` every turn before threshold-based compaction check.
- **TUI no longer freezes on first message**: Feature initialization (8s) and preseed map building (6s) now run in thread pool via `asyncio.to_thread()`, keeping the Textual event loop responsive.
- **Feature init skipped on 2nd+ messages**: Feature initialization, skill loading, and tool registration only run on first message. Subsequent messages reuse cached managers — near-instant startup.
- **Preseed map uses user message**: Repo map injected as `<system-context>` user message instead of fake tool_call/tool_result pair. Fixes MiniMax 400 error ("tool call result does not follow tool call").

## [0.2.12] - 2026-03-31

### Added

#### Remote Code-Intel Parity and Transport Support
- Remote MCP mode now routes through a shared remote HTTP-backed service instead of leaking into local-only singleton paths
- Added missing text HTTP endpoints for code-intel parity, including dead code detection, distillation, readiness reporting, fast search, history analysis, LSP enrichment, and ADR management
- Added a live remote-MCP-to-ASGI integration test to verify that MCP calls proxy correctly through the HTTP app

#### Local-Only Code-Intel Setup and Verification
- Added `--local-only` support to code-intel server startup and Codex installer generation, preventing remote auto-load when users want a pure local setup
- Expanded `attocode code-intel verify` to validate the local DB-backed index layout, health snapshot, and hydration state, with local fallback when the service database is unavailable

#### Live Telemetry and Refresh Improvements
- Added `LiveMonitor` for lightweight live event persistence and state snapshots in attoswarm
- Added configurable TUI live refresh handling via `src/attocode/tui/live_refresh.py`
- Improved event parsing, event logging, and recent research event visibility across the TUI and swarm workflows

#### Evaluation Assets
- Added the published 20-repo benchmark catalog and generated chart set for code-intel evaluation reporting

### Changed
- Branch semantics in local code-intel HTTP routes are now explicit: non-empty `branch` values are rejected instead of being silently ignored on working-tree endpoints
- Semantic search and bootstrap now surface degradation details and backend errors more clearly instead of quietly returning partial or empty results
- Remote provider routes, tool wiring, and HTTP docs were updated to match the current code-intel API surface rather than stale endpoint names and tool counts
- TUI data retrieval now prioritizes live state and events when available, improving responsiveness during active runs

### Fixed
- Fixed remote-provider endpoint mismatches and completed transport coverage for newly added code-intel capabilities
- Fixed code-intel hardening gaps with direct endpoint tests, explicit branch rejection tests, and broader remote/provider coverage
- Fixed the branch-versioning test helper to model `AsyncSession.add()` correctly, removing the unawaited `AsyncMock` warning from the code-intel suite

## [0.2.11] - 2026-03-28

### Added

#### Progressive Hydration: Adaptive Indexing for Large Repos
- Tier-based initialization strategy (small/medium/large/huge) based on source file count — repos with >1K files get fast skeleton init instead of full sync parsing
- `initialize_skeleton()` in ASTService — parses only the top-N most important files (500/300/200 by tier), returns in <2s for any repo size
- Background hydration thread progressively parses remaining files after bootstrap returns
- On-demand gap filling: `ensure_file_parsed()` and `ensure_references_indexed()` parse individual files when tools request data not yet in the skeleton index
- `HydrationState` dataclass tracks parse coverage, reference coverage, and phase (skeleton → hydrating → ready)
- Dependency graph building skipped for repos with >5K source files during bootstrap (deferred to background hydration)
- Context manager sharing between ASTService and CodeIntelService eliminates duplicate file discovery

#### New MCP Tool: `hydration_status`
- Reports current tier, phase, parse coverage, reference coverage, embedding coverage, and elapsed time
- Lets agents decide whether to wait for full indexing or proceed with partial results

#### New MCP Tool Parameters
- `bootstrap(indexing_depth="auto"|"eager"|"lazy"|"minimal")` — override auto tier detection; "eager" forces full sync parse, "minimal" skips parsing entirely
- `semantic_search(mode="auto"|"keyword"|"vector")` — "keyword" forces fast BM25 search, "vector" blocks until embeddings ready

#### 3-Way Benchmark: 20 Repos (grep vs ast-grep vs code-intel)
- Benchmark report with per-repo PNG charts across 12 programming languages
- Results: code-intel 4.7/5 quality at 91ms-4s bootstrap (post-hydration), grep 4.0/5 at 91ms, ast-grep 2.8/5 at 538ms
- Chart generation script (`scripts/gen_3way_report.py`) producing 24 per-repo + 4 summary charts

### Changed
- `_get_ast_service()` now uses `initialize_skeleton()` instead of `initialize()` — background hydration starts automatically for non-small repos
- `_get_context_mgr()` reuses ASTService's context manager to avoid double file discovery
- `symbols()`, `cross_references()`, `dependencies()` now call `ensure_file_parsed()`/`ensure_references_indexed()` before querying the index
- `semantic_search()` auto-starts background embedding when parse coverage reaches 80%
- `discover_files()` skips `build_dependency_graph()` for repos with >5K source files — uses heuristic importance only
- GUIDELINES.md tool count updated from 27 to 28 tools

### Performance
- **cockroach** (50K files): bootstrap 24.5s → 1.2s (20x faster)
- **spark** (8K files): bootstrap 8.1s → 1.6s (5x faster)
- **spring-boot** (5K files): bootstrap 6.9s → 1.2s (6x faster)
- **deno** (5K files): bootstrap 7.8s → 3.1s (2.5x faster)
- Quality preserved: avg 4.6/5 → 4.7/5 (slight improvement due to importance-sorted skeleton)

## [0.2.10] - 2026-03-28

### Fixed
- **`repo_map_ranked` MCP tool crash**: Fixed `AttributeError: 'CodebaseContextManager' object has no attribute 'list_files'` — tool was calling non-existent methods. Now uses `_files` list and `DependencyGraph.get_imports()` with proper `None` guard

### Added
- **MCP tools audit test suite**: Comprehensive 51-test audit covering all 43 code-intel MCP tools across 6 categories (analysis, navigation, dead code, distill, history, ADR, learning, LSP, search, readiness, server). Tests import tool functions directly against mocked singletons to catch AttributeError/TypeError crashes early

### Changed
- Updated TUI snapshots for attoswarm app (tab data handling, agent grid, event timeline changes)

## [0.2.9] - 2026-03-27

### Added

#### Trigram Search: Selectivity Threshold & Explain Mode
- Configurable selectivity threshold (`selectivity_threshold`, default 10%) — skips the trigram index and falls back to full scan when the filter returns too many candidates, avoiding overhead on broad queries (inspired by [NGI](https://github.com/erogol/ngi))
- Explain mode (`explain=True`) on `fast_search` MCP tool — returns search diagnostics: extracted trigrams, per-trigram posting list sizes, selectivity ratio, threshold decision, and search mode
- `QueryResult` dataclass for structured explain output, exported from `attocode.integrations.context`
- `extract_required_trigrams()` gains `include_literals` param for returning human-readable trigram strings alongside CRC32 hashes
- `@overload` type signatures on `TrigramIndex.query()` and `_intersect_postings()` for proper type narrowing in callers
- Threshold only applies to codebases with ≥100 indexed files (small projects skip the check)

#### Code-Intel Architecture: Break Circular Import
- Extracted `mcp` instance + lazy singleton getters into `_shared.py` module, breaking the `server.py ↔ tool modules` circular import
- All 10 tool modules now import from `_shared` instead of `server`
- `fast_search` can now be imported and unit-tested directly
- Backward-compatible: `server.py` re-exports all symbols + `_check_server_override` proxy for tests that set singletons on `server`

#### Fast Search Documentation
- New user-facing guide at `docs/guides/fast-search.md` — covers trigram indexing, explain mode, selectivity threshold, index architecture, and comparison with semantic search

## [0.2.8] - 2026-03-26

### Added

#### Research Campaign Worktree Engine
- Isolated research experiments now run in dedicated git worktrees instead of mutating the main repository in place
- Research campaign persistence now stores experiment lineage, related experiment IDs, findings, steering notes, and checkpointed run state in SQLite
- New research strategies and operator flows for `ablate`, `compose`, `reproduce`, `hold`, `resume`, `kill`, and manual promotion
- Real patch-import and compose pre-application support through `WorktreeManager.apply_diff()`

#### Research CLI Surface
- `attoswarm research start` now supports parallel experiment batches, resume, promotion repeats, and worktree-backed execution
- Added `attoswarm research leaderboard`, `feed`, `monitor`, `compare`, `reproduce`, and `import-patch`
- Legacy `attoswarm research "<goal>" -e ...` invocation remains supported as a compatibility alias to `research start`

#### Research Testing & CI
- Hermetic research integration harness using real subprocess CLI execution, real git repos, real worktrees, and fake local workers
- Real CLI coverage for research start, resume, compare, reproduce, import-patch, feed, monitor, and operator controls
- Added focused research unit coverage for accept policies, evaluators, hypothesis generation, worktree management, and orchestrator failure paths
- Dedicated GitHub Actions job for research integration tests, with slow/local scenarios excluded from default CI

### Changed

#### Evaluator & Promotion Semantics
- Command evaluator accepts structured JSON metric output with secondary metrics, constraint checks, artifacts, and seed metadata
- Candidate promotion now supports validation-gated acceptance instead of immediate promotion-only workflows
- Findings generation now distinguishes accepted wins from invalid/error results for better campaign memory

#### Worker Launching
- Research subprocess workers now honor `role.command` overrides consistently, including fallback role selection

### Fixed

#### Patch Import Reliability
- Patch application now strips non-patch preambles and normalizes trailing newlines before `git apply --3way`
- Failed patch imports reset the worktree back to `HEAD` cleanly instead of leaving partial state behind

## [0.2.7] - 2026-03-25

### Added

#### Metal Shading Language Support
- `.metal` file extension mapped to C++ parser across all code-intel layers (`LANG_EXTENSIONS`, `_EXT_TO_LANG`, `LANG_MAP`, `LANGUAGE_CONFIGS`)
- `LANGUAGE_CONFIGS["metal"]` alias for C++ tree-sitter config
- VS Code/Cursor extension (`extensions/vscode-metal/`) with TextMate grammar for Metal-specific syntax highlighting
  - Function qualifiers: `kernel`, `vertex`, `fragment`, `compute`, `mesh`, `object`
  - Address space qualifiers: `device`, `constant`, `threadgroup`, `thread`
  - Vector/matrix/texture types, SIMD group operations, atomic operations
  - Metal attribute syntax: `[[buffer(N)]]`, `[[thread_position_in_grid]]`, etc.
  - Packaged as `.vsix` for easy installation

#### Readiness Report Engine
- 8-phase codebase audit: Baseline, API & Business Logic, Frontend Flows, Data Layer, Test Coverage, Security Surface, Observability, Deployability
- Tracer bullet end-to-end verification tracing entry points through dependency chains
- Weighted scoring with letter grades (A-F) per phase and overall
- MCP tool `readiness_report` via `readiness_tools.py` for agent-accessible audits
- `ReadinessEngine.run()` with configurable phase selection and scope filtering
- `ReadinessEngine.format_report()` for human-readable output
- Implementation: `src/attocode/code_intel/readiness.py` (972 lines)

#### Trigram Index & Fast Search
- Memory-mapped trigram inverted index for fast regex candidate pre-filtering
- Two-file mmap storage: lookup table (binary search) + postings (file-ID lists)
- File-ID mapping persisted in SQLite for cross-session reuse
- `extract_required_trigrams()` regex analysis for optimal candidate filtering
- Integrated into `fast_search` MCP tool and `grep_search` code path
- Skips binary files, dotfiles, `node_modules`, `.venv`, and other non-source directories
- Implementation: `trigram_index.py` (648 lines) + `trigram_regex.py` (160 lines)

#### OpenShell Sandbox Integration
- NVIDIA OpenShell sandbox for policy-governed agent isolation
- `OpenShellSandboxSession` for persistent sessions with exec, credential injection, and network policy hot-reload
- `OpenShellSandbox` with declarative YAML policy enforcement (Landlock LSM, network proxy, seccomp)
- Two-phase spawner: network ON during setup (install deps), restricted during agent work
- Policy cascade: task > worker > swarm config with `network_policies` concatenation
- All subprocess calls use `asyncio.create_subprocess_exec` (no shell injection)
- Implementation: `openshell.py` (542 lines) + `openshell_spawner.py` (315 lines)

### Planned (v0.2.9)
- Embedding-based semantic search (NDCG target: 0.40+)
- Ground truth YAML for 20+ benchmark repos
- Persistent index cache across CodeIntelService instances
- Go-specific search ranking improvements

## [0.2.6] - 2026-03-24

### Added

#### Phase 3 Language Support (11 new languages)
- Added tree-sitter configs for Erlang, Clojure, Perl, Crystal, Dart, OCaml, F#, Julia, Nim, R, and Objective-C
- `tree-sitter-language-pack` fallback when individual grammar packages are not installed (10/11 languages available)
- Clojure macro-call handler (`_process_clojure_call`) for `defn`, `defn-`, `defmacro`, `defmulti`, `defmethod`, `defprotocol`, `defrecord`, `deftype`, `ns`
- R assignment-based function extraction (`_process_r_assignment`) for `f <- function() {}` patterns
- Language aliases: `objective-c` → `objc`, `f#` → `fsharp`
- Import extraction for all 11 new languages in `_extract_import_module`
- Visibility and base class extraction for Dart, Crystal, Objective-C, Nim

#### Architecture Analysis Fallback
- Directory-based module analysis when Louvain community detection returns trivial results (single community or modularity < 0.05)
- `_directory_based_module_analysis()` groups files by top-level directory with symbol counts and hub file detection
- Fallback propagated to `LocalGraphProvider`, `DbGraphProvider`, `graph_viz`, and MCP `community_detection` tool
- 22 repos improved from 2/5 to 4/5 on architecture task

#### 3-Way Benchmark Expansion
- Extended `benchmark_3way.py` from 19 to 49 repos across 30+ languages
- Added repo configs for cockroach, express, prisma, rails, requests, cosmopolitan, ripgrep, starship, spring-boot, spark, vapor, WordPress, protobuf, crystal, dart-sdk, elixir, emqx, fsharp, ggplot2, iTerm2, julia, kemal, metabase, mojo, nickel, Nim, ocaml, otp, perl5, ring
- Added ast-grep patterns for Java; updated `_AST_GREP_UNSUPPORTED` with 12 unsupported languages

#### Churn Analysis & Code Evolution
- `churn_hotspots` and `change_coupling` data methods in `CodeIntelService`
- `TemporalCouplingAnalyzer` integration for file churn scoring
- Churn scores integrated into `_compute_file_metrics` composite metrics

#### OpenCode Backend Integration
- OpenCode spawner and command handling in swarm module
- Adapter registry support for dynamic backend selection
- `HybridCoordinator` OpenCode command management

#### SWE-Atlas QnA Evaluation Framework
- `repo_manager.py` for repository cloning and caching
- `runner.py` for task execution with CodeIntelService + LLM answer generation
- `scorer.py` for rubric-based scoring with LLM judges
- CLI commands for running evaluations and reporting results

### Changed

#### Search Quality Improvements
- Lazy embedding provider initialization — model loads on first `semantic_search()` call, not on construction (bootstrap latency: 20s → 0.8s for non-search tasks)
- Graduated symbol name boosting in BM25: exact match 3.0x, substring 2.0x, tokenized 1.5x (was flat 1.5x)
- Multi-term coverage bonus: 80%+ term coverage gets 1.4x, 50%+ gets 1.15x
- Source directory path boost: files in `src/`, `lib/`, `pkg/`, `core/` get 1.2x
- Non-code file penalty: `.md`, `.txt`, `.yml`, `.json` etc. get 0.3x
- Definition-type boost: class 1.3x, function 1.15x, method 1.1x
- Search quality metrics: MRR@10 0.367→0.453 (+23%), NDCG@10 0.213→0.248 (+16%), Recall@20 0.200→0.256 (+28%)

#### Persistent Index Store
- SQLite-backed `IndexStore` for symbols, references, and dependencies
- Incremental indexing: only re-parses files with changed mtime
- Cross-reference index supports LSP-sourced results

### Fixed
- Foreign key constraint failure in `ast_service.py` — files must be saved before symbols/refs (reordered `save_files_batch` before `persist_file`)
- Multi-strategy symbol search with scoring in `ASTService`
- Version bump: `__init__.py` synced to 0.2.6

### Metrics (49-repo benchmark)
- **Code-intel avg quality**: 4.2/5 → 4.4/5
- **Failure rate**: 19% → ~12% (below 5/5)
- **Bootstrap latency** (non-search): 20s → 0.8s (warm cache)
- **MRR@10**: 0.367 → 0.453
- **Languages supported**: 25 → 36 (tree-sitter configs)

## [0.2.5] - 2026-03-22

### Added

#### Fresh Context Protocol (F1)
- Dumb zone detection at 40-60% context fill with quality degradation warnings
- `handle_fresh_context_refresh()` in execution loop — spawns fresh context with structured handoff
- Thread fork preservation of old conversation before refresh
- `CONTEXT_FRESH_REFRESH` event type for observability

#### Dynamic Tool Creation (F2)
- `DynamicToolRegistry` for runtime tool definition with sandboxed execution
- JSON Schema parameter validation and blocked builtin protection
- Persistence to `.attocode/tools/` with auto-load on session start
- `/define-tool` command for listing and creating dynamic tools

#### MCP Server Scaffolding (F3)
- `MCPScaffolder` generates Python MCP servers from specifications
- Template-based code generation using FastMCP pattern
- Persistence to `.attocode/mcp-servers/` with spec.json for reload
- `/scaffold-mcp` command for creating local MCP servers

#### Autonomous Pipeline (F4)
- `AutonomousPipeline` with 5 phases: Research → Plan → Implement → Verify → Commit
- Phase-level result tracking with duration and artifact collection
- Fresh context per phase option for peak quality
- Enhanced `/auto` command integration

#### Graph-Ranked Repo Map (F6)
- PageRank algorithm on import/dependency graphs
- Task-relevance scoring combined with connectivity importance
- Token-budgeted output with configurable limits (default 1024 tokens)
- File categorization (core, util, test, api, config)

#### Architect/Editor Model Split (F7)
- `DualModelWorkflow` separating reasoning (architect) from editing (editor)
- Architect prompt generation for analysis-only passes
- Editor prompt generation with file contents injection
- Response parsing with confidence extraction and change detection
- Config fields: `architect_model`, `editor_model` in AttoConfig

#### Boomerang Orchestrator Mode (F8)
- `Orchestrator` decomposes complex tasks into mode-specific subtasks
- Dependency-aware scheduling with `get_ready_subtasks()`
- Context summaries passed between subtasks to prevent explosion
- Synthesis prompt generation for final result aggregation
- `/orchestrate` command

#### File-Driven Project State (F9)
- `ProjectStateManager` persists state in `.attocode/project/` directory
- `STATE.md` for cross-session decisions (append-only with timestamps)
- `PLAN.md` for current task plan (overwrite semantics)
- `CONVENTIONS.md` for code conventions
- Auto-loaded on session start, injected into system prompt
- `/project-state` command for viewing and adding entries

#### Parallel Background Agents (F10)
- `ParallelAgentManager` with pipe-separated task parsing
- Git worktree isolation per agent (configurable max agents)
- Merge conflict detection for overlapping file modifications
- Status tracking and result aggregation
- `/parallel` command

#### Watch Mode (F11)
- `FileWatcher` scans for `# AI:`, `// AI:`, `/* AI: */` trigger comments
- Directory tree scanning with configurable extensions and ignore patterns
- Trigger removal after processing
- File modification detection via mtime polling
- `/watch` command for scanning triggers

#### Bug Finder (F12)
- Pattern-based static analysis for common bug patterns
- Detects: bare excepts, eval/exec, shell injection, swallowed exceptions, TODOs
- Unified diff parsing for branch comparison
- Confidence-rated findings with severity levels (critical/high/medium/low)
- `/bugfind [branch]` command with structured report output

#### Progressive Disclosure Skills (F13)
- 3-tier loading: L1 (name+desc, ~100 tokens), L2 (instructions, <5K), L3 (resources)
- Trigger-based skill matching with confidence scoring
- Zero-token overhead for unused skills
- Context token estimation and skill unloading

#### Trajectory Analysis (F14)
- `TrajectoryTracker` records (reasoning, tool_call, result) triples
- Pattern detection: repetitive loops, spinning, regression, productive exploration
- `detect_spinning()` complements existing loop detector
- Summary generation for `/trace` command integration
- Exported from `integrations/quality/__init__.py`

#### Code Intelligence Improvements
- Added `repo_map_ranked` MCP tool — PageRank-based file ranking with task-relevance weighting
- Added `bug_scan` MCP tool — diff scanning for bug patterns with confidence rating
- MCP server now exposes **40 tools** (up from 38)
- Fixed language support for **7 languages**: Scala, Elixir, Zig, Haskell, HCL, Bash, Lua
- Added `.scala`, `.ex/.exs`, `.zig`, `.hs`, `.tf/.tfvars`, `.hcl` to file discovery
- Fixed `shell` → `bash` language normalization in AST service
- Raised file indexing cap: 2,000 → 5,000 (configurable via `ATTOCODE_FILE_CAP`)
- Raised dynamic cap tiers: 5K/10K → 10K/20K for large repos
- Increased symbol slicing limits across repo map, search index, and context selection
- Extended tree depth from 4 → 6, reference display from 50 → 100, entry points from 10 → 20
- Extended file watcher to cover all 25+ supported languages

#### 3-Way Benchmark Framework
- New `scripts/benchmark_3way.py` — compares grep vs ast-grep vs code-intel across 19 repos
- New `scripts/.internal/gen_3way_chart.py` — generates 4-panel comparison PNG chart
- Quality-based scoring (rewards signal density over output volume)
- Results: code-intel 4.4/5, grep 3.8/5, ast-grep 2.4/5 across 19 repos and 15+ languages

### Fixed
- TUI snapshot tests regenerated after widget/theme changes
- `cleanup_worktrees()` now skips non-git directories (prevents spurious warnings)
- Code-intel symbol extraction for Scala, Elixir, Zig, Bash, Lua, HCL repos (was returning empty)
- `EXTENSION_LANGUAGES` missing 5 file extensions causing 0 symbols indexed for those languages
- Benchmark scoring bias rewarding output volume over structured quality

### Changed
- `__init__.py` barrel exports updated across 6 packages (core, tools, code_intel, persistence, skills, mcp)
- Feature initializer extended with project_state, dynamic_tools, and trajectory features
- Command palette updated with 7 new commands
- Version bumped to 0.2.5

## [0.2.4] - 2026-03-22

### Added

#### Swarm Test Task Quality Enforcement

- **Test-specific quality gate** — test tasks require score 4/5 (vs 3/5 for others), configurable via `test_quality_threshold`
- **V11 pre-flight check** — test tasks auto-rejected (score 1) if output contains no test execution evidence; controlled by `test_require_execution_evidence`
- **Test-specific judge rubric** — LLM judge uses stricter 1-5 scale for test tasks; no test output = score 1-2 regardless of narrative
- **Verification-before-judge reorder** — for test tasks, verification gate runs before the judge so it sees actual test pass/fail data
- **Fail-safe score=2 for test tasks** — on LLM judge error, test tasks default to reject instead of pass
- **ToolAction transparency** — each subagent tool call captured (tool name, arguments, output, exit code, test flag); surfaced in judge prompt, events, and state.json
- **Worker package installation** — test task prompts explicitly allow `pip install`, `npm install`, `go mod tidy`, `cargo build`
- **Go and Cargo test runner support** — verification gate detects `go.mod`/`Cargo.toml` and runs `go test ./...` / `cargo test`
- **Test task timeout increase** — 360s (was 240s)
- **Test evidence in checkpoint restoration** — `test_output` and `tool_actions_summary` persisted across resume

#### Swarm Event Bridge & TUI Transparency

- **10 new event handlers** — circuit breaker open/closed, pause/resume, wave start/complete, verification failures, file conflicts now tracked in state.json instead of silently dropped
- **Circuit breaker visibility** — rate limit backoff state (open/closed, pause_until, rate_limit_count) exposed in state.json
- **Pause/resume tracking** — swarm pause state and reason visible to TUI
- **Wave lifecycle tracking** — per-wave start/complete times, task counts, pass/fail stats
- **Verification results tracking** — per-task verification pass/fail with check details
- **File conflict tracking** — worker file collision details surfaced
- **Expanded timeline fields** — 11 new data fields extracted from events (pause_ms, checks, assessment, strategy, etc.)

#### Swarm Event Bridge Performance

- **Batched event file flushes** — `.flush()` every 20 events or 0.5s instead of every event
- **Batched task detail writes** — dirty-set debouncing (0.3s) instead of immediate per-event file writes
- **Compact task detail JSON** — `indent=None` instead of `indent=2`
- **Quality results eviction** — capped at 100 entries with oldest-first eviction

#### Bug Fixes

- **Go import parser** — fixed tree-sitter node traversal for `import_declaration` → `import_spec` → `path` field
- **YAML parser** — recursive traversal for `document → block_node → block_mapping → block_mapping_pair`
- **Semantic search config penalty** — strengthened from 0.3 to 0.15 to properly deprioritize config files
- **CLI remote tests** — added httpx.get mock to prevent real HTTP calls
- **Economics unlimited budget test** — fixed assertion for clamped max_tokens
- **Archive test** — assertion accepts clean-slate info event after archive
- **Hollow termination default** — test aligned with code default (`True`)
- **Stale dispatch recovery** — test handles `list[tuple]` return type correctly
- **Artifact-aware skip** — test avoids single-dep rescue heuristic
- **Verification gate** — test updated for new `is_test_task` parameter

#### New Tests

- **66 cc_spawner tests** — 24 new tests for `_extract_tool_actions()`, `_is_test_command()`, `_extract_test_output()`, `_parse_cc_output()` with tool actions
- **80 verification gate tests** — 4 new tests for `is_test_task`, Go runner, Cargo runner
- **19 quality gate tests** — new `test_quality_gate.py` covering V11 pre-flight, test rubric, threshold=4, fail-safe=2, verification evidence

#### Evaluation Framework

- **12-repo benchmark suite** — expanded from 3 to 12 repos across 10 languages (Python, Go, C, C++, Kotlin, Swift, Elixir, Ruby, Zig, PHP) with 10 tasks per repo (6 original + dead_code, distill, graph_dsl, code_evolution)
- **Ground-truth search quality evaluation** (`eval/search_quality.py`) — 30 queries across 5 repos with verified relevant file lists; computes MRR@10, NDCG@10, Precision@10, Recall@20
- **Needle-in-the-haystack tasks** (`eval/needle_tasks/`) — 15 deep code understanding tasks across 5 types: call chain tracing, dead code detection, impact assessment, architecture quiz, cross-file symbol resolution
- **Competitive comparison** (`eval/competitive/`) — latency and quality benchmarking against published baselines from Sourcegraph, GitHub Code Search, CodeSearchNet, Greptile
- **Code-intel vs grep ablation** — `--mode both` flag on benchmark_ci.py, search_quality, and needle_tasks to run side-by-side comparison; grep baseline uses ripgrep for equivalent tasks
- **LLM-as-judge scorer** (`eval/llm_judge.py`) — async Claude-powered evaluation on 5 rubric dimensions (completeness, accuracy, depth, actionability, signal-to-noise) with pairwise comparison support
- **SWE-Atlas QnA adapter** (`eval/sweatlas/`) — loader for Scale Labs' 124-task deep codebase understanding benchmark
- **PyCG call graph adapter** (`eval/pycg/`) — precision/recall evaluation against verified Python call graph ground truth
- **OSS demo automated runner** — `cmd_run` in eval/oss_demo for executing evaluation tasks via CodeIntelService directly
- **4 new quality scorers** — `score_dead_code`, `score_distill`, `score_graph_dsl`, `score_code_evolution` in eval/quality_scorers.py

#### Configuration

- **Configurable file indexing cap** — `ATTOCODE_FILE_CAP` environment variable (default 2000) replaces hardcoded limit in service.py and navigation_tools.py; higher values improve coverage on large repos at the cost of bootstrap time

#### Documentation

- **Evaluation & Benchmarks guide** (`docs/guides/evaluation-and-benchmarks.md`) — covers benchmark suite, search quality metrics, needle tasks, competitive comparison, online benchmarks, and ground-truth format
- **Updated MCP tool count** — corrected 36 → 38 tools in docs/code-intel-http-api.md

### Fixed

- **dead_code MCP tool startup crash** — `explore_codebase` was referenced from `_analysis_tools` but is defined in `_navigation_tools`; fixed module reference in server.py
- **dead_code circular import** — `dead_code_tools.py` top-level import of `server.py` caused circular import when `CodeIntelService.dead_code_data()` was called directly; added try/except guard with stub MCP for deferred loading

## [0.2.3] - 2026-03-21

### Added

#### Phase 1 — CLI & Maintenance Commands

- **8 new CLI commands** — `query`, `symbols`, `impact`, `hotspots`, `deps`, `gc`, `verify`, `reindex` under `attocode code-intel`, providing direct terminal access to code intelligence without needing a running server
- **`gc` garbage collection** — clears orphaned embeddings and unreferenced content in local, remote, and service modes; clears AST cache in pure local mode
- **`verify` integrity checks** — validates branch files, embeddings, parent branch refs, and symbols against the database; in local mode checks for cache and index file presence
- **`reindex` full rebuild** — clears cache and stale index, re-runs embedding indexing from scratch; triggers `index_repository` job in remote mode

#### Phase 2 — Advanced Analysis Tools

- **`dead_code` MCP tool** — detects unreferenced symbols, files, and modules at three analysis levels using the cross-reference index; entry-point heuristics auto-exclude tests, CLI mains, and framework routes; confidence scoring ranks results by removal safety
- **`distill` MCP tool** — compresses codebase information at three fidelity levels: `full` (repo map), `signatures` (~70% compression, public API surface with type hints and first-line docstrings), `structure` (~90%+ compression, file tree + import adjacency list); supports dependency-graph expansion from seed files
- **`graph_dsl` MCP tool** — Cypher-inspired query language for dependency graph traversal with depth ranges, WHERE filters (language, line_count, importance, fan_in, fan_out, is_test, is_config), LIKE operator, multi-hop chains, COUNT aggregation, and glob patterns; backed by `GraphQueryParser` + `GraphQueryExecutor`

#### Phase 3 — History & ADR Tools

- **`code_evolution` MCP tool** — traces commit history for a file or symbol with line-level change stats, author tracking, date filtering, and rename-following via `git log --follow --numstat`
- **`recent_changes` MCP tool** — aggregates recent git activity, ranks files by commit frequency and churn, shows contributor breakdown; useful for identifying active development areas and merge conflict hotspots
- **`record_adr` MCP tool** — records architecture decision records with context, decision, consequences, related files, and tags; persisted in `.attocode/adrs.db` (SQLite, WAL mode)
- **`list_adrs` MCP tool** — lists ADRs with filtering by status, tag, or free-text search
- **`get_adr` MCP tool** — retrieves full ADR details in Markdown format
- **`update_adr_status` MCP tool** — updates ADR status with lifecycle transition validation (proposed -> accepted -> deprecated -> superseded); enforces `superseded_by` requirement

#### Phase 4 — HTTP API & Observability

- **`POST /api/v2/orgs/{org_id}/search`** — cross-repository semantic search across all repos in an org; single pgvector query with per-repo manifest scoping; supports `repo_ids` filter and `file_filter` glob
- **`GET /api/v2/projects/{id}/evolution`** — structured JSON endpoint for code evolution (commit history with per-file stats)
- **`GET /api/v2/projects/{id}/recent-changes`** — structured JSON endpoint for recent file changes with aggregation
- **`GET /api/v2/projects/{id}/graph-viz`** — D3 force-directed compatible graph data with nodes, links, and community detection; supports BFS from root file or top-N by importance
- **`GET /api/v1/metrics`** — aggregated query metrics in JSON and Prometheus text exposition format; tracks request latency by category (p50/p95/p99), search cache hit rates, and per-tool call success/failure; in-memory ring buffer with 10K cap; unauthenticated for monitoring infrastructure
- **`MetricsCollector`** — thread-safe module-level singleton with ring-buffered recording of request, search, and tool call metrics; Prometheus formatter with HELP/TYPE annotations

#### Swarm Quality Improvements

- **Mandatory compilation checks** — per-language syntax/compilation checks (Python `compile()`, `tsc --noEmit`, `node --check`, `json.loads`) run on modified files before the LLM quality gate, catching broken code early and saving quality gate costs; structured `file:line` errors are attached to `RetryContext` for precise worker feedback
- **Task enrichment pipeline** — post-decomposition enrichment adds acceptance criteria, code context snippets, technical constraints, and modification instructions to thin subtask descriptions; rule-based criteria generated per task type (implement, test, refactor, document, deploy); LLM enrichment for tasks still below `enrichment_min_description_chars` threshold; requests re-decomposition if >50% of tasks remain thin
- **Verification gate decoupling** — `enable_verification` now operates independently of the `quality_gates` flag; runs pytest, mypy/tsc, and ruff/eslint on worker outputs with structured test failure and fix suggestion feedback in retry context
- **User intervention hook** — opt-in feature (`enable_user_intervention: false` by default) that pauses tasks for human review after N failed attempts (`user_intervention_threshold: 3`); emits `swarm.task.intervention_needed` event with error details; defers cascade-skip to allow user action
- **Structured retry context** — `RetryContext` now carries `compilation_errors`, `test_failures`, and `verification_suggestions` fields so retried workers see exact error locations and actionable fix suggestions instead of raw error text

### Documentation

- **`docs/guides/cli-commands.md`** — comprehensive reference for all 8 new CLI commands with flags, usage examples, and sample output
- **`docs/guides/advanced-analysis.md`** — guide covering dead code detection (3 levels, entry-point heuristics, confidence scoring), code distillation (3 levels with compression examples), and graph DSL (full syntax reference with 10 example queries)
- **`docs/guides/code-history.md`** — guide for `code_evolution` and `recent_changes` tools with use cases and HTTP API examples
- **`docs/guides/observability.md`** — metrics endpoint documentation with JSON/Prometheus format examples, category reference, and Prometheus/Grafana setup instructions
- **`docs/guides/architecture-decisions.md`** — ADR workflow guide with lifecycle diagram, transition rules, and end-to-end workflow example
- **`docs/code-intel-http-api.md`** — updated with all new endpoints and expanded MCP tools list (27 -> 36 tools)
- **`docs/guides/swarm-quality.md`** — guide covering mandatory compilation checks, task enrichment pipeline, verification gate, user intervention hook, structured retry context, and full SwarmConfig quality fields reference

## [0.2.2] - 2026-03-19

### Added

- **Swarm run summaries** — `run_summary.py` now derives modified-file counts from change manifests, task metadata, or git worktree state while filtering out runtime bookkeeping
- **Attoswarm release-state coverage** — new tests for exact child lineage anchoring, safe finalization, planning-failure handling, and current snapshot fixtures/baselines
- **Child swarm lineage** — `continue` now persists explicit lineage metadata including parent run, base ref, base commit, and result commit for follow-up swarms
- **Codex MCP adapter path** — `codex-mcp` backend support, stream parsing, and adapter tests were added for multi-turn Codex worker flows
- **Swarm-side test verification** — `test_verifier.py` adds explicit verification plumbing for post-task validation in hybrid swarm runs
- **TUI stop confirmation** — explicit stop confirmation screen separates dashboard detach from coordinator shutdown

### Changed

- **Hybrid swarm lifecycle** — `continue` now anchors child runs to the exact saved parent commit, `resume` restores persisted shared-workspace manifests without replaying stale control messages, and the dashboard's normal quit path detaches instead of stopping the coordinator
- **Swarm terminal states** — shared planning failures now stop explicitly as `planning_failed` instead of degrading into a fake single repo-wide task, and CLI/TUI summaries distinguish stopped, planning-failed, and completed runs
- **Git finalization** — TUI and CLI finalization both route through the git safety net and exclude `.agent` runtime artifacts from branch finalization and changed-file summaries
- **Attocode TUI responsiveness** — high-frequency stream/tool updates are coalesced, repeated successful tool starts are removed from the main log, and concurrent same-name tool calls keep separate rows
- **Approval and swarm bridges** — TUI event handling was simplified around the approval bridge and swarm bridge so dashboard state updates are less fragmented
- **Model registry and Codex defaults** — built-in model metadata, OpenAI capability flags, Codex backend integration, and benchmark baselines were updated together for the new swarm backend surface
- **Swarm docs** — start vs continue vs resume, detach/reattach behavior, troubleshooting guidance, and the default hybrid example config have been aligned with the current CLI behavior

### Fixed

- **`continue --monitor` run identity** — the monitor now follows the same child `run_dir` as the coordinator instead of opening an empty sibling run
- **Swarm stop semantics** — leaving the dashboard no longer shuts the run down unless the explicit stop flow is used
- **Attoswarm snapshot suite drift** — snapshot fixtures and stable-app layout were refreshed to match the current dashboard structure and state schema
- **Default hybrid example preflight** — `.attocode/swarm.hybrid.yaml.example` now passes `attoswarm doctor` on a default install without requiring `aider`
- **Shared-workspace resume control replay** — stale control messages no longer immediately re-trigger old shutdown behavior on resume
- **Swarm merge safety** — branch finalization and changed-file summaries no longer treat `.agent` runtime files as product changes

### Tests

- **Hybrid swarm coverage expanded** — added or extended tests for child swarms, worktree anchoring, Codex parsing, Codex MCP integration, control-message resume behavior, run summaries, and attoswarm TUI snapshots
- **TUI regression coverage expanded** — added coverage for buffered tool/stream rendering, distinct concurrent tool rows, attoswarm fixture contracts, and current dashboard snapshots

## [0.2.1] - 2026-03-17

### Added

- **Research framework** (`src/attoswarm/research/`) — hypothesis-driven experiment orchestrator with evaluator, accept policy, experiment DB, scoreboard, and config; 8 new modules
- **EvalHarness + SwarmTraceBridge** — `eval/research_adapter.py` for benchmark integration; `src/attocode/integrations/swarm/trace_bridge.py` for swarm-to-tracing bridge
- **TUI task management screens** — `AddTaskScreen`, `EditTaskScreen`, `CompletionScreen` for inline task CRUD and swarm completion review
- **TUI widgets** — `AgentTraceStream` (live agent trace), `BudgetProjectionWidget` (budget forecast), `ConflictPanel` (file conflict display), `FailureChainWidget` (failure chain viz)
- **Orchestrator enhancements** — approval workflow, learning bridge, failure analyzer, subagent manager, archive module; ~843 lines of new orchestrator logic
- **Workspace safety** — `git_safety.py` (branch protection, dirty-state checks), `change_manifest.py` (change tracking), `conflict_advisor.py` (conflict resolution hints)
- **CLI expansion** — 557+ lines of new CLI commands in `attoswarm/cli.py`
- **Swarm config schema** — new fields in `config/schema.py` and `config/loader.py`

### Improved

- **TUI performance** — `build_task_list()` O(N×M) `is_foundation` edge scan replaced with O(1) forward-map lookup (`stores.py`)
- **Graph screen** — `action_show_graph()` now passes `working_dir` from state/cwd so hotspots, deps, and impact data load correctly (`app.py`)
- **TUI widgets** — enhanced `AgentGrid`, `DAGView`, `DecisionsPane`, `DetailInspector`, `EventTimeline`, `MessagesLog`, `OverviewPane`, `TaskBoard` with richer data display
- **Tracing** — inefficiency detector expanded; collector and types extended for swarm trace events

### Tests

- **New test files** — `test_cli.py`, `test_control_messages.py` (697 lines), `test_git_safety.py` (236 lines)

## [0.2.0] - 2026-03-15

### Added

- **Service-mode backend** — Multi-user FastAPI application with JWT, OAuth (GitHub, Google), API keys, and password auth; PostgreSQL + pgvector for embeddings; Redis for pub/sub and cache; dual-mode architecture (local SQLite vs remote HTTP)
- **24 API route modules** — Auth, orgs, projects, repos, branches, files, files_v2, git_v2, search, graph, embeddings, learning, activity, webhooks, websocket, notify, jobs, preferences, presence, api_keys, health, lsp
- **Provider abstraction** — `DbProvider` (Postgres-backed), `LocalProvider` (SQLite + filesystem), `RemoteProvider` (HTTP bridge to service mode)
- **Background workers** — ARQ worker with indexing pipeline, debouncer for git events, incremental AST + embedding indexer
- **Git integration** — Git manager, credentials handling, storage layer; branch overlay, diff engine, blame hunks
- **Frontend SPA** — React 19 + TypeScript + Vite dashboard with Shadcn UI; login, register, OAuth callback
- **Frontend pages** — Dashboard, Activity, Analysis (conventions, hotspots, symbols), Embeddings, File Browser, Graph (dependency visualization), Learnings, Search, Security, Settings, Branch Compare, Commit History/Detail, Repo Detail
- **Frontend components** — Activity feed, analysis panels, auth guards, file tree/viewer, embedding search/status, git commit list/diff viewer, dependency graph with controls
- **Webhook secret encryption** — `crypto.py` for encrypted webhook secrets at rest; migration 009
- **Database migrations** — 010 (commits table), 011 (commit changed files), 012 (branch merged_at), 013 (revoked tokens), 014 (blame hunks)
- **Security scanner DB** — `security_scanner_db.py` for storing scan results
- **Documentation** — `docs/architecture-v2.md`, `docs/roadmap.md`, guides for local development, repos-and-branches, semantic-search
- **Docker** — `docker-compose.dev.yml`, `docker-compose.service.yml` for local and service-mode deployment
- **CLI remote mode** — `--remote` / `ATTocode_REMOTE_URL` for connecting to service-mode backend

### Changed

- **`pyproject.toml`** — version bump to 0.2.0; dependency updates
- **Code-intel API** — refactored for provider abstraction; routes use `DbProvider` in service mode
- **Frontend API client** — generated schema, React Query hooks for all endpoints

### Tests

- **New unit tests** — `test_advisory_lock`, `test_branch_versioning`, `test_cli_remote`, `test_config_remote`, `test_db_security_scan`, `test_diff_engine`, `test_notify_enhanced`, `test_org_isolation`, `test_pubsub_streams`, `test_remote_provider`, `test_webhook_encryption`; expanded `test_service_mode`, `test_api`

### Fixed

- **Security scan "Branch 'main' not found"** — removed hardcoded `branch or "main"` fallback in `db_provider.py` (5 call sites) and `notify.py` (1 call site); `get_branch_context()` now properly looks up the repository's default branch from the DB when branch is empty
- **Force graph glitching on community toggle** — `communityColorMap` was called inline in `GraphPage.tsx` creating a new object every render, triggering full SVG teardown; now memoized with `useMemo`
- **Graph node animation stall** — fade-in animation used `r=0` with uncapped stagger delay (346 nodes × 15ms = 5s); replaced with opacity fade, delay capped to 800ms total
- **Graph 0 edges** — `Dependency` table empty when indexer dependency pass hasn't run; added `_compute_import_edges()` fallback in `DbGraphProvider` that extracts import edges on-the-fly from stored `FileContent`
- **Search page blank on error** — added `isError` state rendering with message and link to Embeddings page for indexing; added "Semantic search powered by embeddings" hint to `SearchBar`

### Improved

- **Impact analysis UX** — added explanatory text ("Direct = files that import changed files"), mini flow diagram (`Changed → Direct → 2nd Order`), taller stacked bar (`h-8`) with inline file-count labels, clearer layer names ("Directly imports changed files" instead of "Direct (depth 1)")
- **Embeddings search results** — merged `EmbeddingSearchPreview` and "Find Similar" button list into unified display; `SimilarFilesPanel` now appears above results; `onFindSimilar` prop added to `EmbeddingSearchPreview`
- **Sidebar navigation** — split flat repo nav into "Code" (Files, Commits, Search) and "Insights" (Analysis, Graph, Security, Embeddings, Knowledge Base, Compare) sub-groups with `SectionDivider` labels
- **Graph aesthetics** — curved bezier edges (quadratic `<path>` replacing `<line>`), softer glow filter (`opacity 0.2`, `stdDeviation 4`), brighter label text (`#e4e4e7`, `11px`), refined community color palette for dark backgrounds
- **Graph controls** — "Select File or Directory" button (was plain "Browse"), wider dropdown (`w-96`) with search filter input, auto-triggers graph generation on file selection
- **Graph-to-files** — new "View Side-by-Side" panel (`GraphFilePanel`, 450px) alongside graph; "Open in Files" renamed to "Open in Full Page"; `NodeInfoCard` updated with `Columns2` icon
- **Graph simulation stability** — position cache across re-renders (`positionCacheRef`), tuned `velocityDecay(0.4)`, `alphaDecay(0.028)`, `alphaMin(0.001)`, warm restart with `alpha(0.3)` when restoring cached positions, stale cache cleanup
- **CSS refinements** — deeper card hover shadows, primary glow ring, `focus-visible` outline glow, 150ms transitions on interactive elements

## [0.1.19] - 2026-03-09

### Added

- **Tree-sitter multi-language parsing** — `LANGUAGE_CONFIGS` for 25 languages (Python, JS/TS, Go, Rust, Java, Ruby, C, C++, C#, PHP, Swift, Kotlin, Scala, Lua, Elixir, Haskell, Bash, HCL, Zig, YAML, TOML, JSON, HTML, CSS) with per-language node-type queries for functions, classes, imports, and methods
- **`GenericTreeSitterExtractor`** — heuristic-based parser covering 50+ additional languages via installed tree-sitter grammars; uses common node-type patterns (function_definition, class_declaration, import_statement) without per-language config
- **`EXTRA_GRAMMAR_MODULES`** — 20+ additional grammar mappings (Dart, R, Julia, OCaml, Perl, Clojure, Erlang, etc.) for generic extractor fallback
- **Elixir custom extractor** — handles `defmodule` (with dotted names), `def`/`defp` functions with correct `parent_class`, and `use`/`import`/`alias`/`require` imports
- **Tree-sitter grammar dependencies** — 25 `tree-sitter-*` packages added to `[project.optional-dependencies]`

### Fixed

- **PHP tree-sitter grammar loading** — `grammar_module` corrected to `tree_sitter_php.php` (nested module path); PHP parsing now works end-to-end
- **C/C++ function name extraction** — was returning return types (e.g. `void`, `int`) instead of actual function names; now correctly extracts the `declarator` identifier
- **Kotlin import extraction** — added `import_list` to `import_types`; imports are now detected
- **Elixir parsing** — previously returned empty results; new custom extractor handles `defmodule`/`def`/`defp`/`use`/`import` correctly

### Tests

- **5 new test methods** — C function name regression test, C++ function name regression test, PHP class+imports test, Kotlin imports test, Elixir module/functions/imports test
- **TestCTreeSitter, TestCppTreeSitter, TestElixirTreeSitter** — 3 new test classes added

## [0.1.18] - 2026-03-08

### Added

- **Multi-language AST parsers** — regex-based parsers for Rust (structs, enums, traits, impl blocks, `use`/`mod`), Go (`func`, `type`, `import`), Java (classes, interfaces, `import`), Ruby (`class`, `module`, `def`, `require`), and C/C++ (`#include`, functions, structs, enums)
- **Multi-language dependency graph resolvers** — `_resolve_rust_import()` (handles `crate::`, `self::`, `super::`, `mod` declarations), `_resolve_go_import()`, `_resolve_java_import()` (package→path conversion), `_resolve_ruby_import()`, `_resolve_c_import()` (`#include` header resolution)
- **Dynamic file cap** (`_compute_dynamic_cap()`) — replaces fixed 2,000-file cap with repo-aware scaling: <1K source files → no cap, 1K–5K → cap at source count, 5K–20K → cap at 5,000, 20K+ → cap at 10,000
- **Importance-scored file selection** — files scored by type (source > config > docs > tests) and proximity to project root before truncation, replacing naive filesystem-order cutoff
- **Embedding index HTTP API** — `POST /index` and `GET /index/status` endpoints with `IndexStatusResponse` Pydantic model (9 fields: provider, available, status, total/indexed/failed files, coverage, elapsed, vector_search_active)
- **`semantic_search_status` MCP tool** — reports provider, coverage, indexing status, and vector search readiness
- **Community detection shared module** (`code_intel/community.py`) — `louvain_communities()` and `bfs_connected_components()` extracted from duplicate implementations
- **`ASTService.get_symbol_names()`** — public API for symbol name lookup (replaces direct `_ast_cache` access)
- **`networkx` optional dependency** — `graph` extra and included in `code-intel` extra
- **CLI `--timeout` flag** for `code-intel index --background` (default 30 min, prevents indefinite hang)

### Changed

- **`LANG_EXTENSIONS`** — added `.c`, `.h`, `.cpp`, `.hpp`, `.cc`, `.cxx` mappings
- **`_collect_files()`** — now applies importance scoring and dynamic cap instead of hard 2,000-file limit
- **Two-stage search RRF fusion** — keyword results now use composite IDs (`func:path:name`) matching vector key space; fixes silent dropping of keyword-only results during merge
- **`start_indexing()` API response** — returns all 9 `IndexStatusResponse` fields (was only 4)
- **`get_index_progress()`** — caches `total_files` to avoid expensive `CodebaseContextManager` re-creation on every polling call; returns thread-safe snapshot copies

### Fixed

- **FastAPI `class FastAPI` not found** — `fastapi/` directory was excluded by old fixed cap that favored `docs_src/` and `tests/` by filesystem order; dynamic cap + importance scoring now keeps source files
- **FastAPI dependency graph empty** — `applications.py` and `routing.py` had no dependency edges because only Python imports were resolved within the capped file set
- **FastAPI `routing.py` symbols empty** — file was excluded by old cap; now included via importance scoring
- **Deno `worker.rs` symbols empty** — no Rust parser existed; new `parse_rust()` extracts structs, enums, traits, impl blocks, functions
- **Deno Rust files not dependency-graphed** — `_resolve_rust_import()` now resolves `use`/`mod` statements to file paths
- **RRF key space mismatch** — vector results keyed by `func:path:name`, keyword results keyed by `file_path` — keyword-only hits were silently dropped from merged output
- **Multi-line def paren counting** — `_join_multiline_defs()` now strips comments and preserves string literals before counting parentheses; prevents incorrect join on `def foo(x):  # has ( in comment`
- **Nested parens in function signatures** — `parse_python()` replaced `[^)]*` regex with balanced-paren-aware `_match_function_def()` helper; correctly parses `def foo(x: int = max(0, 1))`
- **`_parse_python_params` string handling** — parameter splitter now skips string literals, preventing `)` inside default values (e.g. `"bad ) default"`) from breaking param extraction
- **Background indexer race condition** — `start_background_indexing()` now holds `_reindex_lock` during check-and-set of `_bg_indexer`; prevents duplicate indexer threads
- **`close()` thread safety** — joins background indexer thread (5s timeout) before closing vector store; prevents data corruption from mid-write store closure
- **`_index_progress` thread safety** — all progress field mutations in background thread protected by `_reindex_lock`; `get_index_progress()` returns snapshot copies
- **Inflated coverage metric** — `indexed_files` only incremented when embedding entries are non-empty (was counting files even when `embed()` returned empty vectors)
- **Empty graph `NetworkXError`** — `louvain_communities()` returns singleton communities with modularity 0.0 when graph has no edges
- **Dead `seen` set** — removed redundant deduplication in `_build_keyword_index()` DF calculation (iterating `dict.keys()` is already unique)
- **`_select_by_relevance` encapsulation** — replaced direct `svc._ast_cache` access with public `ASTService.get_symbol_names()` method

### Tests

- **7 new test functions** — RRF merge path integration tests (2), paren-in-comment/string/nested-default edge cases (3), empty-graph community detection (1), `_bg_thread` field coverage (1)
- **5,208 total tests pass**, 0 regressions

## [0.1.17] - 2026-03-08

### Added

- **Agent module extraction** — `agent.py` split into 5 focused modules: `checkpoint_api.py` (checkpoint/undo), `mcp_connector.py` (MCP server wiring), `run_context_builder.py` (full run-context init), `subagent_api.py` (spawn/delegate), `swarm_runner.py` (swarm entry point)
- **Code-intel tool modules** — 15 MCP tools from monolithic `server.py` organized into `tools/analysis_tools.py`, `navigation_tools.py`, `search_tools.py`, `lsp_tools.py`, `learning_tools.py`
- **Code-intel helpers** (`code_intel/helpers.py`) — 15+ pure functions for complexity scoring, convention detection, tech-stack identification, and framework pattern matching
- **Config validator** (`config_validator.py`) — early fail-fast validation of provider, model, API key format, and working directory before agent init
- **Database migrations** (`persistence/migrations.py`) — schema versioning with `check_and_migrate()`; v1→v2 adds `usage_logs` table
- **Async AST initialization** (`ast_service.py`) — `async_initialize(batch_size=50)` parses files concurrently via `asyncio.to_thread()`
- **Swarm coordinator extraction** — `loop.py` split into `failure_handler.py`, `output_harvester.py`, `review_processor.py`, `task_dispatcher.py`
- **Task retry logic** (`orchestrator.py`) — per-task attempt tracking, per-task timeouts, AST reconciliation wiring
- **AST-aware conflict resolution** (`file_ledger.py`) — 3-way merge with base snapshots; reduces false-positive OCC conflicts when parallel agents edit non-overlapping regions
- **Robust JSON task parser** (`task_parser.py`) — 3-strategy fallback (direct → cleaned → balanced brackets) for LLM task decomposition output
- **Adapter output parsing** — `aider.py`, `claude.py`, `codex.py` adapters now extract tokens/cost from subprocess stdout; all adapters gain static `build_command()` methods
- **Updated model registry** (`models.yaml`) — added Claude Opus 4.6, Sonnet 4.6, o3, o4-mini; fixed Haiku 4.5 date; removed deprecated gpt-4-turbo
- **Task file parser** (`task_file_parser.py`) — loads `tasks.yaml`/`tasks.yml`/`tasks.md` with format auto-detection (YAML structured definitions + Markdown heading extraction); integrated into `orchestrator._decompose_goal()` as highest-priority source
- **Swarm TUI dashboard overhaul** — `OverviewPane` composite widget replacing raw DataTable tab; `AgentCard`/`TaskCard` card-based display components; `SwarmSummaryBar` with live agent activity snapshot and pending-task hint; richer `DetailInspector` and `EventTimeline` rendering; +45 lines of swarm-specific TCSS
- **StateStore performance** (`stores.py`) — incremental JSONL reading via `seek()`; state cache with mtime + state_seq change detection; `has_new_events()` stat-only polling (no file I/O); `_synthesize_messages_from_events()` fallback for shared-workspace mode; `_MAX_CACHED_EVENTS = 2000` cap; `build_per_task_costs()`, `build_agent_detail()`, `build_task_detail()` with DAG fallback reconstruction
- **Orchestrator resume & control** (`orchestrator.py`) — `_restore_state()` for resume from persisted state; `_check_control_messages()` for skip/retry/edit_task via `control.jsonl`; `_check_stale_agents()` watchdog-based silence timeout; `_persist_prompt()`, `_persist_task()`, `_persist_manifest()` for TUI inspection and resume
- **Protocol additions** (`models.py`, `io.py`) — `timeout_seconds` field on `TaskSpec` (per-task timeout, 0 = default); `write_json_fast()` atomic write without fsync for TUI-consumed state
- **Coverage threshold** — `[tool.coverage.report]` with `fail_under = 40` added to `pyproject.toml`

### Changed

- **Model registry externalized** — hardcoded `BUILTIN_MODELS` dict in `providers/base.py` replaced with `models.yaml`; loader uses `_load_builtin_models()` from YAML
- **CI pipeline** (`.github/workflows/ci.yml`) — added mypy type checking, pytest coverage reporting, and codecov upload (gated on Python 3.12)
- **CLI entry point** (`cli.py`) — calls `validate_config()` before agent initialization
- **SessionStore** (`store.py`) — runs `check_and_migrate()` on init for forward-compatible schema
- **GLM-5 provider** — fixed `zhipu` → `zai` in model registry to match codebase convention
- **Orchestrator execution loop** — progress-based while loop replaces level-bounded for loop (fixes retry starvation when tasks fail at deep dependency levels)
- **SwarmSummaryBar** — live agent activity labels, pending-task hints, `g`/`t` keybindings for Graph/Timeline navigation

### Fixed

- **`orchestrator.get_state()`** — referenced wrong `BudgetCounter` attribute names (`self._budget.tokens_used` → `used_tokens`, `cost_used` → `used_cost_usd`); was dead-code since TUI reads from persisted state file

### Tests

- **117 new test functions** across 8 files: `test_protocol_io.py` (28 — atomic writes, corrupt JSON recovery, concurrent access), `test_protocol_locks.py` (4 — flock serialization, exception safety), `test_output_harvester.py` (22 — harvest loop, budget accumulation, completion/failure dispatch), `test_orchestrator.py` (28 — `_handle_result`, `_split_by_conflicts`, `_restore_state`, persistence), `test_control_messages.py` (skip/retry/edit_task, cursor tracking, stale agents), `test_task_file_parser.py` (YAML/Markdown parsing, edge cases), `test_ux_features.py` (activity labels, budget keys, agent colors), `test_stores.py` expanded (+35 — read_state caching, incremental JSONL, event synthesis)
- **Coverage threshold** (`fail_under = 40`) enforced in `pyproject.toml`

### Internal

- `agent.py` reduced from ~840L to ~430L (delegates to extracted modules)
- `code_intel/server.py` reduced by ~2,200L (tools + helpers extracted)
- `coordinator/loop.py` reduced from ~1,500L to ~970L (4 modules extracted)
- `attoswarm/cli.py` task parsing extracted to `task_parser.extract_json_array()`
- `stores.py` grew ~230 lines (incremental JSONL, caching, detail builders)
- `orchestrator.py` grew ~250 lines (resume, control messages, persistence, stale-agent watchdog)
- `task_file_parser.py` — 232 LOC new module
- No public API changes — all extractions are internal reorganization

### Planned

- Execution backend abstraction (`BaseEnvironment` ABC with Local/Docker/SSH/Singularity/Modal backends)
- Fix `attoswarm tui` not picking up new TUI widgets when installed via `uv tool install`
- Enabling code understanding tools of attocode to other AI coders as a skill system

## [0.1.16] - 2026-03-06

### Added

- **Graph visualization commands** — `/graph`, `/deps`, `/impact`, `/hotspots` slash commands for interactive codebase graph exploration
- **Graph screen** (`tui/screens/graph_screen.py`) — dedicated TUI screen for dependency graph, impact analysis, and hotspot heatmap visualization
- **Repo overview widget** (`tui/widgets/repo_overview.py`) — interactive codebase tree with fuzzy search, lazy symbol loading, language bar chart
- **Dependency graph widget** (`tui/widgets/dependency_graph.py`) — tree-based dependency visualization
- **Hotspot heatmap widget** (`tui/widgets/hotspot_heatmap.py`) — visual heatmap of code complexity hotspots
- **Impact graph widget** (`tui/widgets/impact_graph.py`) — blast radius visualization for file changes
- **Fuzzy search in repo overview** — search files and symbols with fuzzy matching, auto-expand on symbol match, single-char guard
- **Constants in symbol search** — `top_level_vars` now indexed in fuzzy search and visible in expanded tree nodes
- **5 new MCP code-intel tools** — `graph_query`, `find_related`, `community_detection` + enhancements to existing tools

### Changed

- `symbol_count` property now includes `top_level_vars` (consistent with `get_symbols()`)
- License changed from MIT to custom Attocode License (free for personal use and small teams; larger commercial use requires notification)

### Fixed

- Constants searchable but not visible when expanding tree nodes in repo overview
- Tautological auto-expand tests replaced with score-based assertions

### Tests

- 21 fuzzy search tests (`tests/unit/tui/test_fuzzy_search.py`)

## [0.1.15] - 2026-03-06

### Added

- **Vision support**: `vision_analyze` tool for analyzing images via vision-capable LLMs (accepts URLs, file paths, or base64 data)
- **Inline image support in TUI**: drag-drop or paste image paths into the prompt; images are extracted, base64-encoded, and sent as `ImageContentBlock` alongside text
- **Image path extraction** (`tools/image_utils.py`): `extract_image_paths()` handles bare paths, quoted paths, and macOS backslash-escaped drag-drop paths; `load_image_to_source()` with size/path validation
- **OpenRouter provider preferences**: `OpenRouterPreferences` dataclass for controlling upstream provider routing (order, only, ignore, sort, quantizations, max_price)
- **Model capabilities cache**: `is_vision_capable()` and `get_cached_capabilities()` in `model_cache.py`, populated from OpenRouter `/api/v1/models` architecture data
- **ZAI vision-disable safety**: ZAI provider automatically strips image blocks before sending to GLM models (text-only endpoint); agent sets user-facing warning via `pop_image_warning()`
- **Azure vision support**: `_format_message()` properly converts `ImageContentBlock` to Azure's `image_url` content part format
- **OSS demo eval harness** (`eval/oss_demo/`): manifest-driven benchmarking for multi-agent code-intel tasks with YAML config, result validation, and Markdown report generation

### Changed

- **DRY extraction**: Shared `providers/openai_compat.py` module for `format_openai_content()`, `format_openai_messages()`, `describe_request_error()` — deduplicated from OpenRouter and OpenAI providers
- **Vision tool security hardening**: `danger_level` changed from `SAFE` to `MODERATE`; path traversal protection (resolve against working directory); SSRF protection (reject non-HTTPS URLs and private/internal IPs)
- **Vision provider no longer cached permanently** — provider is created per call, avoiding stale state after model or API key changes
- **ZAI `_strip_images` uses deny-list filter** — filters out `ImageContentBlock` instead of allow-listing `TextContentBlock`, so future block types pass through safely
- **ZAI all-image messages get placeholder** — instead of being silently dropped, all-image messages are replaced with a `[image removed]` placeholder to preserve conversation turn structure
- **ZAI image stripping DRY** — extracted `_maybe_strip_images()` helper shared by `chat()` and `chat_stream()`, eliminating duplicated check-and-strip logic
- **TUI vision check removed** — duplicated vision capability check in `app.py` removed; agent is now the single authority for vision checks; TUI surfaces warnings via `pop_image_warning()` after agent completion

### Fixed

- **Image handling in OpenRouter/OpenAI/Anthropic providers**: `_format_content()` now properly converts `ImageContentBlock` to provider-specific dicts; unknown block types fall back to text representation instead of sending raw dataclass instances; Anthropic URL-source images now use correct `{"type": "url", "url": ...}` format
- **OpenRouter preferences crash on unknown config keys**: `OpenRouterPreferences` construction now filters unknown keys from user config instead of raising `TypeError`
- **Vision tool registration silently swallowing exceptions**: Now logs a warning when the vision tool fails to register
- **TUI accessing private provider/config attributes** — removed `_provider` and `_config` access from TUI; uses public `pop_image_warning()` API instead
- **`pop_image_warning()` was dead code** — now wired into TUI's `on_agent_completed` handler
- **Redundant `MessageLog` query** in `on_prompt_input_submitted` — consolidated to single query

### Tests

- 60 vision tests in `test_vision_tool.py`: input detection, URL/path validation, tool spec, tool execution (local file, base64, URL rejection, SSRF), image path extraction (bare, quoted, escaped, multi-image, drag-drop), `load_image_to_source`, `build_initial_messages` with images, ZAI vision-disabled (strip from chat, strip from chat_stream, all-image placeholder, multi-text-block preservation, warning log assertion, agent pop_image_warning lifecycle), Azure format, vision capability cache
- `test_model_cache.py`: ZAI vision model recognition, text-only exclusion, known model coverage
- `test_openai.py`: content formatting for text and image blocks
- `test_openrouter.py`: preferences construction, unknown key filtering, model capabilities caching
- `test_eval_oss_demo.py`: manifest loading, result validation, report generation

## [0.1.14] - 2026-03-05

### Added

- **Release guard workflow checks** in GitHub Actions:
  - Tag `vX.Y.Z` must match `project.version` in `pyproject.toml`
  - Tag `vX.Y.Z` must match `attocode.__version__`
  - Release aborts if `attocode==X.Y.Z` is already published on PyPI
- **New slash command reliability coverage** (`tests/unit/test_commands_reliability.py`) to validate routed commands pre/post run, command palette routing, and mode/thread persistence.
- **Tool-call diagnostics and resilience events**:
  - Suspicious streamed pseudo-tool markup detection (`tool.markup.suspicious`)
  - Streamed-vs-executed command mismatch detection (`tool.call.mismatch`)
  - Loop-guard activation events (`tool.loop_guard.activated`)

### Changed

- Bumped package version from `0.1.13` to `0.1.14`
- Slash commands now bootstrap a lightweight command context before first prompt, so command features are available earlier.
- Added `/tasks` and `/debug` command handlers and aligned help/palette key hints with current TUI bindings (`Ctrl+T`, `Ctrl+I`).
- Subagent spawning now uses `SubagentSpawner` budget/time controls and returns structured error details.
- Approval "always allow" behavior now uses scoped argument patterns instead of broad command-name grants.
- TUI now surfaces warning-status events for tool-markup drift and loop-guard activation.

### Fixed

- `Plan mode` and `file tracking` unavailable messages no longer suggest unsupported `/config set ...` toggles.
- Policy evaluation now applies bash risk classification for explicit deny on blocked commands.
- Session permission replay no longer restores legacy wildcard bash grants.
- Repeated failing `spawn_agent` calls now switch to local fallback mode instead of repeatedly retrying broken subagent flows.

### Tests

- Added targeted coverage for policy pattern grants, bash block rules, approval bridge scoped grants, markup diagnostics, loop-guard blocking, and subagent fallback behavior.

## [0.1.13] - 2026-03-05

### Added

- **Swarm dashboard control bar** with Pause/Resume and Cancel actions (`SwarmControlBar`)
- **Task-level swarm controls** in Tasks tab: skip pending/ready task (`s`) and retry failed task (`r`)
- **Swarm orchestrator runtime controls**: `pause()`, `resume()`, `skip_task()`, and `retry_task()`
- **Live swarm event callback bridge** for immediate TUI refresh and timeline/event-log updates
- **Extended swarm panel telemetry**: quality counters and budget burn-rate ETA
- **Semantic embedding provider selection** via `ATTOCODE_EMBEDDING_MODEL` and explicit model routing
- **Nomic local embedding provider** (`nomic-ai/nomic-embed-text-v1.5`) and `semantic-nomic` optional dependency extra
- **Incremental semantic indexing APIs**: `reindex_file()` and `reindex_stale_files()` with stale/deleted file handling
- **Vector-store file metadata tracking** for indexed mtime/chunk freshness
- **Queue-based semantic reindex tests** (`test_semantic_search.py`) covering dedup and re-queue behavior

### Changed

- `/spawn` now supports optional model override: `/spawn [--model <model>] <task>`
- `/spawn` now executes delegated work asynchronously via `await _spawn_command(...)`
- `SemanticSearchManager` now uses richer chunks (including method-level chunks) and incremental metadata updates
- `VectorStore` now uses SQLite with `check_same_thread=False` plus lock-guarded DB operations
- Swarm dashboard pane updates are now event-driven for faster visible feedback during task lifecycle transitions

### Fixed

- `/spawn` failure reporting now surfaces actual `error` details when present instead of returning blank/partial failures
- Semantic reindex dispatch on file changes no longer creates one thread per change; now uses bounded queued reindexing
- Help/docs drift for `/spawn` syntax corrected to include `--model`
- Duplicate quality rejection counting in swarm event bridge corrected
- Embedding dimension mismatch now auto-invalidates stale vector index content

### Documentation

- Updated slash-command docs for `/spawn [--model <model>] <task>`
- Updated optional dependency docs with `semantic` and `semantic-nomic` extras
- Updated swarm dashboard docs with runtime controls (pause/resume/cancel + task skip/retry)

### Tests

- Added unit tests for semantic reindex queue behavior (`tests/unit/integrations/context/test_semantic_search.py`)
- Verified context integration suite with new tests included

## [0.1.12] - 2026-03-04

### Added

- **2 new MCP code-intel tools** (20 total): `bootstrap` (all-in-one codebase orientation — summary + repo map + conventions + search in one call) and `relevant_context` (subgraph capsule — BFS from center file(s) with neighbor symbols)
- **`notify_file_changed` MCP tool** — agents can explicitly notify the server about file changes, updating AST index and invalidating stale embeddings immediately
- **`attocode://guidelines` MCP resource** — serves `GUIDELINES.md` (tool inventory, progressive disclosure strategy, task workflows, anti-patterns) to any MCP client
- **File watcher + notification queue** — background `watchfiles` watcher auto-updates AST index; fallback queue file (`.attocode/cache/file_changes`) for CLI-based notifications
- **`notify` CLI subcommand** — `attocode-code-intel notify --stdin` reads JSON from PostToolUse hooks or raw file paths; `--file <path>` for explicit notifications; uses `fcntl` file locking
- **PostToolUse hook management** — `install_hooks()` / `uninstall_hooks()` for Claude Code; `--hooks` flag on `attocode code-intel install claude`; tag-based idempotent dedup; matcher format: plain string (`"Edit|Write|NotebookEdit"`)
- **Agent guidelines** (`GUIDELINES.md`) — shipped inside package: tool inventory with token costs, progressive disclosure levels, codebase-size strategies, task-specific workflows, parallel call groupings, LSP fallback table, 10 anti-patterns
- **Tree-sitter parser** (`ts_parser.py`) — unified parser for 9 languages (Python, JS, TS, Go, Rust, Java, Ruby, C, C++) with graceful degradation when `tree-sitter` not installed
- **AST chunker** (`ast_chunker.py`) — structural code chunking at function/method/class boundaries with source extraction; reciprocal rank fusion (RRF) for merging ranked results
- **Graph store** (`graph_store.py`) — SQLite-backed persistent cache for dependency graph, file metadata, and symbol index; content hashing via xxhash; reduces cold start from 5-15s to 0.5-2s
- **Two-stage semantic search** — wide recall (vector top-50 + keyword top-50) merged with RRF; outperforms single-stage on code retrieval benchmarks
- **Incomplete action retry** — execution loop detects narrative-only responses (no tool calls despite claiming work remains) and auto-retries up to 2 times with a system nudge
- **Configurable compaction thresholds** — `compaction_warning_threshold` and `compaction_threshold` in config, `AgentBuilder.with_compaction()` kwargs, wired through CLI
- **Dual-trigger compaction** — monitors both context window usage and economics budget usage; either hitting threshold triggers compaction
- **Force compaction** — `handle_auto_compaction(force=True)` uses `emergency_compact()` for budget recovery; accurate `tokens_saved` computation
- **`apply_budget_extension()`** — atomic budget extension that correctly syncs soft-limit ratio across `_ctx.budget` and `_ctx.economics.budget`; emits `BUDGET_EXTENSION_REQUESTED/GRANTED/DENIED` trace events
- **Budget extension wired in TUI** — `set_extension_handler()` connected to `BudgetExtensionDialog` in `_run_tui()`
- **Lazy session store** — `ensure_session_store()` allows `/sessions`, `/load`, `/resume` to work before the first prompt
- **`/resume` auto-latest** — calling `/resume` with no argument resumes the most recent session
- **`trace-*` session ID guard** — `/load` and `/resume` return clear errors for dashboard trace session IDs (not resumable)
- **TUI status bar dual metrics** — shows `ctx X%` (context window) and `bud X%` (economics budget) separately, each color-coded by threshold; token section shows both `ctx N/M` and `bud N/M`
- **`_sync_status_metrics()`** — single consolidated method replacing 5 duplicated inline status sync blocks in TUI app
- **`tree-sitter` optional extra** — `pip install attocode[tree-sitter]` for 9 language grammars
- **`watch` optional extra** — `pip install attocode[watch]` for `watchfiles` background watcher
- **PageRank importance scoring** — `DependencyGraph.pagerank()` using power iteration (damping=0.85, 20 iterations)

### Changed

- MCP code-intel server expanded from 18 to 20 tools
- `STANDARD_BUDGET.max_tokens`: 1M → 100M tokens (cost `budget_max_cost=10.0` is now the primary constraint)
- `conventions` tool now supports optional directory scoping
- `semantic_search.index()` expands language coverage when tree-sitter grammars are installed
- `ast_service.initialize()` picks up tree-sitter supported languages dynamically
- `/extend` command now calls `agent.apply_budget_extension()` preserving soft-limit ratio
- `tomli_w>=1.0` moved to required dependencies (Codex TOML installer)
- `mcp` moved from `code-intel` extra to required dependencies

### Fixed

- **Hook matcher format** — `_build_hook_config()` produces `"matcher": "Edit|Write|NotebookEdit"` (string), not `{"tool_name": ...}` (dict) which Claude Code rejected with "matcher: Expected string, but received object"
- **Hook dedup on reinstall** — tag-based detection (`_HOOK_TAG` in command) replaces old `entry.get("matcher") == _HOOK_MATCHER` which couldn't match across format changes, causing duplicates
- **Compaction `tokens_saved` always 0** — now accurately computed as `tokens_before - tokens_after`
- **Budget extension discarding soft limit** — previous inline `ExecutionBudget(...)` construction lost the soft-limit ratio; `apply_budget_extension()` preserves it
- **Status bar showing stale/partial metrics** — consolidated `_sync_status_metrics()` ensures all fields update atomically

### Documentation

- README: editable tool install section (`uv tool install --force --editable ...`)
- `docs/getting-started.md`: same editable install section
- `docs/sessions-guide.md`: lazy init note, trace-vs-resumable session clarification
- `docs/troubleshooting.md`: "Edited code but TUI still shows old behavior" section

### Tests

- `test_code_intel.py`: 1,309 new lines — bootstrap, relevant_context, notify, hooks, guidelines resource, file watcher, notification queue
- `test_agent.py`: `apply_budget_extension()`, `ensure_session_store()`, budget extension events
- `test_completion.py`: `_has_incomplete_action`, `_has_future_intent`, new `analyze_completion` checks
- `test_loop.py`: incomplete action retry logic, force compaction, dual-trigger compaction
- `test_cli.py`: compaction threshold wiring
- `test_commands_sessions.py`: lazy store init, `/load trace-*` error, `/resume` auto-latest
- `test_app.py`: `_sync_status_metrics()` consolidation
- `test_widgets.py`: status bar dual-metric display

## [0.1.11] - 2026-03-03

### Added

- **6 new IDE integration targets for code-intel MCP server** — `attocode code-intel install`
  now supports 10 targets (up from 4):
  - **VS Code / GitHub Copilot** (`vscode`) — writes `.vscode/mcp.json`
  - **Claude Desktop** (`claude-desktop`) — writes `claude_desktop_config.json` at
    platform-specific path (macOS, Linux, Windows)
  - **Cline** (`cline`) — writes `cline_mcp_settings.json` in VS Code globalStorage
  - **Zed** (`zed`) — writes `.zed/settings.json` with Zed's `context_servers` format;
    supports `--global` for user-level install
  - **IntelliJ IDEA** (`intellij`) — prints step-by-step manual setup instructions
  - **OpenCode** (`opencode`) — prints step-by-step manual setup instructions
- **Platform-aware config resolver** — `_get_user_config_dir()` resolves correct config
  paths for Claude Desktop and Cline across macOS, Linux, and Windows
- **Target constants** — `AUTO_INSTALL_TARGETS`, `MANUAL_TARGETS`, `ALL_TARGETS` exported
  from installer module for programmatic use
- **Expanded `code-intel status`** — now checks all 8 auto-install targets (was 4)

## [0.1.10] - 2026-03-03

### Fixed

- **PyPI token leak via sdist over-inclusion** — `snapshot_report.html` (pytest-textual-snapshot
  HTML report) captured environment variables including a PyPI API token. Hatchling's sdist builder
  couldn't resolve `.gitignore` for the nested project layout, so it included everything. Added
  explicit `[tool.hatch.build.targets.sdist]` exclude rules for snapshot reports, session DBs,
  trace files, recordings, and other non-source artifacts.

### Security

- Deleted `snapshot_report.html` containing leaked (auto-revoked) PyPI token
- Added sdist exclusions: `*.db`, `*.jsonl`, `.attocode/traces/`, `.attocode/sessions/`,
  `.attocode/recordings/`, `.claude/`, `.agent/`, `.traces/`, `site/`, `dist/`, `.venv/`

## [0.1.9] - 2026-03-03

### Added

- **7 new MCP code-intel tools** (18 total): `lsp_definition`, `lsp_references`, `lsp_hover`,
  `lsp_diagnostics`, `explore_codebase`, `security_scan`, `semantic_search`
- **Import resolution fix for `src/` layout** — `_detect_source_prefixes()` +
  `_build_file_index()` in `codebase_context.py` fixes dependency graph for projects using
  `src/` package layout (orphan rate: ~100% → 8%, edges: 0 → 1,062)
- **Hierarchical codebase explorer** — `hierarchical_explorer.py` with single-level drill-down,
  importance scores, and symbol annotations
- **Security scanner** — `integrations/security/` with pattern-based secret detection,
  anti-pattern scanning, dependency audit
- **Semantic search** — `integrations/context/semantic_search.py` with keyword-based fallback
  (embedding support optional)
- **Vector store + embeddings** — `vector_store.py` and `embeddings.py` for optional
  embedding-powered search
- **LSP tools** — `tools/lsp.py` registers go-to-definition, references, hover, diagnostics
  as agent tools
- **Explore tool** — `tools/explore.py` for hierarchical codebase navigation
- **Security tool** — `tools/security.py` for codebase security scanning
- **Semantic search tool** — `tools/semantic_search.py` for natural language code search
- **File change notifications** — `_notify_file_changed()` in tool executor notifies codebase
  context, hierarchical explorer, and AST service on file writes/edits
- **LSP enabled by default** — lazy initialization means no cost until first LSP tool call
- **Swarm TUI differential updates** — `AgentsDataTable` and `TasksDataTable` preserve cursor
  position across refreshes
- **AoT graph enhancements** — partial-dependency execution support, timeout overrides per task,
  agent assignment annotations in `DependencyTree`
- **attoswarm decomposer** — new `coordinator/decompose.py` module
- **Project metadata** — authors, keywords, classifiers, and project URLs added to `pyproject.toml`

### Changed

- MCP code-intel server expanded from 11 to 18 tools
- `FeatureConfig.enable_lsp` default changed from `False` to `True`
- `PolicyEngine` — new safe tool rules for explore, security, and LSP tools
- Barrel exports updated in `integrations/__init__.py` and `integrations/context/__init__.py`

### Fixed

- **Dependency graph completely broken for `src/` layout projects** — imports like
  `from attocode.core.loop import ...` were unresolvable because the file index only contained
  `src/attocode/core/loop.py` keys; the resolver looked up `attocode/core/loop.py` which didn't
  match. Now `_build_file_index()` adds prefix-stripped alternate keys. This fixes
  `dependency_graph`, `dependencies`, `impact_analysis`, `hotspots`, and `project_summary`
  MCP tools.

### Tests

- `test_decompose.py` — new decomposer tests
- Updated `test_aot_graph.py`, `test_scheduler.py`

## [0.1.8] - 2026-03-02

### Added

- **Hotspots: percentile-based scoring** — composite scores now use project-relative
  percentile ranks (0.0-1.0) instead of raw values, adapting to any project size
- **Hotspots: adaptive category thresholds** — god-file, hub, coupling-magnet, and
  new wide-api categories use P90 of project distribution with minimum floors
- **Hotspots: function-level hotspots** — "Longest functions" section shows top 10
  functions by composite complexity (length + params + missing return type)
- **Hotspots: public API surface** — `pub=N` metric per file, `wide-api` category
  for files with many public symbols
- **Conventions: per-directory divergence** — detects when directories (e.g. tests/)
  diverge > 20pp from project-wide type hint or docstring rates
- **Conventions: error hierarchy detection** — scans for Exception subclasses,
  reports root exceptions and subtypes
- **Conventions: `__all__` detection** — counts files defining `__all__` exports
- **Conventions: `slots=True` / `frozen=True`** — enhanced dataclass decorator parsing
- **Conventions: visibility distribution** — reports public/private function percentages
- **Conventions: method types** — reports @staticmethod, @classmethod, @property counts
- **Code-intel MCP server** — `attocode-code-intel` standalone MCP server exposing 11
  code intelligence tools (repo_map, symbols, search_symbols, dependencies,
  impact_analysis, cross_references, file_analysis, dependency_graph,
  project_summary, hotspots, conventions) for use by any MCP-compatible AI assistant
- **Code-intel installer** — `attocode code-intel install <target>` installs the MCP
  server into Claude Code, Cursor, Windsurf, or Codex; `uninstall` and `status` commands
- **Codex installer support** — `attocode code-intel install codex` writes
  `.codex/config.toml` (TOML-based config) with `--global` for user-level install
- **`tomli_w` dependency** — added for TOML writing support (Codex config)

## [0.1.7] - 2026-03-01

### Added

- **Swarm TUI overhaul** — TabbedContent layout with 5 tabs (Overview, Tasks, Agents, Events, Messages)
- `TasksDataTable`, `AgentsDataTable` — DataTable widgets with row selection and status icons
- `EventsLog` — RichLog with delta-append, auto-scroll, color-coded events
- `DependencyTree` — Tree widget with collapsible task dependency hierarchy
- `MessagesLog` — orchestrator-worker inbox/outbox message viewer
- `SwarmSummaryBar` — always-visible phase/counts/cost/elapsed summary
- `dag_summary` and `elapsed_s` fields in SwarmState
- Enriched DAG nodes with description, task_kind, role_hint, assigned_agent, target_files, result_summary, attempts
- `read_all_messages()` in StateStore for unified inbox/outbox timeline
- Richer task transition events with `assigned_agent`; `model` field in `_active_agents()`

### Fixed

- Tasks stuck in PENDING column — status_map missing `running`, `reviewing`, `blocked`, `done` statuses
- Agent status override (was always "running"/"idle", now uses actual status from state)
- Footer showing 0/0 (dag_summary and elapsed_s not written to state)
- Event timeline flicker (switched from Static full-rerender to RichLog delta-append)
- Double-click requirement for task/agent selection (switched to DataTable cursor_type="row")

### Known Bugs

- `attoswarm tui` shows old layout when installed via `uv tool install .` — tool snapshot doesn't pick up working-tree widget changes from `attocode` package. Workaround: use `uv run attoswarm tui` from project dir, or commit and reinstall.

## [0.1.6] - 2026-03-01

### Added

- **Tool argument normalization** — `_normalize_tool_arguments()` with alias mapping, fuzzy matching, and type coercion for non-Anthropic LLMs (GLM-5 etc.)
- **Improved tool descriptions** — explicit parameter names in write_file, edit_file, read_file, list_files, glob_files, bash
- **New provider tests** — Azure, OpenAI, OpenRouter, fallback chain, resilient provider
- **New integration tests** — MCP split, quality, tasks, verification gate, interactive planning
- **New tricks tests** — failure evidence, KV cache, recitation, reversible compaction

### Changed

- Tool executor wires `coerce_tool_arguments()` into execution pipeline (was built but never called)
- Various provider, integration, and safety module improvements

### Fixed

- Mermaid diagrams not rendering on GitHub Pages documentation (added mermaid.js CDN + init script)
- Recording gallery HTML not rendering exploration graph mermaid diagrams (switched to `<div class="mermaid">` + mermaid.js)

## [0.1.5] - 2026-02-28

### Added

- **Session resume & persisted permission grants** — `/resume` works in-session; grants loaded from DB on startup
- **Skill system overhaul** — long-running lifecycle (init/execute/cleanup), `SkillStateStore` for persistent state, `SkillDependencyGraph` with topological sort and version compatibility
- **Unified session graph recording** — `SessionGraph` DAG covering all event types (LLM, tools, subagents, budget, compaction); `PlaybackEngine` for frame-by-frame replay with filtering; Mermaid diagram export
- **Landlock sandbox enforcement** — actual Linux ctypes syscall wrappers (`PR_SET_NO_NEW_PRIVS`, `ruleset_create`/`add_rule`/`restrict_self`) replacing shell fallback
- **Swarm TUI data enrichment** — per-task JSON persistence, DAG+event fallback reconstruction, agent cards show task titles and model info, `TaskDetailScreen` modal, `agent_id` in all swarm events
- **Thread manager serialization** — `snapshot_all()`, `restore_snapshots()`, `to_dict()`/`from_dict()` for DB persistence
- **Policy engine grant loading** — `load_grants()` bulk import, `approved_commands` property
- **TUI theme management** — `set_theme()` with dark/light/auto, `active_theme_name` property
- **Documentation** — Architecture, Providers, Sandbox, Budget, MCP, Testing guides; Contributing guide; LICENSE file
- **CI/CD pipeline** — `.github/workflows/` with GitHub Actions
- **Package typing markers** — `py.typed` for `attocode_core` and `attoswarm`
- **Example swarm project** — [attocodepy_swarmtester_3](https://github.com/eren23/attocodepy_swarmtester_3) demonstrates hybrid swarm orchestration

### Changed

- Swarm orchestrator writes enriched `active_agents` (model, task_title) and per-task JSON files
- `SubagentManager._emit_status()` propagates model through all lifecycle phases
- `StateStore.build_task_detail()` falls back to DAG+event reconstruction when task files missing
- `StateStore.build_agent_detail()` enriched with task_title, duration from events, result message
- Agent grid shows task title (30 chars) instead of raw task_id
- Task board column headers include "click to inspect" hint
- Detail inspector shows task_title/duration/result for agents, agent/model/duration for tasks

### Tests

- New test modules for: agent state machine, subagent spawner, blackboard, delegation, budget pool, dynamic budget, graph types, playback, docker/landlock/seatbelt sandboxes, skill dependency graph, skill state, skill executor, thread manager

## [0.1.4] - 2026-02-27

### Added

- **MCP integration overhaul**
  - `MCPClient.connect()` now expands `${VAR}` env references via `_expand_env()` and inherits parent `os.environ` (previously child process lost PATH)
  - Agent uses `MCPClientManager` for MCP lifecycle (eager + lazy loading)
  - `/mcp list` shows real connection state (connected/failed/pending) instead of always "configured"; failed servers show error message
  - `/mcp tools`, `/mcp search`, `/mcp stats` fallback to `_registry` when ctx is not yet available
  - `ToolRegistry.set_tool_resolver()` for lazy MCP tool discovery

- **Swarm system enhancements**
  - New modules: `cc_spawner.py` (Claude Code subprocess spawner), `critic.py` (wave review + fixup tasks), `roles.py` (role config with scout/critic/judge)
  - Wave review: critic role can assess completed waves and generate fixup tasks
  - Scout pre-execution: read-only agent gathers codebase context before implementation tasks
  - Quality gate wired to execution with LLM judge scoring, threshold relaxation for foundation tasks, retry with feedback
  - Model failover on consecutive timeouts/rate-limits
  - Hollow detection emits `swarm.hollow_detected` events
  - Task completion events now include output, files_modified, tool_calls, session_id, num_turns, stderr

- **`/swarm` command group** — 7 subcommands: `init`, `start`, `status`, `stop`, `dashboard`, `config`, `help`
  - `/swarm init` auto-generates `.attocode/swarm.yaml` from current model
  - `/swarm start <task>` launches swarm execution inline
  - `/swarm status` shows live task/worker/phase state

- **TUI improvements**
  - Swarm dashboard: 8 new dedicated panes (overview, tasks, workers, quality, files, decisions, model health, AST blackboard)
  - `swarm_dashboard.tcss` stylesheet
  - Focus screen refactored with improved layout
  - Swarm monitor: enhanced rendering and state display
  - Status bar: new swarm-aware metrics
  - Tool calls widget: expanded display
  - Event system: new event types and hooks for swarm integration
  - `AgentInternalsPanel` widget

- **Timeline screen** — `TimelineScreen` accepts `state_fn` callback for live polling with 0.5s timer and proper `on_unmount` cleanup

- **`AgentConfig`** gains `provider` and `api_key` fields
- **`PolicyEngine`** — new safe rules for `codebase_overview`, `get_repo_map`, `get_tree_view`
- **`TraceCollector._increment_counters()`** internal API + `TraceWriter` wired to it

### Changed

- **Timeout defaults** increased from 120s → 600s across all providers (Anthropic, OpenAI, OpenRouter, Azure, ZAI, resilient provider)
- **Subagent timeouts** tripled (e.g. default 5min → 15min, researcher 7min → 20min)
- **Subagent max iterations** doubled (e.g. default 15 → 30, researcher 25 → 50)
- **Timeout extension on progress** 60s → 120s; budget max duration 3600s → 7200s
- **`AgentBuilder.with_provider()`** now forwards `timeout` kwarg
- **Streaming failure fallback** — execution loop now falls back to non-streaming before erroring
- **`httpx.StreamError`** now caught in OpenAI/OpenRouter `chat_stream()`
- **`_describe_request_error()`** helper for OpenAI/OpenRouter — better error messages for httpx timeouts
- **`InefficiencyDetector._detect_empty_responses()`** skips events lacking token data (fewer false positives)
- **Agent's `_run_with_swarm()`** rewritten: uses `cc_spawner`, `SwarmEventBridge`, AST server sharing, proper result mapping
- **`SwarmConfig`** gains new fields; barrel re-exports for cc_spawner, roles, critic
- **attoswarm CLI** — major refactor with proper backend command building (`_build_backend_cmd`), environment variable stripping for nested agent sessions (`_STRIP_ENV_VARS`), `RoleConfig` support in schema

## [0.1.3] - 2026-02-26

### Added

- **Recording integration** — `integrations/recording/` with `RecordingSessionManager` for session capture; `--record` CLI flag and `record` config option; HTML export for visual replay
- **Codebase tools** — `tools/codebase.py` with `get_repo_map`, `get_tree_view`; auto-registered when codebase context is available; preseed repo map injected on first run so the LLM has project structure from turn 1
- **AST services** — `ast_service.py`, `cross_references.py` with `ASTService`, `CrossRefIndex`, `SymbolLocation`, `SymbolRef`; exported from context integration
- **Model cache** — `providers/model_cache.py` with `init_model_cache()` and model context-window lookup; replaces hardcoded 200k default with per-model values
- **attoswarm coordinator** — `coordinator/aot_graph.py`, `event_bus.py`, `orchestrator.py`, `subagent_manager.py`; `workspace/file_ledger.py`, `reconciler.py` for multi-agent file coordination
- **attoswarm TUI** — Swarm dashboard, focus screen, timeline screen; `swarm_bridge.py`; `swarm/` widgets; `swarm.tcss` styles
- **CLI** — `--version` flag; `--record` flag
- **Config** — `record` option for session recording

### Changed

- **Conversation persistence** — Messages persist across TUI runs; subsequent prompts carry over prior conversation; `/clear` resets conversation history in addition to screen
- **Doom loop blocking** — Tool calls identical 5+ times are hard-blocked before execution with `LoopDetector.peek()`; blocked calls return structured error for the LLM
- **Completion analysis** — Removed future-intent and incomplete-action heuristics from `analyze_completion()`
- **Tool events** — `TOOL_START`, `TOOL_COMPLETE`, `TOOL_ERROR` now include `args` and `iteration` metadata
- **Codebase context** — Extended with preseed map, symbol extraction; `get_preseed_map()` for first-turn injection

### Tests

- `test_aot_graph.py`, `test_event_bus.py`, `test_file_ledger.py`, `test_reconciler.py`, `test_stores.py` — attoswarm coordinator and workspace
- `test_ast_service.py` — AST service
- `test_model_cache.py` — model cache pricing and context lookup
- `test_recording/` — recording integration
- Updated `test_codebase_context.py`, `test_completion.py`, `test_anthropic.py`, `test_attoswarm_snapshots.py`

## [0.1.2] - 2026-02-24

### Added

- **`attoswarm` package** — standalone hybrid swarm orchestrator with file-based coordination protocol
  - `coordinator/loop.py` — `HybridCoordinator` main loop with task state machine, dependency DAG, watchdog, budget enforcement
  - `coordinator/scheduler.py` — dependency-aware task assignment matching roles to free agents
  - `coordinator/merge_queue.py` — completion claim tracking with judge/critic quality gates
  - `coordinator/state_writer.py` — atomic state snapshot persistence
  - `coordinator/budget.py` — token + cost tracking with hard-limit enforcement
  - `coordinator/watchdog.py` — heartbeat-based agent health monitoring
  - `adapters/` — subprocess-based agent adapters for Claude, Codex, Aider, and Attocode backends with stdin/stdout line protocol
  - `protocol/` — `TaskSpec`, `RoleSpec`, `SwarmManifest`, `InboxMessage`, `OutboxEvent` models; atomic JSON I/O; file-based locks
  - `workspace/worktree.py` — git worktree isolation per agent with branch lifecycle and graceful fallback when `.git` missing
  - `config/` — YAML config loader with `SwarmYamlConfig` schema (roles, budget, merge, orchestration, watchdog, retries)
  - `cli.py` — Click CLI with `run`, `start`, `tui`, `resume`, `inspect`, `doctor`, `init` commands
  - `tui/` — Textual dashboard for live run monitoring (phase, tasks, agents, events)
  - `replay/` — `attocode_bridge.py` for replaying swarm runs
  - Decomposition modes: `manual`, `fast`, `parallel`, `heuristic`, `llm` (falls back to `parallel`)
  - Heartbeat wrapper script with `[HEARTBEAT]`/`[TASK_DONE]`/`[TASK_FAILED]` protocol markers and debug mode
  - Task state machine: `pending → ready → running → reviewing → done/failed` with transition validation
- **`attocode_core` package** — shared utilities extracted for cross-package use
  - `ast_index/indexer.py` — `CodeIndex.build()` scans Python/TS/JS files for symbols (functions, classes, imports)
  - `dependency_graph/graph.py` — `DependencyGraph.from_index()` with `impacted_files()` transitive closure
- **TUI swarm monitor** (`src/attocode/tui/screens/swarm_monitor.py`) — fleet-level Textual screen
  - Auto-discovers runs via `**/swarm.state.json` glob
  - Fleet view with phase, task counts, agent counts, error counts
  - Per-run detail: tasks table (state, kind, role, attempts, title, error), events table (heartbeat/stderr filtered), agents table (CWD, restarts)
  - Budget display in title bar (tokens + USD)
  - File change events shown inline in events table
  - `Ctrl+M` binding and `/swarm-monitor` command
- **CLI hybrid swarm integration**
  - `--hybrid` flag routes to `attoswarm` coordinator
  - `attocode swarm <subcommand>` passthrough (start, run, doctor, init, tui, inspect, resume)
  - `attocode swarm monitor` aliased to `attoswarm tui`
- **`TraceVerifier`** (`tests/helpers/trace_verifier.py`) — post-run integrity checker
  - 7 checks: poisoned prompts, task transition FSM, terminal events, stuck agents, budget limits, exit code propagation, coding task output evidence
  - `run_all()` + `summary()` for CI/manual use
- **`SyntheticRunSpec`** test fixtures (`tests/helpers/fixtures.py`) — builds complete fake run directories for deterministic TUI/integration testing
- **Example config** (`.attocode/swarm.hybrid.yaml.example`) — ready-to-copy hybrid swarm config
- **Operations guide** (`docs/hybrid-swarm-operations.md`) — runbook covering prerequisites, commands, observability, configs, test matrix, TUI ops, failure modes
- **`swarm-verify` skill** (`.attocode/skills/swarm-verify/`) — skill for verifying swarm run integrity
- **File change detection on task completion** — `_detect_file_changes()` runs `git diff --name-only HEAD` + `git ls-files --others` in agent worktree, emits `task.files_changed` event
- **Workspace mode in spawn events** — `agent.spawned` events include `cwd`, `workspace_mode`, `workspace_effective`

### Changed

- `_run_single_turn()` now exits with code 1 when `result.success` is False
- Version test no longer asserts specific version number

### Tests

- **`tests/unit/attoswarm/`** (9 files, ~60 tests) — scheduler dependency resolution, worktree creation/fallback/cleanup, heartbeat wrapper generation, merge queue roundtrip, budget overflow, CLI commands, adapter parsing, resume, spawn logging
- **`tests/unit/attocode_core/`** (1 file) — `CodeIndex.build()` Python symbol extraction
- **`tests/unit/tui/test_attoswarm_snapshots.py`** (5 snapshot tests) — empty init, executing, completed, failed with errors, many agents
- **`tests/unit/test_trace_verifier.py`** (22 tests) — all 7 verifier checks with pass/fail cases
- **`tests/integration/test_attoswarm_smoke.py`** — deterministic smoke tests using fake worker scripts
- **`tests/integration/test_attoswarm_live_smoke.py`** — opt-in live backend tests (`ATTO_LIVE_SWARM=1`)
- **`tests/unit/test_cli.py`** — swarm passthrough dispatch, exit code propagation (success + failure)

## [0.1.1] - 2026-02-22

### Fixed

- **Dashboard CSS ID mismatch** — Tab bar (`#dashboard-tab-bar`) and footer bar (`#dashboard-footer-bar`) were unstyled because CSS selectors targeted non-existent `#dashboard-header` and `#dashboard-footer` IDs. Selectors now match the actual widget IDs rendered in `DashboardScreen.compose()`.
- **Deleted files silently failing in incremental AST updates** — `CodebaseContextManager.update_dirty_files()` would throw on `Path.read_text()` for deleted files and silently `continue`, leaving the file permanently in `_dirty_files`. Now checks `Path.exists()` first; if deleted, removes the file from `_ast_cache`, `_file_mtimes`, and all forward/reverse dependency graph edges, and emits `SymbolChange(kind="removed")` for each symbol so downstream consumers are notified.
- **Memory leak from empty sets in reverse dependency graph** — After `rev.discard(rel_path)`, empty sets remained as keys in `_dep_graph.reverse`. Now cleaned up with `del self._dep_graph.reverse[target]` when the set becomes empty.
- **Dead code in `loop.py`** — Removed unreachable `_codebase_ast` and `_code_analyzer` invalidation branches in `_handle_file_edit()`. These attributes are never initialized on the agent context; only the `codebase_context.mark_file_dirty()` + `update_dirty_files()` path is live.

### Added

- **LLM streaming events wired to live dashboard** — `LLMStreamEnd` events (the majority of LLM calls) now feed `LiveTraceAccumulator.record_llm()`. Previously only non-streaming `LLMCompleted` events were tracked, making the live dashboard blind to most LLM activity.
- **Budget warning tracking in live dashboard** — `LiveTraceAccumulator` now has `budget_warnings` and `last_budget_pct` fields. `on_budget_warning()` feeds these, and the Session Stats box in the live dashboard displays budget warning count and last reported percentage.
- **JS/TS class method extraction** — `parse_javascript()` now tracks `current_class` with brace depth and extracts methods into `ClassDef.methods`, matching the Python parser's behavior. Previously JS class methods were invisible to `diff_file_ast()` and the repo map.
- **JS/TS function return type capture** — `parse_javascript()` now captures return type annotations (e.g., `: Promise<void>`) for both top-level functions and class methods via an extended regex pattern.
- **Session sorting in browser** — Session browser pane supports `s` key to cycle through sort modes: newest first (default), cost descending, efficiency descending, iterations descending. Sort is applied after text filtering.
- **Per-iteration cost column in token flow view** — Token flow table in session detail now shows an "Iter Cost" column (`cumulative_cost - prev_cost`) alongside the existing cumulative cost, making it easy to identify expensive iterations.
- **Empty/loading states for dashboard panes** — Session detail shows "Select a session from the Sessions tab to view details." when no session is loaded. Compare pane shows updated guidance. Session browser shows descriptive message when no trace directory or files exist.

### Tests

- **`test_live_dashboard.py`** (14 tests) — `LiveTraceAccumulator`: LLM recording, rolling windows, tool counting, error tracking, cache rate calculation, top tools sorting, empty defaults, iteration recording, budget warning fields.
- **`test_viz_widgets.py`** (27 tests) — `SparkLine`: empty/single/uniform/normal data, max width. `BarChart`: empty/single/aligned items, zero values. `PercentBar`: 0%/50%/100%/clamped values, threshold colors (green/yellow/red), labels. `ASCIITable`: empty/single row, alignment, separator, missing cells, content height. `SeverityBadge`: all severity levels, unknown fallback, case insensitivity, bracket formatting.
- **`test_analysis.py`** (22 tests) — `SessionAnalyzer`: summary metrics, efficiency score range, zero-iteration safety, timeline ordering/structure, token flow cumulative cost/sorting, tree grouping by iteration. `InefficiencyDetector`: excessive iterations (spinning detection, no false positives with tools), repeated tool calls (doom loop, threshold), token spikes (detection, uniform data). `TokenAnalyzer`: cache efficiency, token breakdown, total cost, cost by iteration, token flow points.
- **`test_dashboard_panes.py`** (21 tests) — `SessionInfo` dataclass creation and slots. `DashboardScreen`: tab definitions, keys, labels, pane IDs, default/custom init, tab cycling math, detail flag. `SessionDetailPane`: sub-tab keys and labels. `ComparePane`: initial state.

## [0.1.0] - 2026-02-20

### Added

- **Core agent** — `ProductionAgent` with ReAct execution loop, tool registry, and event system
- **LLM providers** — Anthropic, OpenRouter, OpenAI, Azure, ZAI adapters with fallback chains
- **Built-in tools** — file operations (read/write/edit/glob/grep), bash executor, search, agent delegation
- **TUI** — Textual-based terminal interface with message log, streaming buffer, tool call panel, status bar, thinking panel, swarm panel, and keyboard shortcuts
- **Budget system** — execution economics, loop detection, phase tracking, dynamic budget pools, cancellation tokens
- **Context engineering** — auto-compaction, reversible compaction, KV-cache optimization, failure evidence tracking, goal recitation, serialization diversity
- **Safety** — policy engine, bash classification, sandbox system (seatbelt/landlock/docker/basic)
- **Persistence** — SQLite session store with checkpoints
- **MCP integration** — client, tool search, tool validation, config loader
- **Swarm mode** — multi-agent orchestrator with task queue, worker pool, quality gates, wave execution, recovery, event bridge
- **Tasks** — smart decomposer, dependency analyzer, interactive planning, verification gates
- **Quality** — learning store, self-improvement, auto-checkpoint, dead letter queue, health checks
- **Utilities** — hooks, rules, routing, retry, diff utils, ignore patterns, thinking strategy, complexity classifier, mode manager, file change tracker, undo
- **CLI** — Click-based with `--model`, `--provider`, `--swarm`, `--tui/--no-tui`, `--yolo`, `--trace`, `--resume` flags
- **Tracing** — JSONL execution trace writer with cache boundary detection
- **Skills & agents** — loader, executor, registry for `.attocode/` directory system
- **LSP integration** — language server protocol client
