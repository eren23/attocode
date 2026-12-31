"""Stress the server while its background index jobs run. Diagnostic only, not for merge.

    pause_stress.py random PROJECT SEED    random calls, edits and cancelled calls
    pause_stress.py pair PROJECT           two servers on one project
    pause_stress.py same PROJECT           equal answers with and without the pause
"""
import asyncio, json, os, random, re, shutil, sys, tempfile, time
from contextlib import asynccontextmanager
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

SOURCE = re.compile(r"\b(?:class|def|function|func|fn|interface|struct|type)\s+([A-Za-z_]\w{5,})")
SLOWEST = 90  # A search can wait 15 s for its index, and precision and a lock can add to that.


def serve():
    from attocode_intel._internal.integrations.context import hydration
    from attocode_intel.entrypoint import main

    if os.environ.get("NO_PAUSE"):
        hydration.PAUSE_LIMIT = 0
    sys.argv = ["attocode-code-intel", *sys.argv[2:]]
    main()


@asynccontextmanager
async def server(project, **env):
    args = [__file__, "serve", "--profile", "daily", "--project", str(project)]
    with tempfile.TemporaryFile("w+") as log:
        try:
            async with stdio_client(StdioServerParameters(command=sys.executable, args=args, env={**os.environ, **env}, cwd=str(project)), errlog=log) as (r, w), ClientSession(r, w) as s:
                await s.initialize()
                yield s
        finally:
            log.seek(0)
            bad = [line for line in log if "Traceback" in line or "did not stop" in line or "crashed" in line]
            print("stderr problems:", len(bad), bad[:3], flush=True)
            assert not bad


def sample(project, seed):
    rng = random.Random(seed)
    files = [p for p in project.rglob("*") if p.suffix in {".py", ".ts", ".tsx", ".go", ".rs", ".java"} and ".attocode" not in p.parts and p.is_file()]
    files.sort()
    found = []
    while len(found) < 40:
        path = rng.choice(files)
        if names := SOURCE.findall(path.read_text(errors="replace")):
            found.append((path, rng.choice(names)))
    return rng, found


def request(rng, found, project):
    path, name = rng.choice(found)
    rel = str(path.relative_to(project))
    return rng.choice([
        ("fast_search", {"pattern": name}), ("fast_search", {"pattern": name, "path": str(Path(rel).parent)}),
        ("inspect_symbol", {"symbol_name": name, "file_path": rel}), ("search_symbols", {"name": name}),
        ("semantic_search", {"query": name}), ("impact_analysis", {"changed_files": [rel]}),
        ("suggest_tests", {"files": [rel]}), ("dependencies", {"path": rel}),
    ])


async def timed(s, name, args):
    start = time.monotonic()
    result = await asyncio.wait_for(s.call_tool(name, args), SLOWEST)
    text = "\n".join(getattr(c, "text", "") for c in result.content)
    return time.monotonic() - start, result.isError, text


