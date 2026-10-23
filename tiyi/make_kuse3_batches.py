"""Batches for the step-by-step of each 题目例子 (wx) of ⭐ 关键行的用法: per problem its ★ lines with 什么情况用 and the example.
Writes <TIYI_IN>/kuse3_N.txt and kuse3_N.json; problems already written (tiyi/kuse3/<id>.json) are left out.
usage: TIYI_IN=tiyi/in_kuse3 TIYI_NB=40 python make_kuse3_batches.py"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import HERE, page_data
IN_DIR = os.environ.get('TIYI_IN') or os.path.join(HERE, 'in_kuse3')
os.makedirs(IN_DIR, exist_ok=True)
NB = int(os.environ.get('TIYI_NB', 40))
def key_sol(p): return next((s for s in p.get('sols', []) if s.get('key')), None)
rows = [p for p in page_data() if key_sol(p) and all(x.get('wx') for x in (key_sol(p).get('kx') or [{}]))
        and not os.path.exists(os.path.join(HERE, 'kuse3', p['id'] + '.json'))]
size = -(-len(rows) // NB) if rows else 1
for b in range(NB):
    part = rows[b * size:(b + 1) * size]
    if not part: continue
    json.dump([p['id'] for p in part], open(os.path.join(IN_DIR, 'kuse3_%d.json' % (b + 1)), 'w', encoding='utf-8'))
    out = []
    for p in part:
        s = key_sol(p); lines = s['c'].split('\n')
        out += ['=== ID: %s' % p['id'], '题目：%s（%s）' % (p['name'], p.get('cn') or '')]
        for j, (k, x) in enumerate(zip(s['key'], s['kx'])):
            out += ['例子 %d —— 关键行：%s' % (j + 1, (lines[k['l'] - 1] if k['l'] <= len(lines) else '').strip()),
                    '  什么情况用：' + x['when'], '  题目例子：' + x['wx']]
        out.append('')
    open(os.path.join(IN_DIR, 'kuse3_%d.txt' % (b + 1)), 'w', encoding='utf-8').write('\n'.join(out))
print('problems', len(rows), '| batches', -(-len(rows) // size) if rows else 0, 'of', size)
