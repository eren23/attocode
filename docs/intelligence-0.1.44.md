# Attocode Intelligence 0.1.44

Version 0.1.44 makes tool calls faster while the server builds its indexes.

## Upgrade

Install the CLI and local stdio server:

```sh
uv tool install --python 3.12 'attocode-code-intel==0.1.44'
attocode-code-intel --version
```

Keep service extras when you upgrade a service deployment:

```sh
pip install --upgrade 'attocode-code-intel[service]==0.1.44'
```

Reconnect each MCP host after you update its package.
A CLI version does not identify an existing server process.

## Calls during indexing

After the first tool call, background jobs build the search index and the symbol index.
The jobs and the calls share one Python process, so a call that overlapped a job was slow.
Both jobs now wait between files while a tool call runs.

The measurement uses Django (6,815 files) on GitHub runners, with three rounds for each server:

| Situation | Second call before | After |
|---|---|---|
| Empty index | 9.7 to 11.7 s | 1.6 s |
| Restart with a saved index | 4.7 to 4.8 s | 1.4 s |
| `inspect_symbol` as the first call | 12.6 to 13.3 s | 1.8 to 1.9 s |

The search index is ready at about the same time as before.

The pause ends early if the call needs the search index, opens the index database, or stops the symbol index job after an edit.
It also ends after 10 seconds.

## Verification

Before the change, two new cases failed in GitHub Actions and four controls passed. All six pass now, also in 15 repeated runs.

A stress test used Django, Excalidraw, Hugo and Tokio on Linux and macOS.
It ran random calls, edits during indexing, cancelled calls, and two servers on one project. It found no errors.
A comparison of 60 answers for each project found no difference in results from the pause, except one line break at the end of a snippet.

Candidate verifiers check clean installs of 0.1.44 and upgrades from published 0.1.43.

## Limits

- An edit during indexing can still make the next call slow. In Django, it took up to 15 seconds in the edit comparison, and up to 40 seconds in the stress test. Version 0.1.43 has the same limit.
- The first `inspect_symbol` in a large new project still takes several seconds.
- The times come from GitHub runners. They are not a latency guarantee.
- Dependencies, defaults and tool definitions are unchanged.
