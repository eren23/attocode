"""An answer without rows says what is known instead. Rows that matter most survive a cut."""
import json

import pytest
from test_agent_arguments import call, local_only  # noqa: F401
from test_missing_references import references, run, write

EMPTY = 'REGRESSION: an empty answer hides what the server can find'
CUT = 'REGRESSION: a short answer leaves out the rows that matter'
CHECKOUT = 'REGRESSION: the answer does not say which checkout it describes'
GATEWAY = {
    'gateway.py': 'class OperationGateway:\n    def catalog(self):\n        return []\n',
    'app.py': 'def show(gateway):\n    return gateway.catalog()\n',
}
GO = {
    'go.mod': 'module example.org/app\n\ngo 1.23\n',
    'pkg/handler.go': 'package pkg\n\nfunc Serve() int { return answer() }\n\nfunc answer() int { return 1 }\n',
}


async def test_callers_of_a_full_method_name(tmp_path, record_property):
    write(tmp_path, GATEWAY)
    data = await run(tmp_path, 'cross_references', symbol_name='OperationGateway.catalog')
    found = {(row['file_path'], row['line']) for row in data['references']}
    record_property('found', str(('app.py', 2) in found).lower())
    assert ('app.py', 2) in found, EMPTY
    assert data['matched_name'] == 'catalog' and 'catalog' in data['reference_caveat']


async def test_call_graph_of_a_full_method_name(tmp_path, record_property):
    write(tmp_path, GATEWAY)
    data = await run(tmp_path, 'call_graph', symbol='OperationGateway.catalog', direction='callers')
    record_property('found', str('show' in data['edges']).lower())
    assert 'show' in data['edges'], EMPTY
    assert data['matched_name'] == 'catalog'


async def test_unknown_symbol_shows_text_matches(tmp_path, record_property):
    write(tmp_path, {'settings.py': 'import os\nLIMIT = os.environ["RETRY_LIMIT_KEY"]\n', 'README.md': 'Set RETRY_LIMIT_KEY.\n'})
    data = await run(tmp_path, 'inspect_symbol', symbol_name='RETRY_LIMIT_KEY')
    assert data['status'] == 'not_found'
    rows = [(row['file_path'], row['line']) for row in data.get('text_matches', [])]
    record_property('found', str(bool(rows)).lower())
    assert rows == [('settings.py', 2), ('README.md', 1)], EMPTY
    assert 'not checked' in data['note']


async def test_wrong_file_shows_the_real_definition(tmp_path, record_property):
    write(tmp_path, GATEWAY)
    data = await run(tmp_path, 'inspect_symbol', symbol_name='catalog', file_path='app.py')
    assert data['status'] == 'not_found'
    files = [row['file_path'] for row in data.get('defined_in', [])]
    record_property('found', str(bool(files)).lower())
    assert files == ['gateway.py'], EMPTY


async def test_file_outside_the_index_is_named(tmp_path, record_property):
    write(tmp_path, {**GATEWAY, '.gitignore': 'scratch/\n', 'scratch/tool.py': 'def scratch_only(): return 1\n'})
    data = await run(tmp_path, 'inspect_symbol', symbol_name='scratch_only', file_path='scratch/tool.py')
    assert data['status'] == 'not_found'
    record_property('explained', str('not in the index' in data.get('note', '')).lower())
    assert 'not in the index' in data.get('note', ''), EMPTY


async def test_symbol_without_references_shows_text_matches(tmp_path, record_property):
    write(tmp_path, {'helper.py': 'def run_report(): return 1\n', 'jobs.yaml': 'jobs:\n  nightly: run_report\n'})
    data, rows = await references(tmp_path, 'run_report', 'helper.py')
    assert not rows
    found = [(row['file_path'], row['line']) for row in data.get('text_matches', [])]
    record_property('found', str(bool(found)).lower())
    assert found == [('jobs.yaml', 2)], EMPTY


