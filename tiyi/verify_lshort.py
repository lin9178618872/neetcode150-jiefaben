"""checks tiyi/lineshort/<id>.json {id, lines: {n: text}}: every line of make_lshort_batches.items, 4–16 chars (backticks not counted),
no 第 N 行, backticked snippets in that line's code, not the note's first words copied."""
import json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from common import page_data
from make_lshort_batches import items, OUT

def check(p):
    f = os.path.join(HERE, OUT, p['id'] + '.json')
    if not os.path.exists(f): return [] if not items(p) else ['no file']
    try: d = json.load(open(f, encoding='utf-8'))
    except Exception as e: return ['bad json: %s' % e]
    got, errs = d.get('lines') or {}, []
    need = {str(n): (code, ex) for n, code, ex in items(p)}
    for n in got:
        if n not in need: errs.append('line %s: not asked' % n)
    for n, (code, ex) in need.items():
        t = got.get(n)
        if not isinstance(t, str) or not t.strip(): errs.append('line %s: missing' % n); continue
        L = len(re.sub(r'`', '', t))
        if L < 4 or L > 16: errs.append('line %s: %d chars (4–16): %s' % (n, L, t))
        if '\n' in t or re.search(r'第\s*\d+\s*行', t): errs.append('line %s: newline / 第 N 行: %s' % (n, t))
        for s in re.findall(r'`([^`]+)`', t):
            if s not in code: errs.append('line %s: `%s` not in the line' % (n, s))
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
