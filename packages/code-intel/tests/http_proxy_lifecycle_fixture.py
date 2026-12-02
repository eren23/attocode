"""Own real peer and CLI subprocesses with complete protocol capture."""
import asyncio
import json
import os
import shutil
import sys
from pathlib import Path

TOKEN = 'authored-lifecycle-test-token'
MARKER = b'UPSTREAM_PRIVATE_RESPONSE_BODY_0141'


def rows(path):
    return [json.loads(line) for line in path.read_text().splitlines()] if path.exists() else []


async def event(path, predicate, timeout=10):
    async with asyncio.timeout(timeout):
        while True:
            selected = [r for r in rows(path) if predicate(r)]
            if selected:
                return selected[-1]
            await asyncio.sleep(.01)


class Peer:
    def __init__(self, rig, epoch, port):
        self.rig, self.epoch, self.port = rig, epoch, port
        self.journal = rig.root / ('peer-' + epoch + '.jsonl')
        self.process = self.stderr = None
        self.forced = False

    async def start(self):
        self.stderr = (self.rig.root / ('peer-' + self.epoch + '.stderr')).open('wb')
        self.process = await asyncio.create_subprocess_exec(
            sys.executable, str(Path(__file__).with_name('http_proxy_lifecycle_peer.py')),
            str(self.port), self.epoch, self.rig.workspace, str(self.journal),
            stdout=asyncio.subprocess.PIPE, stderr=self.stderr,
            env={**os.environ, 'ATTOCODE_LIFECYCLE_TEST_TOKEN': TOKEN})
        raw = await asyncio.wait_for(self.process.stdout.readline(), 10)
        (self.rig.root / ('peer-' + self.epoch + '-ready.json')).write_bytes(raw)
        ready = json.loads(raw)
        assert ready['pid'] == self.process.pid and ready['epoch'] == self.epoch
        self.port = ready['port']
        return self

    async def close(self):
        if self.process is not None and self.process.returncode is None:
            self.process.terminate()
            try:
                await asyncio.wait_for(self.process.wait(), 8)
            except TimeoutError:
                self.forced = True
                self.process.kill()
                await self.process.wait()
        if self.stderr is not None:
            self.stderr.close()


class Bridge:
    def __init__(self, rig, peer, label, token):
        self.rig, self.peer, self.label, self.token = rig, peer, label, token
        self.journal = rig.root / (label + '-observer.jsonl')
        self.stdout = rig.root / (label + '.stdout.raw')
        self.stderr_path = rig.root / (label + '.stderr')
        self.process = self.stderr = self.pump = None
        self.responses = {}
        self.pump_error = None
        self.forced = False
        self.next_id = 100

    async def start(self):
        self.stderr = self.stderr_path.open('wb')
        package = Path(__file__).resolve().parents[1]
        self.process = await asyncio.create_subprocess_exec(
            sys.executable, str(Path(__file__).with_name('http_proxy_lifecycle_child.py')),
            f'http://127.0.0.1:{self.peer.port}/mcp/', self.rig.workspace, str(self.journal),
            stdin=asyncio.subprocess.PIPE, stdout=asyncio.subprocess.PIPE, stderr=self.stderr,
            env={**os.environ, 'PYTHONPATH': str(package / 'src'), 'ATTOCODE_LIFECYCLE_TEST_TOKEN': self.token},
            limit=2**20)
        self.pump = asyncio.create_task(self.read())
        return self

    async def read(self):
        total = 0
        try:
            while raw := await self.process.stdout.readline():
                total += len(raw)
                assert total < 2**20, 'Owned bridge output exceeded capture bound'
                with self.stdout.open('ab') as stream:
                    stream.write(raw)
                value = json.loads(raw)
                assert value.get('jsonrpc') == '2.0'
                if 'id' in value:
                    assert value['id'] not in self.responses
                    self.responses[value['id']] = value
        except Exception as exc:
            self.pump_error = type(exc).__name__

    async def send(self, method, params, notification=False):
        value = {'jsonrpc': '2.0', 'method': method, 'params': params}
        identity = None
        if not notification:
            identity = self.next_id
            self.next_id += 1
            value['id'] = identity
        raw = (json.dumps(value) + '\n').encode()
        with (self.rig.root / (self.label + '.stdin.raw')).open('ab') as stream:
            stream.write(raw)
        self.process.stdin.write(raw)
        await self.process.stdin.drain()
        return identity

    async def outcome(self, identity):
        async with asyncio.timeout(10):
            while identity not in self.responses:
                if self.process.returncode is not None:
                    return None
                await asyncio.sleep(.01)
        return self.responses[identity]

    async def rpc(self, method, params):
        result = await self.outcome(await self.send(method, params))
        assert result is not None and 'result' in result, result
        return result['result']

    async def initialize(self):
        value = await self.rpc('initialize', {'protocolVersion': '2025-11-25', 'capabilities': {},
                                             'clientInfo': {'name': 'owned-lifecycle-client', 'version': '1'}})
        assert value['protocolVersion'] == '2025-11-25'
        await self.send('notifications/initialized', {}, notification=True)
        assert {t['name'] for t in (await self.rpc('tools/list', {}))['tools']} == {'echo', 'drop', 'invalid'}

    async def echo(self, want):
        result = await self.rpc('tools/call', {'name': 'echo', 'arguments': {}})
        assert result == {'content': [{'type': 'text', 'text': want}], 'isError': False}

    async def close(self):
        if self.process is not None and self.process.returncode is None:
            self.process.stdin.close()
            try:
                await asyncio.wait_for(self.process.wait(), 10)
            except TimeoutError:
                self.forced = True
                self.process.kill()
                await self.process.wait()
        if self.pump is not None:
            await asyncio.gather(self.pump, return_exceptions=True)
        if self.stderr is not None:
            self.stderr.close()


class Rig:
    def __init__(self, tmp_path, name):
        self.root = tmp_path / 'evidence'
        self.root.mkdir()
        self.workspace = str(tmp_path / 'project with spaces')
        Path(self.workspace).mkdir()
        self.name, self.peers, self.bridges = name, [], []

    async def peer(self, epoch, port=0):
        peer = Peer(self, epoch, port)
        self.peers.append(peer)
        return await peer.start()

    async def bridge(self, peer, label, token=TOKEN):
        bridge = Bridge(self, peer, label, token)
        self.bridges.append(bridge)
        return await bridge.start()

    async def close(self):
        for bridge in reversed(self.bridges):
            await bridge.close()
        for peer in reversed(self.peers):
            await peer.close()
        report = {'peers': [{'pid': getattr(p.process, 'pid', None), 'epoch': p.epoch, 'returncode': getattr(p.process, 'returncode', None),
                             'forced': p.forced} for p in self.peers],
                  'bridges': [{'pid': getattr(b.process, 'pid', None), 'label': b.label, 'returncode': getattr(b.process, 'returncode', None),
                               'forced': b.forced, 'pump_error': b.pump_error} for b in self.bridges]}
        (self.root / 'cleanup.json').write_text(json.dumps(report, indent=2) + '\n')
        output = Path(os.environ.get('QUALITY_HTTP_LIFECYCLE_TRACE_DIR', 'quality-artifacts/http-proxy-lifecycle')) / self.name
        output.parent.mkdir(parents=True, exist_ok=True)
        shutil.copytree(self.root, output)
        assert all(not x['forced'] and x['returncode'] is not None for x in report['peers'] + report['bridges'])
        assert all(x['returncode'] == 0 for x in report['peers'])
        assert all(x['pump_error'] is None for x in report['bridges'])
