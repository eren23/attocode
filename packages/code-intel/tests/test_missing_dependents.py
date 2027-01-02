"""Dependents that impact analysis must find: script folders, package modules and Go packages."""
import pytest
from test_missing_references import references, run, write

MISSING = 'REGRESSION: a real dependent is missing'
ADAPTER = 'class FormulaAdapter:\n    def read(self):\n        return 1\n'
GO = {
    'go.mod': 'module example.org/app\n\ngo 1.23\n',
    'runner/workspace.go': ('package runner\n\ntype Workspace struct{}\n\nfunc materialize(dir string) error { return nil }\n\n'
                            'func (w *Workspace) reserve() {}\n\nfunc (w *Workspace) Close() {}\n\nfunc init() {}\n'),
}


@pytest.fixture(autouse=True)
def syntax_only(monkeypatch):
    monkeypatch.setenv('ATTOCODE_INTEL_PRECISION', 'off')
    monkeypatch.setenv('ATTOCODE_INTEL_RANKING_PROVIDER', 'off')
    monkeypatch.setenv('ATTOCODE_NL_EMBEDDING_MODE', 'none')


async def impacted(root, path):
    return set((await run(root, 'impact_analysis', changed_files=[path]))['impacted_files'])


@pytest.mark.parametrize(('source', 'statement'), [
    ('diagram-converter/ocr_engine.py', 'def load():\n    from formula_adapter import FormulaAdapter\n    return FormulaAdapter()\n'),
    ('diagram-converter/tests/test_formula.py', 'import formula_adapter\n'),
], ids=['same-folder', 'parent-folder'])
async def test_python_module_of_a_script_folder(tmp_path, record_property, source, statement):
    # The folder name has a hyphen, so nothing can import it as a package.
    write(tmp_path, {'diagram-converter/__init__.py': '', 'diagram-converter/formula_adapter.py': ADAPTER, source: statement})
    found = await impacted(tmp_path, 'diagram-converter/formula_adapter.py')
    record_property('dependent_found', str(source in found).lower())
    assert source in found, MISSING


@pytest.mark.parametrize('statement', ['from app import engine\n', 'from . import engine\n', 'from app import engine as e\n'],
                         ids=['absolute', 'relative', 'alias'])
async def test_python_module_imported_from_its_package(tmp_path, record_property, statement):
    write(tmp_path, {'app/__init__.py': '', 'app/engine.py': 'def start():\n    return 1\n', 'app/main.py': statement})
    found = await impacted(tmp_path, 'app/engine.py')
    record_property('dependent_found', str('app/main.py' in found).lower())
    assert 'app/main.py' in found, MISSING


@pytest.mark.parametrize('caller', [
    'import formula_adapter\n\nformula_adapter.FormulaAdapter()\n',
    'import formula_adapter as fa\n\nfa.FormulaAdapter()\n',
], ids=['module', 'alias'])
async def test_python_reference_through_a_module(tmp_path, record_property, caller):
    write(tmp_path, {'formula_adapter.py': ADAPTER, 'caller.py': caller})
    data, rows = await references(tmp_path, 'FormulaAdapter', 'formula_adapter.py')
    record_property('reference_found', str(('caller.py', 3) in rows).lower())
    assert ('caller.py', 3) in rows, MISSING


@pytest.mark.parametrize('body', [
    'func launch() error { return materialize("x") }\n',
    'type launcher struct { workspace *Workspace }\n',
    'func launch(w interface{ reserve() }) { w.reserve() }\n',
], ids=['function', 'type', 'unexported-method'])
async def test_go_file_of_the_same_package(tmp_path, record_property, body):
    write(tmp_path, {**GO, 'runner/launcher.go': 'package runner\n\n' + body})
    found = await impacted(tmp_path, 'runner/workspace.go')
    record_property('dependent_found', str('runner/launcher.go' in found).lower())
    assert 'runner/launcher.go' in found, MISSING


async def test_unresolved_import_with_the_same_name_is_reported(tmp_path, record_property):
    write(tmp_path, {'web/lib/helper.ts': 'export const helper = 1;\n', 'web/app/page.ts': "import { helper } from '~lib/helper';\n"})
    data = await run(tmp_path, 'impact_analysis', changed_files=['web/lib/helper.ts'])
    assert data['impacted_files'] == []
    possible = data.get('possible_dependents')
    record_property('possible_found', str(possible == ['web/app/page.ts']).lower())
    assert possible == ['web/app/page.ts'], MISSING


async def test_names_that_are_no_dependents(tmp_path):
    write(tmp_path, {
        **GO,
        # The package has a valid name, so ``import redis`` means the installed library.
        'svc/__init__.py': '', 'svc/redis.py': 'def get():\n    return 1\n', 'svc/cache.py': 'import redis\n',
        # The standard library wins over a file with the same name.
        'tool-box/json.py': 'x = 1\n', 'tool-box/run.py': 'import json\n',
        # No uses: a comment, an exported method, another package, and declarations with the same name.
        'runner/other.go': ('package runner\n\nimport "os"\n\n// launch calls materialize later\n'
                            'func other(f *os.File) { f.Close(); disk.materialize() }\n\n'
                            'type disk struct{}\n\nfunc (d *disk) materialize() {}\n\nfunc init() {}\n'),
    })
    assert await impacted(tmp_path, 'svc/redis.py') == set()
    assert await impacted(tmp_path, 'tool-box/json.py') == set()
    assert await impacted(tmp_path, 'runner/workspace.go') == set()
