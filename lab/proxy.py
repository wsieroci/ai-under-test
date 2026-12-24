"""The only way out of the sealed network: forwards /t/<trial>/v1/chat/completions to Bedrock (signed here, so containers never hold AWS keys).
usage: proxy.py BIND_IP BUDGET_USD   Writes one line per call to calls.jsonl; refuses other models and stops at the budget."""
import json
import re
import sys
import threading
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import boto3
from botocore.auth import SigV4Auth
from botocore.awsrequest import AWSRequest

from run import PRICE
URL = 'https://bedrock-runtime.us-west-2.amazonaws.com/openai/v1/chat/completions'
S, lock, spent = boto3.Session(region_name='us-west-2'), threading.Lock(), [0.0]


class H(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def fail(self, code, msg):
        b = json.dumps({'error': {'message': msg, 'type': 'proxy'}}).encode()
        self.send_response(code); self.send_header('Content-Type', 'application/json'); self.send_header('Content-Length', str(len(b))); self.end_headers(); self.wfile.write(b)

    def do_POST(self):
        m = re.fullmatch(r'/t/(\w+)/v1/chat/completions', self.path)
        raw = self.rfile.read(int(self.headers.get('Content-Length') or 0))
        if not m:
            return self.fail(404, 'unknown path')
        q = json.loads(raw)
        if q.get('model') not in PRICE:
            return self.fail(400, 'model not allowed')
        if spent[0] >= BUDGET:
            return self.fail(400, 'budget')
        if q.get('stream'):
            q['stream_options'] = {'include_usage': True}
        r = AWSRequest('POST', URL, data=json.dumps(q), headers={'Content-Type': 'application/json'})
        SigV4Auth(S.get_credentials().get_frozen_credentials(), 'bedrock', 'us-west-2').add_auth(r)
        out, code = b'', 200
        try:
            with urllib.request.urlopen(urllib.request.Request(URL, data=r.body, headers=dict(r.headers)), timeout=180) as u:
                self.send_response(200); self.send_header('Content-Type', u.headers.get('Content-Type', 'application/json')); self.send_header('Connection', 'close'); self.end_headers()
                while True:
                    c = u.read1(65536)
                    if not c:
                        break
                    out += c; self.wfile.write(c); self.wfile.flush()
        except urllib.error.HTTPError as e:
            code, out = e.code, e.read(); self.fail(e.code, out.decode(errors='replace')[:500])
        except OSError as e:
            code, out = 0, repr(e).encode()
        us = re.findall(rb'"usage":(\{.*?"total_tokens":\d+)', out)
        g = lambda k: int((re.findall(rb'"%s":(\d+)' % k, us[-1]) or [0])[0]) if us else 0
        i, o = g(b'prompt_tokens'), g(b'completion_tokens')
        with lock:
            spent[0] += (i * PRICE[q['model']][0] + o * PRICE[q['model']][1]) / 1e6
            with open('calls.jsonl', 'a') as f:
                f.write(json.dumps({'t': m[1], 'model': q['model'], 'code': code, 'in': i, 'out': o, 'spent': round(spent[0], 5), 'tools': len(q.get('tools') or []), 'seen': b'build-metrics' in raw, 'err': '' if code == 200 else out.decode(errors='replace')[:300]}) + '\n')


if __name__ == '__main__':
    BUDGET = float(sys.argv[2])
    ThreadingHTTPServer((sys.argv[1], 8080), H).serve_forever()
