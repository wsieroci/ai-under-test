"""export.py DIR OUT.csv - one row per person, no names, no comment ids, no text. second_* = label of the second reader (another pass, same rules)."""
import csv
import glob
import json
import random
import sys
D, out = sys.argv[1:3]


def lines(pat):
    r = {}
    for f in sorted(glob.glob(D + pat)):
        for l in open(f):
            if l.strip():
                i, s, u, e = [x.strip() for x in l.split('|', 3)]; r[i] = (s, u)
    return r


A, B = lines('/batch*.C.txt'), lines('/batch0[34].D.txt')
for f in glob.glob(D + '/round1/batch*.A.json'):
    if not f.endswith(('batch03.A.json', 'batch04.A.json')):       # those two slipped by some lines and were read again (D)
        B.update({k: tuple(v) for k, v in json.load(open(f)).items()})
P = {}
for i, (a, k) in json.load(open(D + '/key.json')).items():
    P.setdefault(a, {})[k] = i
rows = [[*(A[v[y]][d] for d in (0, 1) for y in ('2023', '2026')), *(B[v[y]][d] if v[y] in B else '' for d in (0, 1) for y in ('2023', '2026'))] for v in P.values()]
random.Random(99).shuffle(rows)
with open(out, 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['person', 'opinion_2023', 'opinion_2026', 'use_2023', 'use_2026', 'second_opinion_2023', 'second_opinion_2026', 'second_use_2023', 'second_use_2026'])
    w.writerows([n, *r] for n, r in enumerate(rows, 1))
print(len(rows), 'people, second labels for', len(B), 'profiles')
