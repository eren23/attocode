# Attocode Intelligence 0.1.45

Version 0.1.45 corrects answers that were empty or incomplete.

## Upgrade

Install the CLI and local stdio server:

```sh
uv tool install --python 3.12 'attocode-code-intel==0.1.45'
attocode-code-intel --version
```

Keep service extras when you upgrade a service deployment:

```sh
pip install --upgrade 'attocode-code-intel[service]==0.1.45'
```

Reconnect each MCP host after you update its package.
A CLI version does not identify an existing server process.

## Why this version exists

An audit compared 52 answers from real agent sessions with the code.
All 54 checked references and all 89 checked files were correct.
But 11 of the 52 answers could mislead an agent, mostly because rows were missing and the answer did not say so.

## Files that depend on a change

- Python: `impact_analysis` finds a module next to the importing file, or in a folder above it. An example is `import formula_adapter` in a script folder.
- Python: `from package import module` connects to the module, not only to the package.
- Go: `impact_analysis` lists files of the same package that use a name from the changed file.
- If no dependent is known, `possible_dependents` lists files with an unresolved import of that name.

## Answers without rows

- If a full name such as `OperationGateway.catalog` has no reference, the answer uses the short name. `matched_name` and `reference_caveat` say so.
- If no reference exists, `text_matches` has the lines with the name. These lines are not checked.
- `inspect_symbol` shows `defined_in` when the definition is in another place. It also says when a file is not in the index.

## Order and limits

- References in production code come before references in tests.
- `suggest_tests` puts the test named for the changed file directly after the tests that use the selected symbol. It also finds Go tests of the same package.
- A low `max_tokens` value no longer removes every test or every dependent file. The server doubles the limit, up to 2,000 tokens.

## Worktrees

If the repository has other worktrees and the call has no `workspace`, one line names the folder that the answer describes.

## Server instructions

The instructions now say that the tools are optional, and when they help.
Text search and file reads are enough for most code questions.

## Verification

Before the changes, 23 new cases failed in GitHub Actions and two control cases passed. All 25 pass now.
Candidate verifiers check clean installs of 0.1.45 and upgrades from published 0.1.44.

## Limits

- 0 references do not prove that a symbol is unused.
- References by short name can belong to another symbol with the same name.
- `text_matches` needs a repository of up to 20,000 files.
- The first start after the upgrade builds the saved dependency data again.
- Dependencies, defaults and tool arguments are unchanged.
