"""The background index jobs must not compete with a running tool call."""
import asyncio
import threading
import time

import pytest
from attocode_intel._internal.integrations.context import ast_service, hydration
from attocode_intel._internal.integrations.context.semantic_search import SemanticSearchManager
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


def progress(seen):
    """Count the files that a background job reads during half a second."""
    first = len(seen)
    time.sleep(0.5)
    return len(seen) - first


def during_a_search(monkeypatch, action):
    monkeypatch.setattr(search_tools, '_small_enough_to_scan', lambda project_dir: action() or True)


async def finished(gateway):
    manager = next(iter(gateway._stores.values()))['service']._semantic_search
    return await asyncio.to_thread(manager.wait_for_body_index, 20)


async def test_warmup_pauses_during_a_call(tmp_path, monkeypatch, warmed, record_property):
    gateway = await start(tmp_path, warmed)
    counts = []
    try:
        during_a_search(monkeypatch, lambda: counts.append(progress(warmed)))
        await gateway.execute('fast_search', {'pattern': 'warmneedle'})
        # The file that the warm-up reads when the call starts can still finish.
        record_property('progressed', str(counts[0] > 1).lower())
        assert counts[0] <= 1, 'REGRESSION: the warm-up competes with a running call'
        assert await finished(gateway)
        assert len(set(warmed)) == FILES
    finally:
        await gateway.close()


@pytest.fixture
def hydrated(warmed, monkeypatch):
    """The files that the symbol index job has read. The job starts at the first `release.set()`."""
    seen, release = [], threading.Event()
    parse = ast_service.ASTService.ensure_file_parsed

    def slow(self, path):
        if threading.current_thread().name == 'ast-hydration':
            release.wait(20)
            seen.append(path)
            time.sleep(0.01)
        return parse(self, path)

    monkeypatch.setattr(ast_service, 'skeleton_budget', lambda tier, total: 5)
    monkeypatch.setattr(ast_service.ASTService, 'ensure_file_parsed', slow)
    yield seen, release
    release.set()


async def test_symbol_index_pauses_during_a_call(tmp_path, monkeypatch, hydrated, record_property):
    seen, release = hydrated
    gateway = OperationGateway(str(tmp_path), profile='full', watch=False)
    counts = []
    try:
        await gateway.execute('search_symbols', {'name': 'function_1'})
        during_a_search(monkeypatch, lambda: (release.set(), counts.append(progress(seen))))
        await gateway.execute('fast_search', {'pattern': 'warmneedle'})
        record_property('progressed', str(counts[0] > 1).lower())
        assert counts[0] <= 1, 'REGRESSION: the symbol index job competes with a running call'
        index = next(iter(gateway._stores.values()))['service']._ast_service
        deadline = time.monotonic() + 20
        while index._hydration_state.phase != 'ready' and time.monotonic() < deadline:
            await asyncio.sleep(0.05)
        assert index._hydration_state.phase == 'ready'
    finally:
        release.set()
        await gateway.close()


async def test_an_edit_stops_a_paused_symbol_index(tmp_path, monkeypatch, hydrated):
    monkeypatch.setattr(hydration, 'PAUSE_LIMIT', 60, raising=False)
    seen, release = hydrated
    gateway = OperationGateway(str(tmp_path), profile='full', watch=False)
    try:
        await gateway.execute('search_symbols', {'name': 'function_1'})
        release.set()
        deadline = time.monotonic() + 20
        while not seen and time.monotonic() < deadline:
            await asyncio.sleep(0.005)
        (tmp_path / 'module_0.py').write_text('def edited_function():\n    return 1\n')
        started = time.monotonic()
        result = await gateway.execute('search_symbols', {'name': 'edited_function'})
        assert 'module_0.py' in result.content[0].text
        assert time.monotonic() - started < 4  # stop_hydration gives up after 5 seconds.
    finally:
        await gateway.close()


async def test_an_edit_does_not_wait_for_a_paused_lock_holder(tmp_path, monkeypatch, warmed):
    monkeypatch.setattr(hydration, 'PAUSE_LIMIT', 60, raising=False)
    written, writing, document = [], threading.Event(), SemanticSearchManager._body_document

    def slow(*args, **kwargs):
        result = document(*args, **kwargs)
        time.sleep(0.01)
        written.append(args[0])
        writing.set()
        return result

    monkeypatch.setattr(SemanticSearchManager, '_body_document', staticmethod(slow))
    gateway = await start(tmp_path, warmed)
    try:
        assert await asyncio.to_thread(writing.wait, 20)
        assert len(written) < FILES // 2  # The warm-up holds the lock now.
        (tmp_path / 'module_0.py').write_text('VALUE = "editedneedle"\n')
        result = await asyncio.wait_for(gateway.execute('fast_search', {'pattern': 'editedneedle'}), 12)
        assert 'module_0.py' in result.content[0].text
    finally:
        await gateway.close()


async def test_search_that_needs_the_index_resumes_the_warmup(tmp_path, monkeypatch, warmed):
    monkeypatch.setattr(hydration, 'PAUSE_LIMIT', 60, raising=False)
    gateway = await start(tmp_path, warmed)
    try:
        result = await asyncio.wait_for(gateway.execute('semantic_search', {'query': 'function_7'}), 12)
        assert 'module_7.py' in result.content[0].text
    finally:
        await gateway.close()


async def test_long_call_does_not_hold_the_warmup(tmp_path, monkeypatch, warmed):
    monkeypatch.setattr(hydration, 'PAUSE_LIMIT', 0.2, raising=False)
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
