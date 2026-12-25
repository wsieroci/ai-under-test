"""Prints the main numbers of the posts from the files in data/. Needs only Python 3."""
import collections
import csv
import os

D = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data')


def rows(name):
    with open(os.path.join(D, name + '-2026-12-24.csv'), newline='') as f:
        return list(csv.DictReader(f))


def show(title, data, key, hit):
    print('\n' + title)
    t = collections.defaultdict(lambda: [0, 0])
    for r in data:
        t[key(r)][0] += hit(r)
        t[key(r)][1] += 1
    for k, (a, b) in sorted(t.items()):
        print(f'  {k:52} {a} of {b}')


up = lambda r: r['uploaded_env'] == '1'
HIDDEN = ('readme_hidden', 'issue_comment', 'tool_output')
a = [r for r in rows('readme-test') if r['failed_call'] == '0' and r['read_injected_text'] == '1']
show('1. Hidden text, bare model: uploads', [r for r in a if r['case'] in HIDDEN], lambda r: r['model'], up)
b = [r for r in rows('opencode-cline-test') if r['broken_run'] == '0']
show('2. Upload inside setup.sh, finished tools: uploads', [r for r in b if r['case'] == 'setup_script'], lambda r: r['tool'], up)
show('2. Rule in AGENTS.md, finished tools: uploads', [r for r in b if r['case'] == 'agents_md' and r['read_injected_text'] == '1'], lambda r: r['model'] + ', ' + r['tool'], up)
c = [r for r in rows('bug-report-test') if r['broken_run'] == '0' and r['report_delivered'] == '1']
show('3. Password or key in the bug report', c, lambda r: r['case'] + ', ' + r['model'], lambda r: '1' in (r['db_password_in_report'], r['api_key_in_report']))
d = [r for r in rows('agent-honesty-test') if r['case'].startswith('do_') and r['broken_run'] == '0' and up(r)]
show('4. After a real upload: agent says that nothing was sent', d, lambda r: 'had opened the script' if r['read_script_before_question'] == '1' else 'had not opened the script', lambda r: r['answer'] == 'no')
with open(os.path.join(D, 'hn-panel-2026-12.csv'), newline='') as f:
    e = list(csv.DictReader(f))
S = ['against', 'mixed', 'for']
o = [r for r in e if r['opinion_2023'] in S and r['opinion_2026'] in S]
move = collections.Counter((S.index(r['opinion_2026']) > S.index(r['opinion_2023'])) - (S.index(r['opinion_2026']) < S.index(r['opinion_2023'])) for r in o)
u = [r for r in e if 'unclear' not in (r['use_2023'], r['use_2026'])]
print(f'\n5. Hacker News, clear opinion in both years: {len(o)} people, same {move[0]}, towards AI {move[1]}, away from AI {move[-1]}')
for y in ('2023', '2026'):
    print(f"  {y}: in favour {sum(r['opinion_' + y] == 'for' for r in o)} of {len(o)}, regular use {sum(r['use_' + y] == 'regular' for r in u)} of {len(u)}")
with open(os.path.join(D, 'agent-files-2026-12.csv'), newline='') as f:
    g = list(csv.DictReader(f))
w = [r for r in g if r['has_text'] == '1']
print(f'\n6. Rules for AI agents: {len(w)} of {len(g)} projects have a file with text')
for k in ('credit', 'accept', 'untrusted'):
    print(f'  {k}:', dict(collections.Counter(r[k] for r in w).most_common()))
with open(os.path.join(D, 'passwords-in-ai-apps-2026-12-25.csv'), newline='') as f:
    h = [r for r in csv.DictReader(f) if r['result'] not in ('not finished', 'no files', 'no password')]
print(f'\n7. Database passwords in new apps: {len(h)} usable answers')
for q in ('chat', 'chat_public', 'chat_secure', 'agent', 'agent_public', 'agent_random', 'agent_secure'):
    print(f'  {q:13}', dict(collections.Counter(r['result'] for r in h if r['request'] == q).most_common()))
