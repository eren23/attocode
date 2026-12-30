"""References that agents need: default exports, components, callbacks and path aliases."""
import json
import sys

import pytest
from attocode_intel._internal.integrations.lsp.client import BUILTIN_SERVERS, LanguageServerConfig
from attocode_intel.gateway import OperationGateway
from test_precision_protocol import SERVER

MISSING = 'REGRESSION: a real reference is missing'
COMPONENT = 'export default function WorldEditor() { return null; }\n'


@pytest.fixture(autouse=True)
def syntax_only(monkeypatch):
    monkeypatch.setenv('ATTOCODE_INTEL_PRECISION', 'off')
    monkeypatch.setenv('ATTOCODE_INTEL_RANKING_PROVIDER', 'off')
    monkeypatch.setenv('ATTOCODE_NL_EMBEDDING_MODE', 'none')


def write(root, files):
    for name, text in files.items():
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)


async def run(root, name, **arguments):
    gateway = OperationGateway(str(root), 'daily', watch=False)
    try:
        result = await gateway.execute(name, arguments)
        assert not result.isError
        return result.structuredContent['data']
    finally:
        await gateway.close()


async def references(root, symbol, path):
    data = await run(root, 'inspect_symbol', symbol_name=symbol, file_path=path)
    return data, {(row['file_path'], row['line']) for row in data['references']}


@pytest.mark.parametrize(('parent', 'child'), [
    ({}, {'paths': {'@/*': ['./*']}}),
    ({}, {'baseUrl': '.', 'paths': {'@/*': ['./*']}}),
    ({'paths': {'@/*': ['apps/web/*']}}, {}),
    ({'baseUrl': '.'}, {'paths': {'@/*': ['apps/web/*']}}),
], ids=['child-paths', 'child-base', 'parent-paths', 'parent-base'])
async def test_path_alias_in_an_extended_config(tmp_path, record_property, parent, child):
    write(tmp_path, {
        'tsconfig.base.json': json.dumps({'compilerOptions': parent}),
        'apps/web/tsconfig.json': json.dumps({'extends': '../../tsconfig.base.json', 'compilerOptions': child}),
        'apps/web/lib/helper.ts': 'export function helper() { return 1; }\n',
        'apps/web/app/page.ts': "import { helper } from '@/lib/helper';\nhelper();\n",
    })
    text = json.dumps(await run(tmp_path, 'impact_analysis', changed_files=['apps/web/lib/helper.ts']))
    record_property('importer_found', str('app/page.ts' in text).lower())
    assert 'app/page.ts' in text, MISSING


@pytest.mark.parametrize(('component', 'page'), [
    (COMPONENT, "import WorldEditor from './editor';\nexport const page = () => <WorldEditor />;\n"),
    (COMPONENT, "import Editor from './editor';\nexport const page = () => <Editor>text</Editor>;\n"),
    (COMPONENT, "const Editor = lazy(() => import('./editor'));\nexport const page = () => <Editor />;\n"),
    (COMPONENT, "const Editor = dynamic(() => import('./editor'), { ssr: false });\n"
                'export const page = () => <Editor />;\n'),
    ('function WorldEditor() { return null; }\nexport default memo(WorldEditor);\n',
     "import WorldEditor from './editor';\nexport const page = () => <WorldEditor />;\n"),
    ('function WorldEditor() { return null; }\nexport { WorldEditor as default };\n',
     "import WorldEditor from './editor';\nexport const page = () => <WorldEditor />;\n"),
], ids=['import', 'renamed', 'lazy', 'dynamic', 'wrapped', 'export-clause'])
async def test_default_export(tmp_path, record_property, component, page):
    write(tmp_path, {'editor.tsx': component, 'page.tsx': page})
    data, found = await references(tmp_path, 'WorldEditor', 'editor.tsx')
    record_property('references', str(data['total_references']))
    assert ('page.tsx', 2) in found, MISSING


async def test_default_export_through_a_second_file(tmp_path, record_property):
    write(tmp_path, {'editor.tsx': COMPONENT, 'index.ts': "export { default as Editor } from './editor';\n",
                     'page.tsx': "import { Editor } from './index';\nexport const page = () => <Editor />;\n"})
    data, found = await references(tmp_path, 'WorldEditor', 'editor.tsx')
    record_property('references', str(data['total_references']))
    assert ('page.tsx', 2) in found, MISSING


@pytest.mark.parametrize('caller', [
    "const View = dynamic(() => import('./helper').then((m) => m.helper));\nView();\n",
    "const { helper } = await import('./helper');\nhelper();\n",
    "const { helper: local } = await import('./helper');\nlocal();\n",
    "const module = await import('./helper');\nmodule.helper();\n",
], ids=['then', 'destructured', 'renamed', 'module'])
async def test_dynamic_import(tmp_path, record_property, caller):
    write(tmp_path, {'helper.ts': 'export function helper() { return 1; }\n', 'caller.ts': caller})
    data, found = await references(tmp_path, 'helper', 'helper.ts')
    record_property('references', str(data['total_references']))
    assert ('caller.ts', 2) in found, MISSING
    assert 'caller.ts' in json.dumps(await run(tmp_path, 'impact_analysis', changed_files=['helper.ts']))


