"""batches.py DIR - blind reading lists. Person, date and product names are hidden, both periods are mixed. key.json (id -> person, period) never goes to a reader."""
import json
import os
import random
import re
import sys
D = sys.argv[1]
P = json.load(open(D + '/panel.json'))
NAME = re.compile(r"\b(github\s+)?(co-?pilot|chat ?gpt|gpt-?[345][\w.]*|gpt|claude( code)?|codex|cursor|gemini|bard|opus|sonnet|haiku|fable|deepseek|qwen\w*|glm|kimi|grok|llama\w*|openai|anthropic|open ?code|antigravity|windsurf|cline|aider|bing chat|mythos|guanaco|vicuna|alpaca|turbo|mistral|mixtral|palm|glimmer|neon|astra|codeium|tabnine|ghostwriter|codewhisperer|replit)([ -]?v?\d+(\.\d+)*[a-z]?)?\b", re.I)
hide = lambda t: re.sub(r'\b(20[12]\d)\b', '[year]', re.sub(r'https?://\S+', '[link]', NAME.sub('[AI]', t)))
people = sorted(a for a, v in P.items() if len(v['2023']) >= 2 and len(v['2026']) >= 2)
random.seed(20261224); random.shuffle(people)
key, items = {}, []
for i, a in enumerate(people):
    for k in ('2023', '2026'):
        c = [hide(' '.join(x[4].split()))[:650] for x in P[a][k][:3]]
        items.append((i, a, k, c))


def write(name, rows):
    random.shuffle(rows)
    with open(f'{D}/{name}.txt', 'w') as f:
        for i, a, k, c in rows:
            pid = next((q for q, v in key.items() if v == [a, k]), None) or f'p{len(key) + 1:04}'
            key[pid] = [a, k]
            f.write(f'### {pid}\n' + ''.join(f'({n}) {t}\n' for n, t in enumerate(c, 1)) + '\n')


rest = [r for r in items if r[0] < 500]
random.shuffle(rest)
for b in range(0, len(rest), 100):
    write(f'batch{b // 100 + 1:02}', rest[b:b + 100])
json.dump(key, open(D + '/key.json', 'w'))
print(len(people), 'people;', len(key), 'profiles;', [(f, os.path.getsize(D + '/' + f) // 4000) for f in sorted(os.listdir(D)) if f.startswith(('pilot', 'batch'))], 'kTok')
