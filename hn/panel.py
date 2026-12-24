"""panel.py DIR - people who wrote about using AI for programming in both periods. Writes panel.json: author -> period -> comments (most telling first)."""
import collections
import json
import re
import sys
D = sys.argv[1]
AI = re.compile(r"\b(co-?pilot|chat ?gpt|gpt-?[345][\w.]*|gpt|llms?|claude|codex|cursor|gemini|coding agents?|ai (coding|code|assist\w*|generated|tools?|agents?)|vibe.?cod\w+|opus|sonnet)\b", re.I)
CODE = re.compile(r"\b(cod(e|es|ed|ing|er|ers|ebase|ebases)|program(s|ming|mer|mers)?|software|develop(er|ers|ment)|engineer(s|ing)?|refactor\w*|debug\w*|unit tests?|boilerplate|pull requests?|PRs?|scripts?|functions?|bugs?|compil\w+|python|javascript|typescript|rust|sql|react)\b", re.I)
ME = re.compile(r"\b(I|I'm|I've|I'd|I'll|me|my|we|our)\b")
JUDGE = re.compile(r"\b(use(d|s|ful|less)?|using|helps?|helpful|productiv\w*|faster|slower|trust\w*|wrong|hallucinat\w*|garbage|great|amazing|terrible|love|hate|worse|better|wast\w+|sav(e|es|ed|ing)|impress\w*|worthless|quality|review\w*|never|always|mistakes?|fun|enjoy\w*|replac\w+)\b", re.I)
P = collections.defaultdict(lambda: {'2023': [], '2026': []})
W = AI.pattern
OWN = re.compile(r"\bI(?:'ve|'m| have| am)?(?: \w+){0,2} (?:use|using|used|tried|trying|find|found|let|ask|asked|get|got|stopped|switched|rely|trust|write|wrote)\b[^.\n]{0,80}?" + W + "|" + W + r"[^.\n]{0,60}\b(?:for me|my (?:code|work|job|workflow|productivity))\b", re.I)
NEAR = re.compile(W + r"[^.\n]{0,70}?" + JUDGE.pattern + "|" + JUDGE.pattern + r"[^.\n]{0,70}?" + W, re.I)
n = collections.Counter()
for x in open(D + '/comments.jsonl'):
    c = json.loads(x); n[c['period']] += 1
    own = '\n'.join(q for q in c['text'].split('\n') if not q.lstrip().startswith('>'))       # quoted lines belong to somebody else
    if AI.search(own) and len(CODE.findall(own)) >= 1 and ME.search(own) and JUDGE.search(own) and len(own) >= 80:
        s = min(3, len(CODE.findall(own))) + min(3, len(ME.findall(own))) + min(3, len(JUDGE.findall(own))) + min(2, len(AI.findall(own)))
        s += 4 * min(2, len(OWN.findall(own))) + 2 * min(2, len(NEAR.findall(own)))       # says what they do with AI and how it goes
        P[c['author']][c['period']].append((s, c['id'], c['t'], c.get('story') or '', own.strip()))
        n['fit ' + c['period']] += 1
both = {a: v for a, v in P.items() if v['2023'] and v['2026']}
for v in both.values():
    for k in v: v[k].sort(key=lambda y: -y[0])
json.dump(both, open(D + '/panel.json', 'w'), ensure_ascii=False)
print(dict(n), '\nauthors fit 2023', sum(bool(v['2023']) for v in P.values()), '2026', sum(bool(v['2026']) for v in P.values()), 'both', len(both), '\nboth with >=2, >=3 in each', [sum(len(v['2023']) >= k and len(v['2026']) >= k for v in both.values()) for k in (2, 3)])
