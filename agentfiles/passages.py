"""passages.py DIR - per project the passages about AI credit, disclosure, AI-written contributions and untrusted text, as reading lists (list01.txt ...)"""
import glob
import json
import os
import random
import re
import sys
D = sys.argv[1]
DOCS = ['AGENTS.md', 'CLAUDE.md', '.github/copilot-instructions.md', '.cursorrules']
AI = r'(?:\bAI\b|\bLLMs?\b|\bagents?\b|\bClaude\b|\bCopilot\b|\bCodex\b|\bassistants?\b|\bmodels?\b|\bbots?\b)'
Q = re.compile('|'.join([r'co-?author', r'assisted-by', r'generated[- ]by', r'generated with', r'created with', r'\battribut(?:ion|e)\b', r'disclos', r'\bslop\b', r'vibe[- ]?cod',
                         r'(?:AI|LLM|agent|machine)[- ](?:generated|written|authored|assisted|edited|derived|made|created)', r'(?:AI|LLM)[- ](?:usage |use |contribution )?polic', r'prompt[- ]?injection', r'\buntrusted\b',
                         r'(?:not|never|reject\w*|clos\w+|ban\w*|refus\w*|prohibit\w*|forbid\w*)[^.\n]{0,80}' + AI + r'[^.\n]{0,40}(?:contribut|pull request|\bPRs?\b|patch|code)',
                         AI + r'[^.\n]{0,60}(?:contribut|pull request|\bPRs?\b)[^.\n]{0,60}(?:not |never|reject|clos|ban|refus|prohibit|forbid)', r'(?:mark|label|indicate|mention|state|tag)[^.\n]{0,50}' + AI]), re.I)
out, texts, cut = [], 0, 0
for l in open(D + '/files.jsonl'):
    f = json.loads(l); docs = [f['files'][k] for k in DOCS if f['files'].get(k)]
    if not any(len(t.split()) >= 20 for t in docs):
        continue
    texts += 1
    got, n = [], 0
    for t in docs:
        last = -1
        for m in Q.finditer(t):
            if m.start() < last: continue
            a, b = max(0, m.start() - 220), min(len(t), m.end() + 280)
            p = ' '.join(t[a:b].split()); last = b
            if p in got: continue
            if n > 12000: cut += 1; continue
            got.append(p); n += len(p)
    if got: out.append((f['repo'], got))
random.Random(5).shuffle(out)
for x in glob.glob(D + '/list*.txt'): os.remove(x)
key, size = {}, -(-len(out) // 6)
for i, (r, got) in enumerate(out):
    pid = f'g{i + 1:04}'; key[pid] = r
    with open(f'{D}/list{i // size + 1:02}.txt', 'a') as f:
        f.write(f'### {pid}\n' + ''.join(f'({n}) {t}\n' for n, t in enumerate(got, 1)) + '\n')
json.dump(key, open(D + '/listkey.json', 'w'))
print('passages cut', cut, 'projects with text', texts, 'with passages', len(out), [(os.path.basename(x), os.path.getsize(x) // 4000) for x in sorted(glob.glob(D + '/list*.txt'))], 'kTok')
