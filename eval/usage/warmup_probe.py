"""Measure tool calls that overlap the search warm-up. Diagnostic only, not for merge.

serve on|off ARGS...    start the server with or without the pause
run SCENARIO PROJECT    alternate both servers
"""
import asyncio, json, os, shutil, sys, tempfile, time
from pathlib import Path

ROUNDS, CALLS = 3, 6


def serve(variant):
    from attocode_intel._internal.integrations.context.semantic_search import SemanticSearchManager as M
    from attocode_intel.entrypoint import main

    original = M._warm_candidate_indexes

    def timed(self):
        start = time.monotonic()
        original(self)
        print(json.dumps({"warm": time.monotonic() - start, "stages": self._warmup_seconds, "stage": self._warmup_stage}), file=sys.stderr, flush=True)

    M._warm_candidate_indexes = timed
    if variant == "off":
        from attocode_intel._internal.integrations.context import semantic_search
        semantic_search._WARMUP_PAUSE = 0
    sys.argv = ["attocode-code-intel", *sys.argv[3:]]
    main()


async def one(variant, project, scenario):
    from mcp import ClientSession, StdioServerParameters
    from mcp.client.stdio import stdio_client

    if scenario != "restart":
        shutil.rmtree(project / ".attocode", ignore_errors=True)
    params = StdioServerParameters(command=sys.executable, args=[__file__, "serve", variant, "--profile", "daily", "--project", str(project), "--no-watch"], env=dict(os.environ), cwd=str(project))
    took = []
    with tempfile.TemporaryFile("w+") as log:
        async with stdio_client(params, errlog=log) as (r, w), ClientSession(r, w) as s:
            await s.initialize()
            begin = time.monotonic()
            if scenario == "inspect":
                x = await s.call_tool("inspect_symbol", {"symbol_name": "ModelAdmin"})
                assert not x.isError, x
                took.append(round(time.monotonic() - begin, 2))
                await asyncio.sleep(0.5)
            for _ in range(CALLS):
                t = time.monotonic()
                x = await s.call_tool("fast_search", {"pattern": "class ModelAdmin"})
                assert not x.isError and "ModelAdmin" in x.content[0].text, x
                took.append(round(time.monotonic() - t, 2))
                await asyncio.sleep(0.5)
            warm = None
            while warm is None and time.monotonic() - begin < 90:
                log.seek(0)
                warm = next((json.loads(line) for line in log if line.startswith('{"warm"')), None)
                await asyncio.sleep(0.2)
            ready = round(time.monotonic() - begin, 1)
    return {"calls": took, "ready_after": ready, "warm": warm}


async def run(scenario, project):
    if scenario == "restart":
        await one("on", project, "cold")
    for number in range(ROUNDS):
        for name in ("off", "on"):
            print(f"pause={name}", number, json.dumps(await asyncio.wait_for(one(name, project, scenario), 150)), flush=True)


if __name__ == "__main__":
    if sys.argv[1] == "serve":
        serve(sys.argv[2])
    else:
        asyncio.run(run(sys.argv[2], Path(sys.argv[3]).resolve()))