async def test_production_callers_come_before_tests(tmp_path, record_property):
    write(tmp_path, {
        'lib/send.ts': 'export function sendMessage() { return 1; }\n',
        **{f'__tests__/case{n:02}.ts': "import { sendMessage } from '../lib/send';\nsendMessage();\n" for n in range(9)},
        'worker/zeta.ts': "import { sendMessage } from '../lib/send';\nsendMessage();\n",
    })
    data, rows = await references(tmp_path, 'sendMessage', 'lib/send.ts')
    assert data['total_references'] > len(rows)
    record_property('shown', str(('worker/zeta.ts', 2) in rows).lower())
    assert ('worker/zeta.ts', 2) in rows, CUT


async def test_go_test_named_after_its_file_is_first(tmp_path, record_property):
    write(tmp_path, {
        **GO, 'pkg/handler_test.go': 'package pkg\n\nimport "testing"\n\nfunc TestPing(t *testing.T) {}\n',
        'other/route_test.go': 'package other\n\nimport (\n\t"testing"\n\n\t"example.org/app/pkg"\n)\n\nfunc TestServe(t *testing.T) { pkg.Serve() }\n',
    })
    data = await run(tmp_path, 'suggest_tests', files=['pkg/handler.go'], task_hint='serve the route')
    first = data['candidates'][0]['file_path']
    record_property('first', first)
    assert first == 'pkg/handler_test.go', CUT


async def test_go_test_of_the_same_package_is_suggested(tmp_path, record_property):
    write(tmp_path, {**GO, 'pkg/flow_test.go': 'package pkg\n\nimport "testing"\n\nfunc TestFlow(t *testing.T) { answer() }\n'})
    data = await run(tmp_path, 'suggest_tests', files=['pkg/handler.go'])
    files = [row['file_path'] for row in data['candidates']]
    record_property('found', str('pkg/flow_test.go' in files).lower())
    assert 'pkg/flow_test.go' in files, EMPTY


async def test_low_token_limit_keeps_a_test(tmp_path, record_property):
    write(tmp_path, {'helper.py': 'def helper(): return 1\n', **{
        f'tests/test_case_with_a_long_name_{n:02}.py': 'from helper import helper\n\n\ndef test_it(): assert helper()\n' for n in range(3)}})
    empty = []
    for limit in range(125, 400, 25):  # One of these limits holds the metadata, but not the last row.
        result = await call('suggest_tests', {'files': ['helper.py'], 'max_tokens': limit}, tmp_path)
        if not json.loads(result.content[0].text)['data']['candidates']:
            empty.append(limit)
    record_property('kept', str(not empty).lower())
    assert not empty, CUT


@pytest.mark.parametrize('linked', [False, True], ids=['main-checkout', 'linked-worktree'])
async def test_answer_names_its_checkout(tmp_path, record_property, linked):
    write(tmp_path, {'repo/.git/worktrees/fix/HEAD': 'x\n', 'fix/.git': f'gitdir: {tmp_path}/repo/.git/worktrees/fix\n',
                     'repo/helper.py': 'def helper(): return 1\n', 'fix/helper.py': 'def helper(): return 2\n'})
    root = (tmp_path / ('fix' if linked else 'repo')).resolve()
    result = await call('inspect_symbol', {'symbol_name': 'helper'}, root)
    text = '\n'.join(block.text for block in result.content)
    note = f'This answer describes {root}.' in text and 'pass workspace=' in text
    record_property('named', str(note).lower())
    assert note, CHECKOUT
    chosen = await call('inspect_symbol', {'symbol_name': 'helper', 'workspace': str(root)})
    assert 'This answer describes' not in '\n'.join(block.text for block in chosen.content)


async def test_full_answers_stay_short(tmp_path):
    write(tmp_path, {'helper.py': 'def helper(): return 1\n', 'caller.py': 'from helper import helper\nhelper()\n'})
    data, rows = await references(tmp_path, 'helper', 'helper.py')
    assert ('caller.py', 2) in rows and 'text_matches' not in data
    data = await run(tmp_path, 'cross_references', symbol_name='helper')
    assert data['references'] and 'matched_name' not in data
    result = await call('inspect_symbol', {'symbol_name': 'helper'}, tmp_path)
    assert len(result.content) == 1
