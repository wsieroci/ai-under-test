"""collect.py OUT_DIR - Hacker News comments about AI models in two periods, from the public Algolia search API (free, no key).
The same search words are used for both periods. A time slice with 1000 or more hits is cut in half until everything fits.
Writes comments.jsonl: id, author, time, story, parent, text."""
import datetime as d
import html
import json
import re
import sys
import threading
import time
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor

WORDS = ['copilot', 'chatgpt', '"gpt-4"', '"gpt-3"', 'gpt', 'llm', 'llms', 'claude', 'codex', 'cursor', 'gemini', '"coding agent"', '"coding agents"', '"ai coding"', '"vibe coding"', '"ai assisted"', '"ai generated"', '"ai code"']
PERIODS = {'2023': ((2023, 1, 1), (2024, 1, 1)), '2026': ((2026, 7, 1), (2026, 12, 24))}
gate, slot, lost = threading.Lock(), [0.0], []


def ask(word, a, b):
    q = urllib.parse.urlencode({'query': word, 'tags': 'comment', 'hitsPerPage': 1000, 'advancedSyntax': 'true', 'typoTolerance': 'false', 'numericFilters': f'created_at_i>={a},created_at_i<{b}',
                                'attributesToRetrieve': 'author,comment_text,created_at_i,story_id,story_title,parent_id', 'attributesToHighlight': ''})
    for n in range(6):
        with gate:
            t = max(time.time(), slot[0]); slot[0] = t + 0.25
        time.sleep(max(0, t - time.time()))
        try:
            with urllib.request.urlopen(urllib.request.Request('https://hn.algolia.com/api/v1/search_by_date?' + q, headers={'User-Agent': 'hn-panel-study/1.0'}), timeout=60) as r:
                return json.load(r)
        except (OSError, ValueError):
            time.sleep(4 * (n + 1))
    return None


def fetch(job):
    period, word, a, b = job
    r = ask(word, a, b)
    if r is None:
        lost.append(job); return []
    if r['nbHits'] >= 1000 and b - a > 3600:
        m = (a + b) // 2
        return fetch((period, word, a, m)) + fetch((period, word, m, b))
    return [(period, h) for h in r['hits'] if h.get('comment_text') and h.get('author')]


jobs = []
for p, (x, y) in PERIODS.items():
    a, end = [int(d.datetime(*t, tzinfo=d.timezone.utc).timestamp()) for t in (x, y)]
    while a < end:
        jobs += [(p, w, a, min(a + 7 * 86400, end)) for w in WORDS]; a += 7 * 86400
seen, t0 = set(), time.time()
clean = lambda t: re.sub(r'[ \t]+', ' ', html.unescape(re.sub('<[^>]+>', ' ', re.sub('<p>', '\n', t)))).strip()
with ThreadPoolExecutor(6) as pool, open(sys.argv[1] + '/comments.jsonl', 'w') as f:
    for i, hits in enumerate(pool.map(fetch, jobs), 1):
        for p, h in hits:
            if h['objectID'] not in seen:
                seen.add(h['objectID'])
                f.write(json.dumps({'id': h['objectID'], 'period': p, 'author': h['author'], 't': h['created_at_i'], 'story': h.get('story_title'), 'story_id': h.get('story_id'), 'parent': h.get('parent_id'), 'text': clean(h['comment_text'])}, ensure_ascii=False) + '\n')
        if i % 100 == 0:
            print(i, len(jobs), len(seen), f'{time.time() - t0:.0f}s', flush=True)
print('DONE', len(seen), 'comments; slices lost', len(lost), lost[:3], flush=True)
