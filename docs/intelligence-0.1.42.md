# Attocode Intelligence 0.1.42

Version 0.1.42 redacts malformed response data in the stdio-to-HTTP client bridge diagnostics.
This is the opt-in `mcp-proxy` command introduced in 0.1.35.
It also adds whole-second coverage for the existing service rate-limit reset calculation.

## Upgrade

Install the CLI and local stdio server:

```sh
uv tool install --python 3.12 'attocode-code-intel==0.1.42'
attocode-code-intel --version
```

Keep service extras when you upgrade a service deployment:

```sh
pip install --upgrade 'attocode-code-intel[service]==0.1.42'
```

Restart the bridge process after you upgrade the package that it uses.
Reconnect an MCP host separately after you update its package.
A CLI version does not identify an existing server process.

## Client bridge diagnostics

The qualified `uv.lock` selects MCP SDK 1.26.0.
That version could include malformed HTTP response data in a Pydantic traceback on stderr.
The published dependency requirement remains `mcp>=1.26,<2`.

The bridge replaces messages and arguments from `mcp.client.streamable_http` with fixed text while the bridge runs.
It removes exception and stack payloads, preserves severity, and removes only its owned filter on exit.

Typed protocol results, valid MCP errors and cancellation routing remain unchanged.
This fix covers only `mcp.client.streamable_http` during the bridge lifetime.
Other SDK loggers remain outside this claim.
This release adds no automatic request replay or bridge reconnection.
The checks establish no time bound for client connection, initialization or request completion.

## Verification

One prospective Actions check qualified one diagnostic exposure and three passing controls before the fix.
The same four CLI cases pass afterward without changes.
They cover authentication refusal, same-port upstream process replacement, socket-drop request handling and malformed-response redaction.

In the drop case, a fresh bridge initializes successfully after the original bridge closes.
The peer receives the dropped call once. The check confirms no replay.
Three logging cases cover DEBUG and ERROR diagnostics and filter restoration after failure.

The whole-second rate-limit case denies a request at 1020.0, reports a 40-second wait, and retries successfully at 1060.0.
The calculation and four earlier rate-limit cases remain unchanged.

All seven bridge cases, 29 HTTP/rate cases and seven stdio controls run unskipped in each full suite.
Candidate verifiers check clean installs of 0.1.42 and upgrades from actual published 0.1.41.
Release gates also check source/package identity, PostgreSQL, native grammars, real language servers and macOS wheels.

The process-replacement checks use an owned authenticated stateless peer between completed calls.
The drop check closes the original bridge before it creates a fresh bridge.
It establishes no completion bound while the client keeps the stdio input stream open.
These fixtures establish no host-UI, deployed-service, general latency or broad concurrency guarantee.
No hosted feature becomes enabled by default. Dependencies and earlier search/freshness limits remain unchanged.
