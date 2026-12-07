"""Check one valid protocol notification through the public bridge."""
import json
import logging

import pytest
from http_proxy_lifecycle_fixture import Rig, rows


@pytest.mark.parametrize('label', ['observed-notice', 'default-notice'])
async def test_normal_notification(tmp_path, label, record_property):
    rig = Rig(tmp_path, label)
    try:
        peer = await rig.peer('normal')
        bridge = await rig.bridge(peer, label)
        await bridge.initialize()
        await bridge.echo('normal')
        if label == 'observed-notice':
            assert [r['pid'] for r in rows(bridge.journal) if r['kind'] == 'notice_handled'] == [bridge.process.pid]
    finally:
        await rig.close()

    assert bridge.process.returncode == peer.process.returncode == 0
    records = rows(peer.journal)
    calls = [r for r in records if r['kind'] == 'request' and r['rpc'].get('method') == 'tools/call']
    notices = [r for r in records if r['kind'] == 'notice_sent']
    assert len(calls) == len(notices) == 1
    assert calls[0]['authenticated'] and calls[0]['rpc']['id'] == notices[0]['id']
    child = rows(bridge.journal)
    assert [(r['mcp'], r['root_level']) for r in child if r['kind'] == 'bootstrap'] == [('1.26.0', logging.WARNING)]
    assert child[0]['sdk_loggers'] == {
        name: [logging.WARNING, 0, True] for name in ('client', 'mcp.client.streamable_http')}
    assert child[-1]['kind'] == 'closed'
    handled = [r for r in child if r['kind'] == 'notice_handled']
    if label == 'observed-notice':
        assert len(handled) == 1 and handled[0]['pid'] == bridge.process.pid
        assert handled[0]['root_level'] == logging.WARNING
        assert handled[0]['params'] == {
            'level': 'info', 'logger': 'fixture.index', 'data': 'Indexing finished normally'}
    else:
        assert not handled
    frames = [json.loads(line) for line in bridge.stdout.read_bytes().splitlines()]
    assert len(frames) == 3 and all('result' in frame for frame in frames)
    assert b'Indexing finished normally' not in bridge.stdout.read_bytes()
    assert b'Indexing finished normally' not in bridge.stderr_path.read_bytes()
    record_property('default_callback_completions_observed', len(handled))
    record_property('normal_status_events_sent', len(notices))
    record_property('typed_echo_result', 'normal')
