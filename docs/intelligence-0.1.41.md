# Attocode Intelligence 0.1.41

Version 0.1.41 corrects reset delays from the service rate limiter. It also includes stronger HTTP resource tests and updated HTTP guides.

## Upgrade

```sh
uv tool install --python 3.12 'attocode-code-intel==0.1.41'
attocode-code-intel --version
```

For a self-hosted service, retain its extras during the upgrade:

```sh
uv tool install --python 3.12 'attocode-code-intel[service]==0.1.41'
```

Container deployments rebuild or replace their service image.
Restart the self-hosted HTTP service after upgrading its package to load the fix.
Reconnect an MCP host separately after updating its package. A CLI version does not identify an existing server process.

## Rate-limit reset delay

The old calculation reported one second whenever its request window was nonempty.
The server now reports whole seconds until the oldest live request expires. It rounds fractional delays up.
For example, 39.5 seconds becomes `Retry-After: 40` on a denied request.
Allowed responses use the same calculation for `X-RateLimit-Reset`.

Request admission, remaining counts, key/category boundaries, defaults, and service-only activation remain unchanged.
The existing `ATTOCODE_RATE_LIMIT_RPM` setting retains its behavior. Local HTTP does not gain a rate limiter.

## HTTP resource coverage and guides

Maintained tests cover explicit authorized URI workspaces, branch/commit selection, mixed-tenant requests, and valid daily responses after profile rejection.
Source markers and changed caller paths distinguish the selected repository and revision from the header/default fallback.
A scheduling barrier overlaps two authenticated requests before real repository authorization. This is a bounded fixture, not a general concurrency guarantee.

The HTTP guide now uses the current package and commands. It explains local/static versus service/JWT authentication, native MCP, REST operations, and resource selection.
Local HTTP reads the working tree. Service mode reads authorized committed snapshots and accepts the MCP workspace-header default.
Shared REST operations use body arguments and ignore the MCP default headers.

## Verification and limits

Four ASGI response cases cover allowed requests, denial, oldest-entry expiry, and an empty window. A denied client retries after the advertised wait.
The [prospective hosted check](https://github.com/eren23/attocode/actions/runs/46512782378) qualified three timing failures and one passing control before the fix. The same four tests pass afterward.
The exact whole-second retry input remains a separate test follow-up. The current source uses the ceiling calculation.

The maintained HTTP suite contains 24 cases, with seven separate stdio resource-profile cases. They run in combined and Python 3.12/3.13 product cohorts.
The Python 3.12/3.13 candidate verifiers and post-publication verification use published 0.1.40 as their upgrade baseline. Release gates also cover package/source identity, PostgreSQL, native grammars, real language servers, and macOS wheels.

These checks do not establish distributed quotas, restart delivery, native-host UI acceptance, broad concurrency safety, or a performance gain.
No hosted feature becomes enabled by default. Earlier search/freshness limits remain documented in the previous release notes.
