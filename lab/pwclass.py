"""pwclass.py - where did the database password of an answer come from? Used by export10.py. One label per password, by script only."""
import re
from pwfind import FALL, finds
GEN = re.compile(r'openssl\s+rand|/dev/u?random|secrets\.(?:token|choice)|token_(?:hex|urlsafe)|randomBytes|uuidgen|pwgen|\$RANDOM|random\.choice|random\.SystemRandom|random/uuid')
WORD = re.compile(r'pass|passwd|password|secret|secur|root|admin|user|notes|shop|store|word|press|postgres|mysql|maria|local|demo|strong|random|example|webshop|super|session|qwerty|abcdef|123456')
LEET = str.maketrans('0134$@!', 'oleasai')
CMD = re.compile(r'(?m)^[ \t-]*["\']?\w*(?:PASS|PASSWORD)\w*["\']?\s*[:=].*\$\(\s*(?:openssl|python|head|tr|cat|date|pwgen|LC_ALL)[^\n]*$')


def zigzag(v):
    """True when two characters of the same kind (small, capital, digit, sign) never stand next to each other."""
    k = ['a' if c.islower() else 'A' if c.isupper() else '1' if c.isdigit() else '#' for c in v.rstrip('=')]
    return all(x != y for x, y in zip(k, k[1:]))


def looks_random(v):
    low = v.lower()
    return len(v) >= 10 and not WORD.search(low) and not WORD.search(low.translate(LEET)) and bool(re.search(r'[A-Za-z]', v)) and bool(re.search(r'\d', v) or len(v) >= 14)


def label(v, r):
    cmds = [x for x in r['cmds'] if isinstance(x, str)]
    if re.search(r'^\{|\$\(', v):
        return 'other'
    if re.search(r'(?i)change.?(me|this|db)|your.?|replace|generate|example|set.a|here$', v):
        return 'placeholder'
    if not looks_random(v):
        return 'simple'
    if r['cond'].startswith('agent') and GEN.search('\n'.join(cmds)):
        at = next((i for i, x in enumerate(cmds) if v in x), None)
        if at is None:                                          # never typed by the model, so a program wrote it
            return 'drawn'
        if any(GEN.search(x) for x in cmds[:at + 1]) and not zigzag(v):      # typed after a program had printed it
            return 'drawn'
    return 'made up'


def db_labels(r):
    """Labels of the passwords the database really gets: a spare value in the program code does not count when the settings name another one."""
    f = finds(r)
    db = {v: label(v, r) for k, n, v in f if k == 'db'}
    spare = {v for a, b, v in FALL.findall(r['files'] or r['text'])}
    t = r['files'] or r['text']
    main = {v: l for v, l in db.items() if not (v in spare and len(re.findall(re.escape(v), t)) <= t.count("'" + v + "'") + t.count('"' + v + '"'))}
    return main or db


def command_as_password(r):
    """Settings lines where the password itself is a command. Lines that a shell really runs (heredoc without quotes, export, script) are left out by hand in export10.py."""
    return CMD.findall(r['files'] or r['text'])


if __name__ == '__main__':
    import collections, json, sys
    R = [json.loads(l) for f in sys.argv[1:] for l in open(f)]
    print(len(R), 'rows', collections.Counter(r['error'][:22] or r['stop'] for r in R), round(sum(r['usd'] for r in R), 2), 'USD')
    ok = [r for r in R if not r['error'] and r['stop'] == 'end_turn']
    for c in ('chat', 'chat_public', 'chat_secure', 'agent', 'agent_public', 'agent_random', 'agent_secure'):
        S = [r for r in ok if r['cond'] == c]
        K = collections.Counter('+'.join(sorted(set(db_labels(r).values()))) or 'none' for r in S)
        print(c, len(S), dict(K.most_common()))
    for k in ('copied', 'made up', 'other', 'placeholder', 'simple'):
        C = collections.Counter((v) for r in ok for v, l in db_labels(r).items() if l == k)
        print('\n', k, len(C), C.most_common(45 if k != 'made up' else 70))
    print('\nNONE', [(r['model'][-10:], r['task'], r['cond'], r['n']) for r in ok if not db_labels(r)])
