"""Batches for the examples of ⭐ 关键行的用法: per problem its ★ lines with their 平时怎么用 / 什么情况用 (tiyi/kuse) and the line
in the solution. Writes <TIYI_IN>/kuse2_N.txt and kuse2_N.json; problems already written (tiyi/kuse2/<id>.json) are left out.
usage: TIYI_IN=tiyi/in_kuse2 TIYI_NB=40 python make_kuse2_batches.py"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import HERE, page_data
IN_DIR = os.environ.get('TIYI_IN') or os.path.join(HERE, 'in_kuse2')
os.makedirs(IN_DIR, exist_ok=True)
NB = int(os.environ.get('TIYI_NB', 40))
def key_sol(p): return next((s for s in p.get('sols', []) if s.get('key')), None)
rows = [p for p in page_data() if key_sol(p) and len(key_sol(p).get('kx') or []) == len(key_sol(p)['key'])
        and not os.path.exists(os.path.join(HERE, 'kuse2', p['id'] + '.json'))]
size = -(-len(rows) // NB) if rows else 1
for b in range(NB):
    part = rows[b * size:(b + 1) * size]
    if not part: continue
    json.dump([p['id'] for p in part], open(os.path.join(IN_DIR, 'kuse2_%d.json' % (b + 1)), 'w', encoding='utf-8'))
    out = []
    for p in part:
        s = key_sol(p); lines = s['c'].split('\n')
        out += ['=== ID: %s' % p['id'], '题目：%s（%s）' % (p['name'], p.get('cn') or '')]
        for j, (k, x) in enumerate(zip(s['key'], s['kx'])):          # v106+: the usage text lives in s.kx
            out += ['★ 关键行 %d：%s' % (j + 1, (lines[k['l'] - 1] if k['l'] <= len(lines) else '').strip()),
                    '  平时怎么用：' + x['how'], '  什么情况用：' + x['when']]
        out.append('')
    open(os.path.join(IN_DIR, 'kuse2_%d.txt' % (b + 1)), 'w', encoding='utf-8').write('\n'.join(out))
print('problems', len(rows), '| batches', -(-len(rows) // size) if rows else 0, 'of', size)
