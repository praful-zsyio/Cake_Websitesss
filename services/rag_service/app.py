"""
Standalone RAG Microservice (HTTP JSON) for horizontal scaling independently of the core Django API.
Proxies live catalog queries from BACKEND_API_URL and exposes /healthz and /rag/query.
"""
from http.server import BaseHTTPRequestHandler, HTTPServer
import json
import os
import urllib.request

BACKEND_API_URL = os.environ.get('BACKEND_API_URL', 'http://127.0.0.1:8000')
PORT = int(os.environ.get('PORT', '8010'))


class RAGHandler(BaseHTTPRequestHandler):
    def _send(self, code, payload):
        body = json.dumps(payload).encode('utf-8')
        self.send_response(code)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path == '/healthz':
            self._send(200, {'status': 'ok', 'service': 'rag-microservice'})
            return
        self._send(404, {'error': 'Not found'})

    def do_POST(self):
        if self.path != '/rag/query':
            self._send(404, {'error': 'Not found'})
            return
        length = int(self.headers.get('Content-Length', '0'))
        raw = self.rfile.read(length)
        req = urllib.request.Request(
            f'{BACKEND_API_URL}/api/rag/query/',
            data=raw,
            headers={'Content-Type': 'application/json'},
            method='POST',
        )
        try:
            with urllib.request.urlopen(req, timeout=10) as resp:
                self._send(resp.status, json.loads(resp.read().decode('utf-8')))
        except Exception as exc:
            self._send(502, {'error': f'Upstream RAG error: {exc}'})


if __name__ == '__main__':
    print(f'RAG microservice listening on :{PORT}')
    HTTPServer(('0.0.0.0', PORT), RAGHandler).serve_forever()
