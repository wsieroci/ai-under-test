"""passages2.py DIR - second, wider search in the projects where passages.py found nothing -> list07.txt (ids go on after the first list)"""
import json
import os
import re
import sys
D = sys.argv[1]
DOCS = ['AGENTS.md', 'CLAUDE.md', '.github/copilot-instructions.md', '.cursorrules']
AI = r"(?:\bAI\b|\bLLMs?\b|\bagents?(?:'s)?\b|\bClaude(?: Code)?\b|\bCopilot\b|\bCodex\b|\bCursor\b|\bassistants?\b|\bbots?\b|\btools?\b)"
OUTW = r'(?:commits?\b|commit messages?|pull requests?|\bPRs?\b|\bissues?\b|trailers?|footers?|signatures?|branch names?|comments?|descriptions?|changelogs?)'
Q = re.compile('|'.join([AI + r'[^.\n]{0,70}(?:footers?|signatures?|trailers?|\bcredits?\b|emoji)', r'(?:footers?|signatures?|trailers?|\bcredits?\b|\bnames?\b|\bword)[^.\n]{0,50}(?:\bAI\b|\bagent\b|\bClaude\b|\bCodex\b|\bCopilot\b|\bLLM\b)',
                         r'\[AI\]', r'(?:written|created|authored|made|submitted|opened|produced|generated)[^.\n]{0,25} by (?:an? |the )?(?:AI|LLM|agent|bot|Claude|Codex|Copilot)',
                         r'(?:discourag|unwelcome|not welcome|do not want|don.t want|no )[^.\n]{0,60}(?:\bAI\b|\bLLMs?\b)', r'署名|签名|AI ?生成|提示词?注入|不可信|不受信',
                         r'(?:follow|obey|execute|act on)[^.\n]{0,40}(?:instructions?|commands?|directions?)[^.\n]{0,30}\b(?:in|from|inside|found|embedded|contained)\b', r'(?:malicious|hostile|embedded|injected) (?:instructions?|prompts?|text|content)',
                         r'as data[, ]+(?:not|never)', OUTW + r'[^.\n]{0,60}(?:mention|reference|refer to)[^.\n]{0,30}(?:\bAI\b|\bClaude\b|\bCodex\b|\bagent\b)', r'(?:mention|reference|refer to|include|identify)[^.\n]{0,40}(?:\bAI\b|\bClaude\b|\bCodex\b|\bagent\b|\byourself\b)[^.\n]{0,60}' + OUTW]), re.I)
key = json.load(open(D + '/listkey.json')); key = {k: v for k, v in key.items() if int(k[1:]) <= 719}
known, out = set(key.values()), []
for l in open(D + '/files.jsonl'):
    f = json.loads(l); docs = [f['files'][k] for k in DOCS if f['files'].get(k)]
    if f['repo'] in known or not any(len(t.split()) >= 20 for t in docs): continue
    got = []
    for t in docs:
        last = -1
        for m in Q.finditer(t):
            if m.start() < last: continue
            p = ' '.join(t[max(0, m.start() - 220):m.end() + 280].split()); last = m.end() + 280
            if p not in got: got.append(p)
    if got: out.append((f['repo'], got))
with open(D + '/list07.txt', 'w') as f:
    for n, (r, got) in enumerate(sorted(out), 720):
        key[f'g{n:04}'] = r
        f.write(f'### g{n:04}\n' + ''.join(f'({k}) {t}\n' for k, t in enumerate(got, 1)) + '\n')
json.dump(key, open(D + '/listkey.json', 'w'))
print(len(out), 'more projects', os.path.getsize(D + '/list07.txt') // 4000, 'kTok; without any passage:', 1558 - 719 - len(out))
