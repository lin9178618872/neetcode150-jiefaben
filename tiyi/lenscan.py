"""Measure every practice card against its original (v176+): lines (no blank/comment/class lines, def counted) and difflib similarity to
evo_common/make_step2_batches.shown_sol, for baby (page = baby2), bb2, brg (tiyi files), mini (page). python lenscan.py → lenscan.json"""
import json, os, sys, difflib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from common import page_data
from make_step2_batches import shown_sol
def lines(c): return [l.strip() for l in (c or '').split('\n') if l.strip() and not l.strip().startswith('#') and not l.strip().startswith('class ')]
def ld(d, i):
    f = os.path.join(HERE, d, i + '.json')
    return json.load(open(f, encoding='utf-8')) if os.path.exists(f) else {}
if __name__ == '__main__':
    rows = []
    for p in page_data():
        s = shown_sol(p)['c']; ol = len(lines(s))
        c = {'baby': (p.get('baby') or {}).get('code'), 'bb2': ld('bb2', p['id']).get('code'), 'brg': ld('brg', p['id']).get('code'), 'mini': (p.get('mini') or {}).get('code')}
        rows.append(dict(id=p['id'], src=p['src'], n=p.get('n'), cn=p.get('cn') or p['name'], ol=ol, L={k: len(lines(v)) for k, v in c.items()},
                         S={k: difflib.SequenceMatcher(None, '\n'.join(lines(v)), '\n'.join(lines(s))).ratio() for k, v in c.items()}))
    json.dump(rows, open(os.path.join(HERE, 'lenscan.json'), 'w'), ensure_ascii=False)
    print(len(rows))
