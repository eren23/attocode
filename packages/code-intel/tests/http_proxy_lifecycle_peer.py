"""Owned authenticated stateless peer with explicit transport faults."""
import hashlib
import json
import os
import signal
import socket
import sys
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

PORT, EPOCH, WORKSPACE, JOURNAL = sys.argv[1:]
TOKEN = os.environ['ATTOCODE_LIFECYCLE_TEST_TOKEN']
lock = threading.Lock()


def record(value):
    with lock, Path(JOURNAL).open('a') as stream:
        stream.write(json.dumps({'pid': os.getpid(), 'epoch': EPOCH, **value}) + '\n')


class Handler(BaseHTTPRequestHandler):
    protocol_version = 'HTTP/1.1'

    def log_message(self, *args):
        pass

    def reply(self, status, raw, content_type='application/json'):
        self.send_response(status)
        self.send_header('Content-Type', content_type)
        self.send_header('Content-Length', str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)
        self.wfile.flush()

    def do_GET(self):
        self.reply(405, b'')

    def do_POST(self):
        size = int(self.headers.get('Content-Length', '0'))
        if not 0 < size < 65536:
            self.reply(400, b'')
            return
        raw = self.rfile.read(size)
        rpc = json.loads(raw)
        auth = self.headers.get('Authorization', '')
        valid = auth == 'Bearer ' + TOKEN
        record({'kind': 'request', 'rpc': rpc, 'authenticated': valid,
                'credential_sha256': hashlib.sha256(auth.encode()).hexdigest(),
                'workspace': self.headers.get('X-Attocode-Workspace'),
                'profile': self.headers.get('X-Attocode-Profile'),
                'context': self.headers.get('X-Attocode-Cancellation-Id')})
        if not valid:
            self.reply(401, b'{"detail":"unauthorized"}')
            return
        if self.headers.get('X-Attocode-Workspace') != WORKSPACE or self.headers.get('X-Attocode-Profile') != 'full':
            self.reply(403, b'{"detail":"wrong affinity"}')
            return
        method = rpc['method']
        if 'id' not in rpc:
            self.reply(202, b'')
            return
        if method == 'initialize':
            result = {'protocolVersion': '2025-11-25', 'capabilities': {'tools': {}},
                      'serverInfo': {'name': 'owned-lifecycle-peer', 'version': '1'}}
            if EPOCH == 'normal':
                result['capabilities']['logging'] = {}
        elif method == 'tools/list':
            result = {'tools': [{'name': name, 'inputSchema': {'type': 'object'}} for name in ('echo', 'drop', 'invalid')]}
        elif method == 'tools/call':
            name = rpc['params']['name']
            if name == 'drop':
                record({'kind': 'socket_drop', 'id': rpc['id']})
                self.connection.shutdown(socket.SHUT_RDWR)
                self.connection.close()
                self.close_connection = True
                return
            if name == 'invalid':
                body = b'UPSTREAM_PRIVATE_RESPONSE_BODY_0141'
                self.reply(200, body)
                record({'kind': 'invalid_written', 'id': rpc['id'], 'body_sha256': hashlib.sha256(body).hexdigest()})
                return
            result = {'content': [{'type': 'text', 'text': EPOCH}], 'isError': False}
            if EPOCH == 'normal' and name == 'echo':
                from mcp import types

                notice = types.LoggingMessageNotification(params=types.LoggingMessageNotificationParams(
                    level='info', logger='fixture.index', data='Indexing finished normally'))
                message = types.JSONRPCNotification(jsonrpc='2.0', **notice.model_dump(exclude_none=True))
                reply = types.JSONRPCResponse(jsonrpc='2.0', id=rpc['id'], result=result)
                events = ''.join(f'event: message\ndata: {item.model_dump_json(exclude_none=True)}\n\n'
                                 for item in (message, reply))
                self.reply(200, events.encode(), 'text/event-stream')
                record({'kind': 'notice_sent', 'id': rpc['id']})
                return
        else:
            result = {}
        self.reply(200, json.dumps({'jsonrpc': '2.0', 'id': rpc['id'], 'result': result}).encode())


class OwnedServer(ThreadingHTTPServer):
    allow_reuse_address = True
    daemon_threads = True
    block_on_close = False


server = OwnedServer(('127.0.0.1', int(PORT)), Handler)
stop = threading.Event()
signal.signal(signal.SIGTERM, lambda *_: stop.set())
worker = threading.Thread(target=server.serve_forever, kwargs={'poll_interval': .02}, daemon=True)
worker.start()
print(json.dumps({'port': server.server_address[1], 'pid': os.getpid(), 'epoch': EPOCH}), flush=True)
try:
    stop.wait()
finally:
    server.shutdown()
    worker.join(timeout=3)
    server.server_close()
    record({'kind': 'closed', 'worker_alive': worker.is_alive()})
