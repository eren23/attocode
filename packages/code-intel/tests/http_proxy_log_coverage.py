"""Count SDK log records while the bridge runs."""
import hashlib
import json
import logging
import os
from collections import Counter
from contextlib import contextmanager
from importlib.metadata import distribution
from pathlib import Path
from threading import Lock


@contextmanager
def count_sdk_records(journal: Path):
    sdk = distribution('mcp')
    modules = {
        str(sdk.locate_file(file).resolve()): '.'.join(file.with_suffix('').parts)
        for file in sdk.files or () if file.parts[0] == 'mcp' and file.suffix == '.py'
    }
    session_sources = {}
    for file in ('mcp/client/session.py', 'mcp/shared/session.py', 'mcp/client/streamable_http.py'):
        path = sdk.locate_file(file).resolve()
        session_sources[modules[str(path)]] = hashlib.sha256(path.read_bytes()).hexdigest()

    counts = Counter()
    lock = Lock()
    prior = logging.getLogRecordFactory()
    initial_level = logging.getLogger().getEffectiveLevel()
    probe = logging.Logger('fixture.coverage', logging.WARNING)
    probe.addHandler(logging.NullHandler())
    probe.propagate = False

    def observe(*args, **kwargs):
        item = prior(*args, **kwargs)
        source = modules.get(os.path.realpath(item.pathname), 'other')
        if item.name == probe.name and item.pathname == __file__:
            source = 'fixture.coverage'
        with lock:
            counts[source, item.levelno, item.name == 'root'] += 1
        return item

    logging.setLogRecordFactory(observe)
    try:
        probe.warning('Observer start')
        yield
    finally:
        probe.warning('Observer end')
        owned = logging.getLogRecordFactory() is observe
        logging.setLogRecordFactory(prior)
        assert owned and counts['fixture.coverage', logging.WARNING, False] == 2
        summary = {
            'pid': os.getpid(), 'version': sdk.version, 'sources': session_sources,
            'root_levels': [initial_level, logging.getLogger().getEffectiveLevel()],
            'records': [
                {'module': module, 'severity': severity, 'root': root, 'count': count}
                for (module, severity, root), count in sorted(counts.items())
            ],
        }
        journal.with_suffix('.counts.json').write_text(json.dumps(summary) + '\n')
