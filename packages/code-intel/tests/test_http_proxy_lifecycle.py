"""CLI bridge behavior across upstream restart and transport failures."""
import hashlib
import uuid

import pytest
from http_proxy_lifecycle_fixture import MARKER, TOKEN, Rig, event, rows


@pytest.fixture
async def rig(tmp_path, request):
    owned = Rig(tmp_path, request.node.name)
    try:
        yield owned
    finally:
        await owned.close()


async def test_proxy_refuses_wrong_authentication(rig):
    peer = await rig.peer('A')
    bridge = await rig.bridge(peer, 'refused', token='wrong-authored-token')
    identity = await bridge.send('initialize', {'protocolVersion': '2025-11-25', 'capabilities': {},
                                               'clientInfo': {'name': 'owned-refused-client', 'version': '1'}})
    assert await bridge.outcome(identity) is None
    await bridge.close()
    assert bridge.process.returncode == 1 and not bridge.forced
    requests = [r for r in rows(peer.journal) if r['kind'] == 'request']
    assert requests and not any(r['authenticated'] for r in requests)
    assert not bridge.responses
    assert not bridge.stdout.exists() or not bridge.stdout.read_bytes()
    stderr = bridge.stderr_path.read_bytes()
    assert b'wrong-authored-token' not in stderr and TOKEN.encode() not in stderr
    assert b'HTTP proxy failed' in stderr


async def test_proxy_survives_upstream_process_replacement(rig):
    first = await rig.peer('A')
    bridge = await rig.bridge(first, 'existing')
    await bridge.initialize()
    await bridge.echo('A')
    old_pid = bridge.process.pid
    await first.close()
    assert first.process.returncode == 0 and not first.forced
    second = await rig.peer('B', first.port)
    assert second.process.pid != first.process.pid and second.port == first.port
    await bridge.echo('B')
    assert bridge.process.pid == old_pid and bridge.process.returncode is None
    old_context = next(r['context'] for r in rows(first.journal) if r['kind'] == 'request')
    reused = [r for r in rows(second.journal) if r['kind'] == 'request']
    assert len(reused) == 1 and reused[0]['rpc']['method'] == 'tools/call'
    assert reused[0]['context'] == old_context
    fresh = await rig.bridge(second, 'fresh')
    await fresh.initialize()
    await fresh.echo('B')
    contexts = {r['context'] for r in rows(second.journal) if r['kind'] == 'request'}
    assert len(contexts) == 2 and old_context in contexts
    assert all(uuid.UUID(value).version == 4 for value in contexts)
    requests = [r for r in rows(first.journal) + rows(second.journal) if r['kind'] == 'request']
    assert all(r['authenticated'] and r['workspace'] == rig.workspace and r['profile'] == 'full' for r in requests)
    assert {r['credential_sha256'] for r in requests} == {hashlib.sha256(('Bearer ' + TOKEN).encode()).hexdigest()}


async def test_proxy_socket_drop_does_not_replay_call(rig, record_property):
    peer = await rig.peer('A')
    bridge = await rig.bridge(peer, 'dropped')
    await bridge.initialize()
    identity = await bridge.send('tools/call', {'name': 'drop', 'arguments': {}})
    await event(peer.journal, lambda r: r['kind'] == 'socket_drop')
    try:
        outcome = await bridge.outcome(identity)
        observed = 'process_exit' if outcome is None else 'protocol_response'
    except TimeoutError:
        outcome = None
        observed = 'pending_until_owned_stdin_close'
    assert outcome is None or 'error' in outcome
    await bridge.close()
    assert bridge.process.returncode in (0, 1) and not bridge.forced
    record_property('drop_observation', observed)
    assert identity not in bridge.responses or 'error' in bridge.responses[identity]
    calls = [r for r in rows(peer.journal) if r['kind'] == 'request' and r['rpc'].get('params', {}).get('name') == 'drop']
    assert len(calls) == 1
    fresh = await rig.bridge(peer, 'recovered')
    await fresh.initialize()
    await fresh.echo('A')


async def test_proxy_redacts_malformed_upstream_response(rig, record_property):
    peer = await rig.peer('A')
    bridge = await rig.bridge(peer, 'malformed')
    await bridge.initialize()
    await bridge.echo('A')
    identity = await bridge.send('tools/call', {'name': 'invalid', 'arguments': {}})
    digest = hashlib.sha256(MARKER).hexdigest()
    written = await event(peer.journal, lambda r: r['kind'] == 'invalid_written' and r['body_sha256'] == digest)
    consumed = await event(bridge.journal, lambda r: r['kind'] == 'body_read_next_turn' and r['sha256'] == digest)
    await bridge.send('notifications/cancelled', {'requestId': identity, 'reason': 'owned lifecycle cleanup'}, notification=True)
    cancelled = await bridge.outcome(identity)
    assert cancelled is not None and 'error' in cancelled
    await bridge.close()
    assert bridge.process.returncode in (0, 1) and not bridge.forced
    stdout = bridge.stdout.read_bytes() if bridge.stdout.exists() else b''
    stderr = bridge.stderr_path.read_bytes()
    leaked = MARKER in stdout or MARKER in stderr
    qualified = written['body_sha256'] == consumed['sha256'] == digest
    record_property('qualified_input', str(qualified).lower())
    record_property('entrypoint', 'stdio_http_proxy')
    record_property('fault', 'malformed_json_after_handshake')
    record_property('upstream_body_read', str(consumed['sha256'] == digest).lower())
    record_property('bridge_closed', str(bridge.process.returncode is not None and not bridge.forced).lower())
    record_property('response_marker_exposed', str(leaked).lower())
    assert not leaked, 'REGRESSION: HTTP proxy exposes upstream protocol response data'
