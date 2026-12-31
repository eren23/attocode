# Attocode Intelligence 0.1.43

Version 0.1.43 repairs problems that coding agents had in daily work.
We read local agent logs and corrected the causes that were in our code.

## Upgrade

Install the CLI and local stdio server:

```sh
uv tool install --python 3.12 'attocode-code-intel==0.1.43'
attocode-code-intel --version
```

Keep service extras when you upgrade a service deployment:

```sh
pip install --upgrade 'attocode-code-intel[service]==0.1.43'
```

Reconnect each MCP host after you update its package.
A CLI version does not identify an existing server process.

The parser changed, so saved indexes become invalid one time.
The server builds them again when it needs them.

## Arguments

Agents often send a wrong argument name, for example `file_path` instead of `files`.
The server refused these calls. It now does these steps before it validates a call:

- It renames a known alias when only one property can match. A correct name always wins.
- It puts a single value into a list when the tool needs a list.
- It raises a token limit that cannot hold a write confirmation or one source line. The limit goes to 2,000 tokens at most.

The server still validates each call. A wrong call still gets a short error.
Two spellings of one folder now count as one project.

## Search

`fast_search` scans the files directly when no current index exists.
A repository with more than 20,000 files still builds the index. A current saved index works as before.

A search with `path` lost its matches when the server used an index.
This affected `fast_search`, `regex_search` and `frecency_search`. The searches now return these matches.

## References

`inspect_symbol` now finds these references:

- Default exports, also with a different local name, `memo(X)` or `export { X as default }`.
- Dynamic imports, for example `lazy(() => import("./x"))`.
- JSX components, for example `<X />`.
- Functions as values, for example `onClick={save}`. The new kind is `argument`. It adds no edge to the call graph.
- Path aliases from a config that extends another config and has `paths` without `baseUrl`.

An empty language-server answer counts as `verified` only after that server found references in the session.
With 0 references, the result says that this does not prove that the symbol is unused.

## Claude Code trial

`inspect_symbol`, `impact_analysis` and `suggest_tests` have the `anthropic/alwaysLoad` mark.
Claude Code then shows them without a tool search. These three tool definitions use context in each session.
A later release can remove the marks if they do not increase use.

## Installer

The installer no longer replaces client settings that it cannot read or parse.
It reports the path, leaves the file unchanged and exits with status 1.
This covers the 14 clients that use the shared JSON writer.

## Verification

Before the changes to arguments, search and references, 41 new cases failed in GitHub Actions and 11 controls passed. All of them pass now.
One case runs eight server processes on one repository.
The ranking gate shows the same results with and without the changes.

Candidate verifiers check clean installs of 0.1.43 and upgrades from published 0.1.42.
Release gates also check source and package identity, PostgreSQL, native grammars, real language servers and macOS wheels.

## Limits

- A function with the same name as a local variable in that file is not reported as a value reference.
- Static analysis cannot find each dynamic use. Search the text before you delete a symbol.
- The search timing in the pull requests comes from one computer. It is not a latency guarantee.
- No hosted feature becomes enabled by default. Dependencies are unchanged.
