"""A search in a normal repository must not wait for an index build."""
import subprocess
import sys

import pytest
from attocode_intel._internal.integrations.context.trigram_index import TrigramIndex
from attocode_intel.gateway import OperationGateway

WORKER = '''
import asyncio, sys
from attocode_intel.gateway import OperationGateway

async def main():
    gateway = OperationGateway(sys.argv[1], profile="full", watch=False)
    try:
        result = await gateway.execute("fast_search", {"pattern": "parallelneedle"})
        print(result.content[0].text)
    finally:
        await gateway.close()

asyncio.run(main())
'''


@pytest.fixture(autouse=True)
def local_only(monkeypatch):
    monkeypatch.setenv('ATTOCODE_INTEL_PRECISION', 'off')
    monkeypatch.setenv('ATTOCODE_INTEL_RANKING_PROVIDER', 'off')
    monkeypatch.setenv('ATTOCODE_NL_EMBEDDING_MODE', 'none')


def write(root, files):
    for name, text in files.items():
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)


async def search(root, operation='fast_search', **args):
    gateway = OperationGateway(str(root), profile='full', watch=False)
    try:
        result = await gateway.execute(operation, args)
        assert not result.isError
        return result.content[0].text
    finally:
        await gateway.close()


def count_builds(monkeypatch):
    builds, real = [], TrigramIndex.build

    def build(self, *args, **kwargs):
        builds.append(self)
        return real(self, *args, **kwargs)

    monkeypatch.setattr(TrigramIndex, 'build', build)
    return builds


async def test_first_search_scans_files_without_a_build(tmp_path, monkeypatch, record_property):
    write(tmp_path, {'src/target.py': 'VALUE = "coldneedle"\n', 'node_modules/pkg/decoy.py': 'coldneedle\n',
                     '.private/decoy.py': 'coldneedle\n'})
    builds = count_builds(monkeypatch)
    text = await search(tmp_path, pattern='coldneedle')
    assert 'src/target.py:1:' in text and 'decoy.py' not in text
    record_property('builds', str(len(builds)))
    assert not builds, 'REGRESSION: the first search builds an index'
    assert not (tmp_path / '.attocode/index/trigrams.lookup').exists()


async def test_old_saved_index_is_not_rebuilt_in_a_search(tmp_path, monkeypatch, record_property):
    write(tmp_path, {'src/target.py': 'VALUE = "beforeneedle"\n'})
    index = TrigramIndex(index_dir=str(tmp_path / '.attocode/index'))
    index.build(str(tmp_path))
    index.close()
    write(tmp_path, {'src/target.py': 'VALUE = "afterneedle"\n'})
    builds = count_builds(monkeypatch)
    text = await search(tmp_path, pattern='afterneedle')
    assert 'src/target.py:1:' in text
    record_property('builds', str(len(builds)))
    assert not builds, 'REGRESSION: a search rebuilds an old index'


@pytest.mark.parametrize('operation', ['fast_search', 'regex_search', 'frecency_search'])
async def test_saved_index_with_a_subdirectory(tmp_path, record_property, operation):
    write(tmp_path, {'src/target.py': 'pathneedle\n', 'other/decoy.py': 'pathneedle\n'})
    index = TrigramIndex(index_dir=str(tmp_path / '.attocode/index'))
    index.build(str(tmp_path))
    index.close()
    text = await search(tmp_path, operation, pattern='pathneedle', path='src')
    assert 'decoy.py' not in text
    record_property('no_matches', str('No matches found' in text).lower())
    assert 'src/target.py' in text, 'REGRESSION: a search in a subdirectory loses its matches'


async def test_subdirectory_without_an_index(tmp_path, record_property):
    write(tmp_path, {'src/target.py': 'pathneedle\n', 'other/decoy.py': 'pathneedle\n'})
    text = await search(tmp_path, pattern='pathneedle', path='src')
    assert 'decoy.py' not in text
    record_property('no_matches', str('No matches found' in text).lower())
    assert 'src/target.py:1:' in text, 'REGRESSION: a search in a subdirectory loses its matches'


async def test_path_to_one_file(tmp_path, record_property):
    write(tmp_path, {'src/target.py': 'pathneedle\n', 'src/decoy.py': 'pathneedle\n'})
    text = await search(tmp_path, 'regex_search', pattern='absent|pathneedle', path='src/target.py')
    record_property('no_matches', str('No matches found' in text).lower())
    assert 'src/target.py:1:' in text, 'REGRESSION: a search in one file loses its matches'
    assert 'decoy.py' not in text


async def test_very_large_repository_still_builds_an_index(tmp_path, monkeypatch, inline_trigram_build):
    write(tmp_path, {'target.py': 'largeneedle\n'})
    builds = count_builds(monkeypatch)
    text = await search(tmp_path, pattern='largeneedle')
    assert 'target.py:1:' in text and len(builds) == 1


def test_eight_processes_search_one_repository(tmp_path):
    write(tmp_path, {f'src/file{i}.py': f'def helper_{i}(): return {i}\n' for i in range(300)})
    write(tmp_path, {'src/target.py': 'VALUE = "parallelneedle"\n'})
    workers = [subprocess.Popen([sys.executable, '-c', WORKER, str(tmp_path)], text=True,
                                stdout=subprocess.PIPE, stderr=subprocess.PIPE) for _ in range(8)]
    try:
        for worker in workers:
            output, errors = worker.communicate(timeout=120)
            assert worker.returncode == 0, errors
            assert 'src/target.py:1:' in output
    finally:
        for worker in workers:
            if worker.poll() is None:
                worker.kill()
                worker.wait()
