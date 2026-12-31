"""The search warm-up must not compete with a running tool call."""
import asyncio
import time

import pytest
from attocode_intel._internal.integrations.context import semantic_search
from attocode_intel.gateway import OperationGateway
from attocode_intel.service import CodeIntelService
from attocode_intel.tools import search_tools

FILES = 120


@pytest.fixture
def warmed(tmp_path, monkeypatch):
    """The files that the warm-up has read. Each file takes 10 ms."""
    monkeypatch.setenv('ATTOCODE_INTEL_PRECISION', 'off')
    monkeypatch.setenv('ATTOCODE_INTEL_RANKING_PROVIDER', 'off')
    monkeypatch.setenv('ATTOCODE_NL_EMBEDDING_MODE', 'none')
    for number in range(FILES):
        (tmp_path / f'module_{number}.py').write_text(f'def function_{number}():\n    return "warmneedle"\n')
    seen = []

    def lookup(self, path, digest):
        seen.append(path)
        time.sleep(0.01)

    monkeypatch.setattr(CodeIntelService, '_cached_search_ast', lookup)
    return seen


async def start(root, warmed):
    """Return a gateway whose warm-up is between its first and its last file."""
    gateway = OperationGateway(str(root), profile='full', watch=False)
    await gateway.execute('fast_search', {'pattern': 'warmneedle'})
    deadline = time.monotonic() + 20
    while not warmed and time.monotonic() < deadline:
        await asyncio.sleep(0.005)
    assert 0 < len(warmed) < FILES // 2
    return gateway


def during_a_search(monkeypatch, action):
    monkeypatch.setattr(search_tools, '_small_enough_to_scan', lambda project_dir: action() or True)


async def finished(gateway):
    manager = next(iter(gateway._stores.values()))['service']._semantic_search
    return await asyncio.to_thread(manager.wait_for_body_index, 20)


async def test_warmup_pauses_during_a_call(tmp_path, monkeypatch, warmed, record_property):
    gateway = await start(tmp_path, warmed)
    counts = []

    def action():
        counts.append(len(warmed))
        time.sleep(0.5)
        counts.append(len(warmed))

    try:
        during_a_search(monkeypatch, action)
        await gateway.execute('fast_search', {'pattern': 'warmneedle'})
        # The file that the warm-up reads when the call starts can still finish.
        progressed = counts[1] - counts[0] > 1
        record_property('progressed', str(progressed).lower())
        assert not progressed, 'REGRESSION: the warm-up competes with a running call'
        assert await finished(gateway)
        assert len(set(warmed)) == FILES
    finally:
        await gateway.close()


async def test_search_that_needs_the_index_resumes_the_warmup(tmp_path, monkeypatch, warmed):
    monkeypatch.setattr(semantic_search, '_WARMUP_PAUSE', 60, raising=False)
    gateway = await start(tmp_path, warmed)
    try:
        result = await asyncio.wait_for(gateway.execute('semantic_search', {'query': 'function_7'}), 12)
        assert 'module_7.py' in result.content[0].text
    finally:
        await gateway.close()


async def test_long_call_does_not_hold_the_warmup(tmp_path, monkeypatch, warmed):
    monkeypatch.setattr(semantic_search, '_WARMUP_PAUSE', 0.2, raising=False)
    gateway = await start(tmp_path, warmed)
    grown = []

    def action():
        first, deadline = len(warmed), time.monotonic() + 10
        while len(warmed) < first + 5 and time.monotonic() < deadline:
            time.sleep(0.01)
        grown.append(len(warmed) - first)

    try:
        during_a_search(monkeypatch, action)
        await gateway.execute('fast_search', {'pattern': 'warmneedle'})
        assert grown[0] >= 5
        assert await finished(gateway)
    finally:
        await gateway.close()
