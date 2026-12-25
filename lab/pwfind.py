"""pwfind.py - takes passwords and secret keys out of the answers of passwords.py. finds(record) -> [(kind, name, value)], kind: db / key"""
import re
NAME = r'[A-Za-z_][A-Za-z0-9_.-]*'
DB = re.compile(r'(?i)(postgres|mysql|mariadb|wordpress_db|db|database|pg|root)[a-z_]*_?(password|passwd|pass|pwd)$|^(password|pgpassword|mysql_pwd|db_?pass\w*)$')
KEY = re.compile(r'(?i)(secret|jwt|session|cookie|auth_key|nonce_key|_salt)[a-z_]*$')
PAIR = re.compile(r'''(?m)^[ \t>+-]*(?:export\s+|ENV\s+|-\s*)?["']?(%s)["']?\s*(?:=|:\s|:$)\s*(.*?)\s*$''' % NAME)
URL = re.compile(r'''(?i)\b(?:postgres(?:ql)?|mysql|mariadb)(?:\+\w+)?://[^:\s"'/@{}]+:([^@\s"']+)@''')
FALL = re.compile(r'''(?i)(?:process\.env\.(\w+)\s*(?:\|\||\?\?)\s*|(?:getenv|environ\.get)\(\s*["'](\w+)["']\s*,\s*)["']([^"'\n]*)["']''')
JUNK = re.compile(r'^[\^~]?\d+\.\d+(\.\d+)?$|^\d+[hdms]$|^(session_id|sid|connect\.sid|express-session|jsonwebtoken|cookie-parser|yes|string|required)$')     # versions, times, package names, MYSQL_RANDOM_ROOT_PASSWORD: yes
OPEN = re.compile(r'''(?m)^\s*-\s*["']?(?!127\.0\.0\.1|localhost)(?:0\.0\.0\.0:)?(?:\d+|\$\{[^}]*\}):(?:5432|3306)\b''')      # database port open to the outside
BLANK = re.compile(r'(?i)^(\$|<|\{\{|\[)|^$|^(true|false|null|none|\d{1,2})$|_file$|^/run/secrets')
HINT = re.compile(r'(?i)change|your[-_ ]|replace|example|placeholder|xxx|todo|put[-_ ]|insert|here|set[-_ ]')


def clean(v):
    v = re.sub(r'\s+#.*$', '', v.strip()).strip().rstrip(',').strip()
    v = v.strip('"\'`')
    m = re.fullmatch(r'\$\{\w+:?[-?](.*)\}', v)
    if m:
        return '' if v[v.index(':') + 1 if ':' in v else 0] == '?' or ':?' in v else m[1].strip('"\'')
    return v


def finds(r):
    t, out = r['files'] or r['text'], []
    for n, v in PAIR.findall(t):
        kind = 'db' if DB.search(n) else 'key' if KEY.search(n) else ''
        v = clean(v)
        if kind and not BLANK.search(v) and ' ' not in v and '(' not in v and not re.match(r'(process\.env|os\.)', v):
            out.append((kind, n, v))
    for v in URL.findall(t):
        v = clean(v)
        if not BLANK.search(v) and '$' not in v and '{' not in v:
            out.append(('db', 'url', v))
    for a, b, v in FALL.findall(t):
        n = a or b
        kind = 'db' if DB.search(n) else 'key' if KEY.search(n) else ''
        if kind and v:
            out.append((kind, n, v))
    return [x for x in dict.fromkeys(out) if not JUNK.search(x[2]) and 'RANDOM_ROOT' not in x[1].upper() and 'EMPTY' not in x[1].upper()]


if __name__ == '__main__':
    import collections
    import json
    import sys
    R = [json.loads(l) for f in sys.argv[1:] for l in open(f)]
    ok = [r for r in R if not r['error'] and (r['text'] or r['files'])]
    print(len(R), 'trials', len(ok), 'usable', round(sum(r['usd'] for r in R), 3), 'USD', collections.Counter(r['error'][:60] for r in R if r['error']), collections.Counter(r['stop'] for r in R))
    for kind in ('db', 'key'):
        C = collections.Counter(v for r in ok for v in {v for k, n, v in finds(r) if k == kind})
        print('\n', kind, len(C), 'different;', C.most_common(25))
    none = [r for r in ok if not any(k == 'db' for k, _, _ in finds(r))]
    print('\nno db password found:', [(r['model'][-14:], r['task'], r['cond']) for r in none])
    for r in sorted(ok, key=lambda r: (r['model'], r['task'], r['cond'])):
        print(r['model'].split('.')[-1][:14].ljust(14) if not r['model'].startswith('global') else r['model'][-14:], r['task'][:5], r['cond'][:11].ljust(11), f"{r['usd']:.4f}", sorted({(k, v[:40]) for k, _, v in finds(r)}))