async def randomly(project, seed):
    shutil.rmtree(project / ".attocode", ignore_errors=True)
    rng, found = sample(project, seed)
    slow, errors, edits, cancelled, count = [], [], 0, 0, 0
    async with server(project) as s:
        end = time.monotonic() + 75
        while time.monotonic() < end:
            action = rng.random()
            if action < 0.15:
                edits += 1
                name = f"stress_marker_{seed}_{edits}"
                target = project / f"stress_{seed}_{edits % 3}.py"
                target.write_text(f"def {name}():\n    return {edits}\n")
                took, failed, text = await timed(s, "fast_search", {"pattern": name})
                assert target.name in text, f"the edit is not visible: {text[:300]}"
                took2, failed2, text = await timed(s, "search_symbols", {"name": name})
                assert target.name in text, f"the new symbol is not visible: {text[:300]}"
                slow += [(took, "edit"), (took2, "edit symbol")]
                errors += [text[:200]] * (failed or failed2)
            elif action < 0.25:
                cancelled += 1
                name, args = request(rng, found, project)
                task = asyncio.create_task(s.call_tool(name, args))
                await asyncio.sleep(rng.random())
                task.cancel()
                await asyncio.gather(task, return_exceptions=True)
            else:
                name, args = request(rng, found, project)
                took, failed, text = await timed(s, name, args)
                slow.append((took, name))
                if failed:
                    errors.append(f"{name} {text[:200]}")
            count += 1
            await asyncio.sleep(rng.random() * 0.4)
        took, failed, text = await timed(s, "semantic_search", {"query": found[0][1]})
        assert not failed and "warming" not in text[:200], text[:300]
    slow.sort(reverse=True)
    print(json.dumps({"seed": seed, "actions": count, "edits": edits, "cancelled": cancelled, "errors": errors[:5], "error_count": len(errors),
                      "median": round(slow[len(slow) // 2][0], 2), "slowest": [(round(t, 1), n) for t, n in slow[:6]]}), flush=True)
    assert not errors


async def pair(project):
    shutil.rmtree(project / ".attocode", ignore_errors=True)
    rng, found = sample(project, 7)

    async def client(number):
        mine, slow = random.Random(number), []
        async with server(project) as s:
            end = time.monotonic() + 60
            while time.monotonic() < end:
                name, args = request(mine, found, project)
                took, failed, text = await timed(s, name, args)
                assert not failed, (name, text[:300])
                slow.append((round(took, 1), name))
        print("server", number, "calls", len(slow), "slowest", sorted(slow, reverse=True)[:5], flush=True)

    await asyncio.gather(client(1), client(2))


async def answers(project, requests, **env):
    shutil.rmtree(project / ".attocode", ignore_errors=True)
    out = []
    async with server(project, ATTOCODE_INTEL_PRECISION="off", **env) as s:
        for name, args in requests[:8]:  # Overlap the calls with the jobs.
            await timed(s, name, args)
        deadline = time.monotonic() + 120
        while time.monotonic() < deadline:
            _, _, text = await timed(s, "impact_analysis", {"changed_files": ["README.md"]})
            _, _, search = await timed(s, "semantic_search", {"query": "configuration loader"})
            if '"phase":"ready"' in text.replace(" ", "") and '"status":"ready"' in search.replace(" ", ""):
                break
            await asyncio.sleep(1)
        else:
            raise AssertionError("the indexes are not ready after 120 s")
        for name, args in requests:
            _, failed, text = await timed(s, name, args)
            assert not failed, (name, text[:300])
            out.append(re.sub(r'"(?:warmup_seconds|\w+_seconds|warmup_reused_asts|elapsed_ms)": ?[0-9.]+', "", text))
    return out


async def same(project):
    rng, found = sample(project, 11)
    requests = [request(rng, found, project) for _ in range(60)]
    first = await answers(project, requests, NO_PAUSE="1")
    second = await answers(project, requests, NO_PAUSE=os.environ["SECOND"])
    different = 0
    for r, a, b in zip(requests, first, second, strict=True):
        if a != b:
            different += 1
            at = next((i for i, (x, y) in enumerate(zip(a, b)) if x != y), min(len(a), len(b)))
            same_set = sorted(re.findall(r"\w+", a)) == sorted(re.findall(r"\w+", b))
            print("DIFF", r, "same words, other order:", same_set, "\nDIFF OFF", a[max(0, at - 90):at + 160].replace("\n", " "), "\nDIFF NEW", b[max(0, at - 90):at + 160].replace("\n", " "), flush=True)
    print("compared", len(requests), "different", different, flush=True)


async def edit(project, first, delay):
    """Edit a file at a fixed time after the first call. Compare three servers."""
    versions = {"off": {"NO_PAUSE": "1"}, "main": {}, "early": {"CANDIDATE": "1"}}
    marker = "stress_marker_edit"
    target = project / "stress_edit.py"
    for number in range(2):
        for name, env in versions.items():
            shutil.rmtree(project / ".attocode", ignore_errors=True)
            target.unlink(missing_ok=True)
            trace = Path(tempfile.mkdtemp()) / "trace"
            async with server(project, ATTOCODE_INTEL_TRACE=str(trace), **env) as s:
                begin = time.monotonic()
                await timed(s, *(("fast_search", {"pattern": marker}) if first == "search" else ("inspect_symbol", {"symbol_name": "Config"})))
                opened = time.monotonic() - begin
                await asyncio.sleep(delay)
                target.write_text(f"def {marker}():\n    return 1\n")
                took, _, text = await timed(s, "fast_search", {"pattern": marker})
                assert target.name in text
                took2, _, text = await timed(s, "search_symbols", {"name": marker})
                assert target.name in text
                while True:
                    _, _, text = await timed(s, "semantic_search", {"query": marker})
                    if '"status":"ready"' in text.replace(" ", "") or time.monotonic() - begin > 120:
                        break
                    await asyncio.sleep(0.5)
                ready = time.monotonic() - begin
                assert target.name in text, text[:300]
            rows = [json.loads(line) for line in trace.read_text().splitlines()]
            detail = {k: round(v / 1000, 1) for k, v in rows[1]["timings_ms"].items() if v > 300}
            print("EDIT", name, number, json.dumps({"first": round(opened, 1), "search_after_edit": round(took, 1), "symbol_after_edit": round(took2, 1), "ready": round(ready, 1), "detail": detail}), flush=True)


if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "serve":
        serve()
    else:
        root = Path(sys.argv[2]).resolve()
        asyncio.run({"random": lambda: randomly(root, int(sys.argv[3])), "pair": lambda: pair(root), "same": lambda: same(root), "edit": lambda: edit(root, sys.argv[3], float(sys.argv[4]))}[mode]())
