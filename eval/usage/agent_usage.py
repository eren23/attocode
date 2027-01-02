"""Count how coding agents use the code-intel tools, from the logs on this computer.

The report has counts and project folder names only. It never prints log content.
It needs only the standard library. Python 3.14 also reads the compressed Codex logs.

    python3 eval/usage/agent_usage.py --since 2026-12-17
    python3 eval/usage/agent_usage.py --check
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from datetime import UTC, datetime, timedelta
from functools import lru_cache
from pathlib import Path

try:
    from compression import zstd
except ImportError:
    zstd = None

SERVER = "attocode"
MANY_SEARCHES = 5
SLOW_MS = 10_000
BAD_ARGUMENTS = re.compile(r"validation error|additional propert|required propert|max_tokens|budget", re.I)
SHELL_SEARCH = re.compile(r"(?:^|[\s|;&(])(?:rg|u?grep|find|fd)\s")
LOGS = {
    "codex": (".codex/sessions", "*.jsonl*"),
    "claude": (".claude/projects", "*.jsonl"),
    "antigravity": (".gemini/antigravity-cli/brain", "transcript_full.jsonl"),
    "cursor": (".cursor/projects", "agent-transcripts/**/*.jsonl"),
}


def rows(path: Path, *markers: bytes, head: int | None = None):
    """Yield the JSON rows that have a marker. Other rows are not parsed, because logs can have 100 MB."""
    if path.suffix == ".zst" and zstd is None:
        return
    with (zstd.open(path, "rb") if path.suffix == ".zst" else path.open("rb")) as lines:
        for line in lines:
            start = line[:head]
            if any(marker in start for marker in markers):
                try:
                    row = json.loads(line)
                except ValueError:
                    continue
                if isinstance(row, dict):
                    yield row


def milliseconds(start: str, end: str) -> int:
    if not start or not end:  # Some rows have no time. They must not hide the rest of the log.
        return 0
    return int((datetime.fromisoformat(end) - datetime.fromisoformat(start)).total_seconds() * 1000)


def event(day, kind, text="", failed=False, ms=0):
    failure = ("arguments" if BAD_ARGUMENTS.search(text) else "other") if failed else ""
    return {"day": day[:10], "kind": kind, "failure": failure, "ms": ms}


def text_of(result) -> str:
    content = result.get("content") if isinstance(result, dict) else result
    if isinstance(content, list):
        return "\n".join(str(item.get("text", "")) for item in content if isinstance(item, dict))
    return str(content or "")


def codex_call(item, payload, day):
    call = item.get("invocation") or item
    if SERVER not in str(call.get("server")):
        return None
    result = item.get("result") or {}
    error = item.get("error") or result.get("Err")
    result = result.get("Ok") or result
    duration = item.get("duration") or {}
    ms = ((payload.get("completed_at_ms") or 0) - (payload.get("started_at_ms") or 0)
          or duration.get("secs", 0) * 1000 + duration.get("nanos", 0) // 1_000_000)
    failed = bool(error or item.get("status") == "failed" or result.get("isError") or result.get("is_error"))
    return event(day, "call", str(error or text_of(result)), failed, ms)


def read_codex(path: Path):
    session = {"cwd": "", "job": False, "events": {}}
    headless = read_only = False
    for row in rows(path, b'"session_meta"', b'"turn_context"', b'"item_completed"', b'"mcp_tool_call_end"',
                    b'"exec_command_end"', b'"patch_apply_end"', head=260):
        payload, day = row.get("payload") or {}, row.get("timestamp") or ""
        if row.get("type") == "session_meta" and not session["cwd"]:
            session["cwd"] = payload.get("cwd") or ""
            headless = payload.get("originator") in {"codex_exec", "Claude Code"}
        elif row.get("type") == "turn_context":
            policy = payload.get("sandbox_policy")
            read_only = (policy.get("type") if isinstance(policy, dict) else policy) == "read-only"
        item = payload.get("item") or payload
        kind, found = item.get("type"), None
        if kind in {"McpToolCall", "mcp_tool_call_end"}:
            found = codex_call(item, payload, day)
        elif kind in {"CommandExecution", "exec_command_end"}:
            commands = {command.get("type") for command in item.get("parsed_cmd") or []}
            found = event(day, "search" if "search" in commands else "command")
        if found:
            session["events"][item.get("id") or item.get("call_id")] = found
    session["job"] = headless and read_only
    return session


def read_claude(path: Path):
    session = {"cwd": "", "job": False, "events": {}}
    started = {}
    for row in rows(path, b'"tool_use"', b'"tool_result"'):
        session["cwd"] = session["cwd"] or row.get("cwd") or ""
        content, time = (row.get("message") or {}).get("content"), row.get("timestamp") or ""
        for block in content if isinstance(content, list) else ():
            if not isinstance(block, dict):
                continue
            if block.get("type") == "tool_use":
                name, command = block.get("name", ""), str((block.get("input") or {}).get("command", ""))
                kind = ("call" if name.startswith("mcp__") and SERVER in name else
                        "search" if name in {"Grep", "Glob"} or name == "Bash" and SHELL_SEARCH.search(command)
                        else "command")
                session["events"][block.get("id")] = event(time, kind)
                started[block.get("id")] = time
            elif block.get("type") == "tool_result" and block.get("tool_use_id") in started:
                key = block["tool_use_id"]
                session["events"][key] = event(started[key], session["events"][key]["kind"], text_of(block),
                                               bool(block.get("is_error")), milliseconds(started[key], time))
    return session


def read_antigravity(path: Path):
    session = {"cwd": "", "job": False, "events": {}}
    waiting = []
    for number, row in enumerate(rows(path, b'"tool_calls"', b'"GENERIC"')):
        for index, call in enumerate(row.get("tool_calls") or ()):
            text = json.dumps(call)
            if not session["cwd"]:
                # These logs have no working folder. Use the first path that is not a tool description.
                session["cwd"] = next((item for item in re.findall(r"/(?:Users|home)/[\w./-]+", text)
                                       if "/.gemini/" not in item), "")
            # Agents also read the tool descriptions as files. That is no call.
            kind = ("call" if SERVER in text and "mcp" in str(call.get("name")) else
                    "search" if re.search("search|grep|find", str(call.get("name"))) else "command")
            waiting = waiting if index else []
            if kind == "call":
                waiting.append((path.parts[-4], number, index))
            session["events"][path.parts[-4], number, index] = event(row.get("created_at") or "", kind)
        times = re.search(r"Created At: (\S+)\s+Completed At: (\S+)", str(row.get("content")))
        if row.get("type") == "GENERIC" and waiting and times:
            old, text = session["events"][waiting[0]], str(row["content"])
            session["events"][waiting.pop(0)] = event(
                old["day"], "call", text, "error" in text[times.end():times.end() + 200].lower(), milliseconds(*times.groups()))
    return session


def read_cursor(path: Path):
    session = {"cwd": path.relative_to(Path.home() / ".cursor/projects").parts[0].replace("-", "/"),
               "job": False, "events": {}}
    # Cursor rows have no time, so the time of the file applies to all of them.
    day = datetime.fromtimestamp(path.stat().st_mtime, UTC).isoformat()
    for number, row in enumerate(rows(path, b'"tool_use"')):
        for index, block in enumerate((row.get("message") or {}).get("content") or ()):
            if isinstance(block, dict) and block.get("type") == "tool_use":
                kind = ("call" if SERVER in json.dumps(block) and "mcp" in str(block.get("name")).lower() else
                        "search" if block.get("name") in {"Grep", "Glob", "SemanticSearch"} else "command")
                session["events"][str(path), number, index] = event(day, kind)
    return session


READERS = {"codex": read_codex, "claude": read_claude, "antigravity": read_antigravity, "cursor": read_cursor}


def read(job):
    agent, path = job
    try:
        return agent, READERS[agent](path)
    except (OSError, EOFError, ValueError):
        return agent, None  # An agent can move or compress a log while this script runs.


@lru_cache(maxsize=None)
def project(cwd: str) -> str:
    """Return the repository folder. A linked worktree counts as its repository."""
    if match := re.search(r"/\.codex/worktrees/[^/]+/([^/]+)|/([^/]+)/\.claude/worktrees/", cwd):
        return match[1] or match[2]
    for folder in (Path(cwd), *Path(cwd).parents):
        git = folder / ".git"
        if git.is_file():
            return Path(git.read_text().split(":", 1)[1].strip().split("/.git/")[0]).name
        if git.exists():
            return folder.name
    return Path(cwd).name or "unknown"


def summarize(sessions, since: str, exclude: set[str]):
    """Return counts for each (agent, project). Forked sessions repeat old calls, so each id counts once."""
    seen, table = set(), defaultdict(Counter)
    for agent, session in sessions:
        name = project(session["cwd"])
        events = [item for key, item in session["events"].items()
                  if item["day"] >= since and (agent, key) not in seen]
        seen.update((agent, key) for key in session["events"])
        if not events or name in exclude:
            continue
        calls = [item for item in events if item["kind"] == "call"]
        many = sum(item["kind"] == "search" for item in events) >= MANY_SEARCHES
        job = session["job"] and len(events) >= MANY_SEARCHES
        table[agent, name].update({
            "sessions": 1, "with tools": bool(calls), "5+ searches": many, "of them with tools": many and bool(calls),
            "calls": len(calls), "failed": sum(bool(item["failure"]) for item in calls),
            "bad arguments": sum(item["failure"] == "arguments" for item in calls),
            "10 s or more": sum(item["ms"] >= SLOW_MS for item in calls),
            "read-only jobs": job, "jobs with tools": job and bool(calls)})
    return table


COLUMNS = ("sessions", "with tools", "5+ searches", "of them with tools", "calls", "failed", "bad arguments",
           "10 s or more", "read-only jobs", "jobs with tools")


def report(table) -> str:
    totals = defaultdict(Counter)
    for (agent, _), counts in table.items():
        totals[agent, "ALL"].update(counts)
    lines = ["| agent | project | " + " | ".join(COLUMNS) + " |", "|---|---|" + "---:|" * len(COLUMNS)]
    order = sorted({**table, **totals}.items(),
                   key=lambda item: (item[0][0], item[0][1] != "ALL", -item[1]["sessions"], item[0][1]))
    lines += [f"| {agent} | {name} | " + " | ".join(str(int(counts[column])) for column in COLUMNS) + " |"
              for (agent, name), counts in order]
    return "\n".join(lines)


def log_files(since: str):
    start = datetime.fromisoformat(since).replace(tzinfo=UTC).timestamp()
    for agent, (folder, pattern) in LOGS.items():
        for path in (Path.home() / folder).rglob(pattern):
            try:
                if path.stat().st_mtime >= start:
                    yield agent, path
            except OSError:
                continue


def check() -> None:
    """Run the readers on small invented logs."""
    from tempfile import TemporaryDirectory

    def codex(kind, key, **item):
        return {"timestamp": "2026-12-20T10:00:00Z", "type": "event_msg", "payload": {
            "type": "item_completed", "started_at_ms": 0, "completed_at_ms": 12_000, "item": {"type": kind, "id": key, **item}}}

    def claude(role, **block):
        return {"cwd": "/x/app/.claude/worktrees/one", "timestamp": "2026-12-20T10:00:00Z",
                "message": {"role": role, "content": [block]}}

    logs = {"codex": [
        {"timestamp": "2026-12-20T10:00:00Z", "type": "session_meta",
         "payload": {"cwd": "/x/.codex/worktrees/1a/app", "originator": "codex_exec"}},
        {"timestamp": "2026-12-20T10:00:00Z", "type": "turn_context", "payload": {"sandbox_policy": {"type": "read-only"}}},
        codex("McpToolCall", "1", server="attocode-code-intel", status="failed", error="Input validation error: x"),
        codex("McpToolCall", "2", server="attocode-code-intel", status="completed", result={"content": []}),
        codex("McpToolCall", "3", server="other", status="completed"),
        *[codex("CommandExecution", f"s{n}", parsed_cmd=[{"type": "search"}]) for n in range(5)]],
        "claude": [claude("assistant", type="tool_use", id="1", name="mcp__attocode-code-intel__inspect_symbol", input={}),
                   claude("user", type="tool_result", tool_use_id="1", is_error=True, content="Multiple workspace roots"),
                   claude("assistant", type="tool_use", id="2", name="Bash", input={"command": "cd a && grep -n x y"}),
                   # A result without a time must not hide the session.
                   {**claude("user", type="tool_result", tool_use_id="2", content="x"), "timestamp": None}]}
    with TemporaryDirectory() as folder:
        sessions = []
        for agent, content in logs.items():
            path = Path(folder) / f"{agent}.jsonl"
            path.write_text("not json\n" + "\n".join(json.dumps(row, separators=(",", ":")) for row in content))
            sessions.append(read((agent, path)))
    # The second copy is a fork. It must not count again.
    table = summarize([*sessions, sessions[0]], "2026-12-01", set())
    assert list(table["codex", "app"][column] for column in COLUMNS) == [1, 1, 1, 1, 2, 1, 1, 2, 1, 1], table
    assert list(table["claude", "app"][column] for column in COLUMNS) == [1, 1, 0, 0, 1, 1, 0, 0, 0, 0], table
    assert not summarize(sessions, "2026-12-21", set()) and not summarize(sessions, "2026-12-01", {"app"})
    print("check passed")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--since", default=str((datetime.now(UTC) - timedelta(days=14)).date()), help="first UTC day (YYYY-MM-DD)")
    parser.add_argument("--exclude", default="attocode,first-principles-agent", help="project folders, comma-separated")
    parser.add_argument("--check", action="store_true", help="test the readers on invented logs")
    options = parser.parse_args()
    if options.check:
        return check()
    files = sorted(log_files(options.since), key=lambda job: job[1].name)
    if zstd is None and any(path.suffix == ".zst" for _, path in files):
        print("This Python cannot read .zst logs. Use Python 3.14 for all Codex sessions.", file=sys.stderr)
    with ProcessPoolExecutor(4) as pool:
        sessions = [(agent, session) for agent, session in pool.map(read, files, chunksize=4) if session]
    print(f"Logs since {options.since}: {len(sessions)} files, {len(files) - len(sessions)} not readable\n")
    print(report(summarize(sessions, options.since, set(options.exclude.split(",")))))


if __name__ == "__main__":
    main()
