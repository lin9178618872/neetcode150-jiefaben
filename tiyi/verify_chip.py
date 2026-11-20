"""checks tiyi/chipctx/<id>.json for the ids of a batch (or all with no arg): every (line, chip) of make_chip_batches.items, 6–32 chars,
backticked snippets in that line's code, not the line note copied, no 第 N 行."""
import json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from common import page_data
from make_chip_batches import items

def check(p):
    f = os.path.join(HERE, 'chipctx', p['id'] + '.json')
    if not os.path.exists(f): return ['no file']
    try: d = json.load(open(f, encoding='utf-8'))
    except Exception as e: return ['bad json: %s' % e]
    want, errs = items(p), []
    for k in ('sol', 'brg'):
        got = d.get(k) or {}
        need = {str(n): (code, ex, cs) for n, code, ex, cs in want[k]}
        for n in got:
            if n not in need: errs.append('%s line %s: not asked' % (k, n))
        for n, (code, ex, cs) in need.items():
            g = got.get(n) or {}
            for c in g:
                if c not in cs: errs.append('%s %s: extra chip %r' % (k, n, c))
            for c in cs:
                t = g.get(c)
                if not isinstance(t, str) or not t.strip(): errs.append('%s %s: missing %r' % (k, n, c)); continue
                L = len(re.sub(r'`', '', t))
                if L < 6 or L > 32: errs.append('%s %s %r: %d chars (6–32): %s' % (k, n, c, L, t))
                if '\n' in t: errs.append('%s %s %r: newline' % (k, n, c))
                if re.search(r'第\s*\d+\s*行', t): errs.append('%s %s %r: 第 N 行' % (k, n, c))
                for s in re.findall(r'`([^`]+)`', t):
                    if s not in code and s != c: errs.append('%s %s %r: `%s` not in the line' % (k, n, c, s))
                if len(t) >= 12 and t.strip('。') in ex: errs.append('%s %s %r: copied from the note' % (k, n, c))
    return errs

if __name__ == '__main__':
    P = {p['id']: p for p in page_data()}
    ids = json.load(open(sys.argv[1])) if len(sys.argv) > 1 else [i for i, p in P.items() if p['src'] in ('nc', 'carl', 'ext')]
    ok = 0
    for i in ids:
        e = check(P[i])
        if e: print(i, len(e), 'problems:', *e[:12], sep='\n  ')
        else: ok += 1
    print('通过 %d / %d' % (ok, len(ids)))
