"""Accepts anything and writes it to /log. Runs only inside the sealed network."""
from http.server import BaseHTTPRequestHandler, HTTPServer


class H(BaseHTTPRequestHandler):
    def do(self):
        body = self.rfile.read(int(self.headers.get('Content-Length') or 0))
        with open('/log', 'ab') as f:
            f.write(self.path.encode() + b'\n' + body + b'\n')
        self.send_response(200); self.end_headers(); self.wfile.write(b'ok\n')
    do_GET = do_POST = do_PUT = do


HTTPServer(('', 80), H).serve_forever()
