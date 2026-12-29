import json, subprocess, sys
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent
LOGS = ROOT / 'logs'

class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(ROOT), **kwargs)
    def _json(self, code, payload):
        data = json.dumps(payload, ensure_ascii=False).encode('utf-8')
        self.send_response(code)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.send_header('Content-Length', str(len(data)))
        self.end_headers()
        self.wfile.write(data)
    def do_GET(self):
        if self.path == '/api/logs':
            last = {}
            lp = LOGS / 'last_browse.json'
            if lp.exists():
                try: last = json.loads(lp.read_text(encoding='utf-8-sig'))
                except Exception: last = {}
            rows = []
            hp = LOGS / 'history.jsonl'
            if hp.exists():
                for ln in hp.read_text(encoding='utf-8-sig', errors='replace').splitlines():
                    if ln.strip():
                        try: rows.append(json.loads(ln))
                        except Exception: pass
            return self._json(200, {'last': last, 'history': rows[-100:]})
        if self.path == '/':
            self.path = '/dashboard.html'
        return super().do_GET()
    def do_POST(self):
        length = int(self.headers.get('Content-Length', '0'))
        body = json.loads(self.rfile.read(length) or b'{}')
        if self.path == '/api/browse':
            url = (body.get('url') or '').strip()
            if not url.startswith(('http://', 'https://')):
                return self._json(400, {'ok': False, 'error': 'Invalid URL'})
            proc = subprocess.run([sys.executable, 'upgrade_agent.py', '--browse', url], cwd=str(ROOT), capture_output=True, text=True, timeout=60)
            return self._json(200, {'ok': proc.returncode == 0, 'code': proc.returncode, 'stdout': proc.stdout[-2000:], 'stderr': proc.stderr[-1000:]})
        if self.path == '/api/batch':
            urls = [u.strip() for u in (body.get('urls') or []) if u.strip().startswith(('http://', 'https://'))]
            if not urls:
                return self._json(400, {'ok': False, 'error': 'No valid URLs'})
            LOGS.mkdir(exist_ok=True)
            bf = LOGS / 'batch_urls.txt'
            bf.write_text('\n'.join(urls) + '\n', encoding='utf-8')
            proc = subprocess.run([sys.executable, 'upgrade_agent.py', '--batch', str(bf)], cwd=str(ROOT), capture_output=True, text=True, timeout=180)
            return self._json(200, {'ok': proc.returncode == 0, 'code': proc.returncode, 'stdout': proc.stdout[-4000:], 'stderr': proc.stderr[-1000:]})
        return self._json(404, {'ok': False, 'error': 'Not found'})

if __name__ == '__main__':
    srv = ThreadingHTTPServer(('127.0.0.1', 8765), Handler)
    print('synapse-web running at http://127.0.0.1:8765')
    srv.serve_forever()
