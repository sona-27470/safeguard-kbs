"""Launch the local SafeGuard web workspace using only Python's standard library."""
from __future__ import annotations

import argparse
from dataclasses import asdict
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import threading
import webbrowser

from dv_kbs_engine import QUESTION_BLOCKS, RULES, assess
from safeguard.scenarios import SCENARIOS

WEB = Path(__file__).resolve().parent / 'web'
STATIC = {'/': ('index.html', 'text/html; charset=utf-8'),
          '/style.css': ('style.css', 'text/css; charset=utf-8'),
          '/app.js': ('app.js', 'application/javascript; charset=utf-8')}
MAX_BODY = 16384


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *_args):
        # No request or scenario-answer logging.
        pass

    def send_bytes(self, status, body, content_type):
        self.send_response(status)
        self.send_header('Content-Type', content_type)
        self.send_header('Content-Length', str(len(body)))
        self.send_header('Cache-Control', 'no-store')
        self.send_header('X-Content-Type-Options', 'nosniff')
        self.send_header('Referrer-Policy', 'no-referrer')
        self.send_header('Content-Security-Policy', "default-src 'none'; script-src 'self'; style-src 'self'; connect-src 'self'; base-uri 'none'; frame-ancestors 'none'; form-action 'none'")
        self.end_headers()
        self.wfile.write(body)

    def send_json(self, status, value):
        self.send_bytes(status, json.dumps(value, ensure_ascii=False, allow_nan=False).encode('utf-8'),
                        'application/json; charset=utf-8')

    def same_host(self):
        port = self.server.server_address[1]
        return self.headers.get('Host') in {f'127.0.0.1:{port}', f'localhost:{port}'}

    def do_GET(self):
        if not self.same_host():
            return self.send_json(403, {'error': 'Local requests only.'})
        if self.path == '/api/knowledge':
            return self.send_json(200, {'questions': [asdict(q) for q in QUESTION_BLOCKS],
                'rules': list(RULES.values()), 'scenarios': SCENARIOS})
        if self.path not in STATIC:
            return self.send_json(404, {'error': 'Not found.'})
        file, content_type = STATIC[self.path]
        self.send_bytes(200, (WEB / file).read_bytes(), content_type)

    def do_POST(self):
        if not self.same_host() or self.headers.get('Origin', f'http://{self.headers.get("Host")}') != f'http://{self.headers.get("Host")}':
            return self.send_json(403, {'error': 'Local requests only.'})
        if self.path != '/api/assess':
            return self.send_json(404, {'error': 'Not found.'})
        if self.headers.get_content_type() != 'application/json':
            return self.send_json(415, {'error': 'Expected JSON.'})
        try:
            length = int(self.headers.get('Content-Length', '0'))
            if not 0 < length <= MAX_BODY:
                return self.send_json(413, {'error': 'Invalid request size.'})
            payload = json.loads(self.rfile.read(length))
            if not isinstance(payload, dict) or set(payload) != {'answers'}:
                raise ValueError('Invalid payload')
            result = assess(payload['answers'])
            return self.send_json(200, asdict(result))
        except (ValueError, TypeError, UnicodeError, RecursionError):
            return self.send_json(400, {'error': 'Invalid scenario answers. Check the selected options and ratings.'})


def create_server(port=8765):
    return ThreadingHTTPServer(('127.0.0.1', port), Handler)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--port', type=int, default=8765)
    parser.add_argument('--no-browser', action='store_true')
    args = parser.parse_args()
    with create_server(args.port) as server:
        url = f'http://127.0.0.1:{server.server_address[1]}'
        print(f'SafeGuard educational workspace: {url}\nPress Ctrl+C to stop.')
        if not args.no_browser:
            threading.Timer(0.3, lambda: webbrowser.open(url)).start()
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == '__main__':
    main()
