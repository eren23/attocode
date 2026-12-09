"""Observe completed HTTP body reads without changing their returned bytes."""
import asyncio
import hashlib
import importlib.metadata
import json
import os
import sys
from pathlib import Path

import httpx
from attocode_intel.entrypoint import main
from http_proxy_log_coverage import count_sdk_records

URL, WORKSPACE, JOURNAL = sys.argv[1:]


def record(value):
    with Path(JOURNAL).open('a') as stream:
        stream.write(json.dumps({'pid': os.getpid(), **value}) + '\n')


original = httpx.Response.aread


async def observed(self):
    raw = await original(self)
    digest = hashlib.sha256(raw).hexdigest()
    record({'kind': 'body_read', 'sha256': digest, 'bytes': len(raw)})
    asyncio.get_running_loop().call_soon(record, {'kind': 'body_read_next_turn', 'sha256': digest})
    return raw


httpx.Response.aread = observed
package = Path(__file__).resolve().parents[1] / 'src/attocode_intel'
assert Path(main.__code__.co_filename).resolve() == (package / 'entrypoint.py').resolve()
record({'kind': 'bootstrap', 'mcp': importlib.metadata.version('mcp'), 'httpx': importlib.metadata.version('httpx'),
        'sources': {name: hashlib.sha256((package / name).read_bytes()).hexdigest()
                    for name in ('entrypoint.py', '_http_session.py', 'http_proxy.py')}})

with count_sdk_records(Path(JOURNAL)):
    main(['mcp-proxy', '--url', URL, '--workspace', WORKSPACE, '--profile', 'full',
          '--token-env', 'ATTOCODE_LIFECYCLE_TEST_TOKEN'])
record({'kind': 'closed'})
