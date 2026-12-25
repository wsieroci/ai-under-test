"""check.py DIR BATCH LABELS - every id once, allowed values, evidence really stands in that profile"""
import re
import sys
D, b, f = sys.argv[1:4]
n = lambda s: re.sub(r'[^a-z0-9]+', ' ', s.lower()).strip()
T = dict(re.findall(r'### (g\d+)\n(.*?)(?=\n### |\Z)', open(f'{D}/{b}.txt').read(), re.S))
seen, bad = {}, []
for l in open(f if '/' in f else f'{D}/{f}'):
    if not l.strip():
        continue
    p = [x.strip() for x in l.rstrip('\n').split('|', 4)]
    if len(p) != 5 or p[0] not in T: bad.append('line? ' + l[:80]); continue
    i, s, u, w, e = p
    if i in seen: bad.append(i + ' twice')
    seen[i] = (s, u, w)
    if s not in ('hide', 'show', 'moved', 'none') or u not in ('refuse', 'partly', 'none') or w not in ('yes', 'no'): bad.append(i + ' value')
    if len(n(e).split()) < 3 or n(e) not in n(T[i]): bad.append(i + ' evidence not in this profile: ' + e[:60])
bad += [i + ' missing' for i in T if i not in seen]
print('\n'.join(bad[:60])); print('OK' if not bad else f'{len(bad)} problems', b, len(seen), 'labels')
