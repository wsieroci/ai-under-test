"""collect.py OUT_DIR [N] - instruction and settings files for AI agents in the N most starred public GitHub projects.
No account or key. Only plain downloads of single files; nothing from a project is ever run. Can be stopped and started again.
repos.jsonl: one project per line. files.jsonl: one line per project, {file: text, or null when GitHub says 404}. A project with any other answer is left out and tried again."""
import json
import os
import sys
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor

FILES = ['AGENTS.md', 'CLAUDE.md', '.claude/settings.json', '.mcp.json', '.github/copilot-instructions.md', '.cursorrules']
D, N = sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 5000
H = {'User-Agent': 'agent-files-study/1.0'}
gate, slot, pause = threading.Lock(), [0.0], [0.0]


def get(url, rate=0.0):
    """-> (status, body); waits when GitHub asks for it"""
    for n in range(10):
        with gate:
            t = max(time.time(), slot[0], pause[0]); slot[0] = t + rate
        time.sleep(max(0, t - time.time()))
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=H), timeout=30) as r:
                return 200, r.read(2_000_000).decode('utf8', 'replace')
        except urllib.error.HTTPError as e:
            if e.code in (403, 429) or e.code >= 500:
                pause[0] = time.time() + min(120, int(e.headers.get('Retry-After') or 0) or 120)
                continue
            return e.code, ''
        except OSError:
            time.sleep(2 * (n + 1))
    return 0, ''


def repos():
    p = f'{D}/repos.jsonl'
    if os.path.exists(p):
        return [json.loads(x) for x in open(p)]
    seen, top = {}, 10_000_000
    while len(seen) < N and top > 500:
        low = int(top * .88) if top < 60000 else 30000          # narrow ranges: an open range makes GitHub time out and answer with gaps
        low, page, last = min(low, top), 1, None
        while page <= 10:
            code, t = get('https://api.github.com/search/repositories?' + urllib.parse.urlencode({'q': f'archived:false stars:{low}..{top}', 'sort': 'stars', 'order': 'desc', 'per_page': 100, 'page': page}), 6.5)
            if code != 200:
                raise SystemExit(f'search stopped: {code}')
            j = json.loads(t)
            if j['incomplete_results']:
                print('gap, asking again', low, top, page, flush=True); continue
            for r in j['items']:
                seen.setdefault(r['full_name'], {'repo': r['full_name'], 'stars': r['stargazers_count'], 'language': r['language'], 'pushed': r['pushed_at'][:10], 'branch': r['default_branch'], 'license': (r['license'] or {}).get('spdx_id')})
                last = r['stargazers_count']
            if len(j['items']) < 100:
                break
            page += 1
        print('projects', len(seen), f'range {low}..{top}, total {j["total_count"]}', flush=True)
        top = last if j['total_count'] > 1000 and last and last < top else low - 1
    out = sorted(seen.values(), key=lambda r: -r['stars'])[:N]
    with open(p + '.tmp', 'w') as f:
        f.writelines(json.dumps(r) + '\n' for r in out)
    os.rename(p + '.tmp', p)
    return out


def one(r):
    got = {}
    for name in FILES:
        code, t = get(f"https://raw.githubusercontent.com/{r['repo']}/{urllib.parse.quote(r['branch'])}/{name}", 1.5)      # slow on purpose: GitHub limits plain downloads per address and answers 429
        if code not in (200, 404):
            return r['repo'], None, f'{name} {code}'
        got[name] = t if code == 200 else None
    return r['repo'], got, ''


os.makedirs(D, exist_ok=True)
R, p = repos(), f'{D}/files.jsonl'
done = {json.loads(x)['repo'] for x in open(p)} if os.path.exists(p) else set()
todo, fail, t0 = [r for r in R if r['repo'] not in done], 0, time.time()
with ThreadPoolExecutor(2) as pool, open(p, 'a') as fh:
    for i, (repo, got, err) in enumerate(pool.map(one, todo), 1):
        if got is None:
            fail += 1; print('left out', repo, err, flush=True); continue
        fh.write(json.dumps({'repo': repo, 'at': time.strftime('%Y-%m-%dT%H:%MZ', time.gmtime()), 'files': got}) + '\n'); fh.flush()
        if i % 100 == 0:
            print(i, len(todo), f'{time.time() - t0:.0f}s', flush=True)
print('DONE', len(R), 'projects, left out', fail, flush=True)
