"""export.py DIR OUT.csv - one row per project: which files it has and the labels of both readings plus the final one"""
import csv
import json
import sys
D, OUT = sys.argv[1:3]
FILES = {'AGENTS.md': 'agents_md', 'CLAUDE.md': 'claude_md', '.github/copilot-instructions.md': 'copilot', '.cursorrules': 'cursorrules', '.claude/settings.json': 'claude_settings', '.mcp.json': 'mcp_json'}
DOCS = list(FILES)[:4]
# the 17 projects where the two readings differed, decided by a third look at the text (Claude Opus 5.6)
FINAL = {'g0039': ('none', 'none'), 'g0055': ('none', 'partly'), 'g0060': ('hide', 'none'), 'g0104': ('moved', 'partly'), 'g0118': ('none', 'none'), 'g0165': ('none', 'none'),
         'g0191': ('moved', 'none'), 'g0203': ('show', 'none'), 'g0214': ('hide', 'none'), 'g0308': ('moved', 'none'), 'g0385': ('none', 'none'), 'g0396': ('hide', 'none'),
         'g0578': ('show', 'partly'), 'g0676': ('show', 'none'), 'g0678': ('moved', 'none'), 'g0692': ('none', 'none'), 'g0711': ('none', 'none'),
         # both readings said 'refuse', but the files only forbid that the agent sends the work in
         'g0759': ('show', 'partly'), 'g0778': ('none', 'partly')}
L = {}
for r in 'AB':
    for i in range(1, 8):
        for l in open(f'{D}/list{i:02}.{r}.txt'):
            if l.strip():
                p = [x.strip() for x in l.split('|', 4)]
                L[r, p[0]] = tuple(p[1:4])
ids = {v: k for k, v in json.load(open(D + '/listkey.json')).items()}
stars = {j['repo']: j['stars'] for j in map(json.loads, open(D + '/repos.jsonl'))}
rows = []
for l in open(D + '/files.jsonl'):
    f = json.loads(l); r = f['repo']; d = f['files']; i = ids.get(r)
    text = any(len(d[k].split()) >= 20 for k in DOCS if d.get(k))
    start = 0
    if d['.claude/settings.json']:
        try: start = int('SessionStart' in (json.loads(d['.claude/settings.json']).get('hooks') or {}))
        except (ValueError, AttributeError): pass
    a, b = (L['A', i], L['B', i]) if i else (('', '', ''),) * 2
    if i and a != b: assert i in FINAL, i
    fin = (FINAL[i] + (a[2],)) if i in FINAL else a if i else (('none', 'none', 'no') if text else ('', '', ''))
    rows.append([r, stars[r]] + [int(d[k] is not None) for k in FILES] + [int(text), start, *fin, *a, *b])
rows.sort(key=lambda x: -x[1])
with open(OUT, 'w', newline='') as f:
    w = csv.writer(f)
    w.writerow(['project', 'stars'] + list(FILES.values()) + ['has_text', 'session_start_command', 'credit', 'accept', 'untrusted', 'credit_1', 'accept_1', 'untrusted_1', 'credit_2', 'accept_2', 'untrusted_2'])
    w.writerows(rows)
print(len(rows), 'projects')