@pytest.mark.parametrize(('path', 'source', 'caller', 'text'), [
    ('helper.py', 'def helper(): return 1\n', 'caller.py', 'from helper import helper\npool.submit(helper)\n'),
    ('helper.py', 'def helper(): return 1\n', 'caller.py', 'from helper import helper\nThread(target=helper)\n'),
    ('helper.ts', 'export function helper() { return 1; }\n', 'caller.ts',
     "import { helper } from './helper';\nbutton.addEventListener('click', helper);\n"),
    ('helper.ts', 'export function helper() { return 1; }\n', 'caller.tsx',
     "import { helper } from './helper';\nexport const button = () => <button onClick={helper} />;\n"),
], ids=['python', 'python-keyword', 'typescript', 'component'])
async def test_function_as_an_argument(tmp_path, record_property, path, source, caller, text):
    write(tmp_path, {path: source, caller: text})
    _data, found = await references(tmp_path, 'helper', path)
    record_property('use_found', str((caller, 2) in found).lower())
    assert (caller, 2) in found, MISSING


async def test_method_as_an_argument(tmp_path, record_property):
    write(tmp_path, {'gateway.py': 'class Gateway:\n    def refresh(self): return 1\n\n'
                                   '    def start(self, pool): pool.submit(self.refresh)\n'})
    data, found = await references(tmp_path, 'Gateway.refresh', 'gateway.py')
    record_property('references', str(data['total_references']))
    assert ('gateway.py', 4) in found, MISSING


async def test_local_names_and_same_names_are_not_references(tmp_path):
    write(tmp_path, {
        'helper.py': 'def helper(): return 1\n\n\ndef show(helper): print(helper)\n',
        'editor.tsx': COMPONENT, 'other.tsx': COMPONENT,
        'page.tsx': "import WorldEditor from './other';\nexport const page = () => <WorldEditor />;\n",
    })
    assert (await references(tmp_path, 'helper', 'helper.py'))[1] == set()
    assert (await references(tmp_path, 'WorldEditor', 'editor.tsx'))[1] == set()


async def test_zero_references_ask_for_a_text_search(tmp_path, record_property):
    write(tmp_path, {'helper.py': 'def helper(): return 1\n'})
    data, found = await references(tmp_path, 'helper', 'helper.py')
    assert not found
    record_property('text_search', str('text search' in data['reference_caveat']).lower())
    assert 'text search' in data['reference_caveat'], 'REGRESSION: zero references look like proof'


async def test_early_empty_answer_is_asked_again(tmp_path, monkeypatch, record_property):
    """A language server can answer [] before it has loaded the project."""
    import attocode_intel.precision as precision

    ready = tmp_path / 'ready'
    script = tmp_path / 'server.py'
    gate = f'''
    if method == 'textDocument/references':
        found = [{{'uri':(root/'caller.py').as_uri(),
                   'range':{{'start':{{'line':1,'character':0}},'end':{{'line':1,'character':6}}}}}}]
        send({{'jsonrpc':'2.0','id':msg['id'],'result':found if Path({str(ready)!r}).exists() else []}})
        continue
'''
    script.write_text(SERVER.replace('    result = None', gate + '\n    result = None'))
    monkeypatch.setitem(BUILTIN_SERVERS, 'python', LanguageServerConfig(
        command=sys.executable, args=[str(script)], extensions=['.py'], language_id='python'))
    monkeypatch.setenv('ATTOCODE_INTEL_PRECISION', 'auto')
    clock = [100.0]
    monkeypatch.setattr(precision, '_now', lambda: clock[0])
    root = tmp_path / 'project'
    write(root, {'helper.py': 'def helper(): return 1\n',
                 'unused.py': 'def unused(): return 2\n',
                 'caller.py': "module = __import__('helper')\ngetattr(module, 'hel' + 'per')()\n"})
    gateway = OperationGateway(str(root), 'daily', watch=False)
    try:
        async def inspect(name):
            result = await gateway.execute('inspect_symbol', {'symbol_name': name, 'file_path': f'{name}.py'})
            assert not result.isError
            content = result.structuredContent
            return content['data']['references'], content['metadata']['analysis']['precision']['status']

        assert not (await inspect('helper'))[0]
        ready.touch()
        clock[0] += 10
        found, _ = await inspect('helper')
        ready.unlink()
        unused = await inspect('unused')
    finally:
        await gateway.close()
    record_property('second_answer', str(len(found)))
    assert found, 'REGRESSION: an early empty answer stays in the cache'
    # The server has found references, so its empty answer now counts.
    assert unused == ([], 'verified')
