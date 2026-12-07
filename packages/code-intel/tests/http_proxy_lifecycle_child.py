"""Observe completed HTTP body reads without changing their returned bytes."""
import asyncio
import hashlib
import importlib.metadata
import json
import logging
import os
import sys
from pathlib import Path

import httpx
import mcp.client.session as sdk_session
from attocode_intel.entrypoint import main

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
if Path(JOURNAL).name == 'observed-notice-observer.jsonl':
    default_callback = sdk_session._default_logging_callback

    async def observe_notice(params):
        await default_callback(params)
        record({'kind': 'notice_handled', 'params': params.model_dump(exclude_none=True),
                'root_level': logging.getLogger().getEffectiveLevel()})

    sdk_session._default_logging_callback = observe_notice
package = Path(__file__).resolve().parents[1] / 'src/attocode_intel'
assert Path(main.__code__.co_filename).resolve() == (package / 'entrypoint.py').resolve()
sdk_loggers = [logging.getLogger(name) for name in ('client', 'mcp.client.streamable_http')]
record({'kind': 'bootstrap', 'mcp': importlib.metadata.version('mcp'), 'httpx': importlib.metadata.version('httpx'),
        'root_level': logging.getLogger().getEffectiveLevel(),
        'sdk_loggers': {log.name: [log.getEffectiveLevel(), len(log.handlers), log.propagate] for log in sdk_loggers},
        'sources': {name: hashlib.sha256((package / name).read_bytes()).hexdigest()
                    for name in ('entrypoint.py', '_http_session.py', 'http_proxy.py')}})

main(['mcp-proxy', '--url', URL, '--workspace', WORKSPACE, '--profile', 'full',
      '--token-env', 'ATTOCODE_LIFECYCLE_TEST_TOKEN'])
record({'kind': 'closed'})
