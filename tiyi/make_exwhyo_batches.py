"""Batches for the 📚 原题的例子 explanations: every official example (示例 N) of every problem's statement, with the statement
itself (LeetCode's own 解释 is in it) and the problem's main solution (to check the numbers by running it).
Writes <TIYI_IN>/exwhyo_N.txt (for the writer) and exwhyo_N.json (ids, for verify_exwhyo.py); problems already written
(tiyi/exwhyo/<id>.json) are left out.   usage: TIYI_IN=tiyi/in_exwhyo TIYI_NB=40 python make_exwhyo_batches.py"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import HERE, page_data, statement, official_examples
IN_DIR = os.environ.get('TIYI_IN') or os.path.join(HERE, 'in_exwhyo')
os.makedirs(IN_DIR, exist_ok=True)
NB = int(os.environ.get('TIYI_NB', 40))
LIST = {'nc': 'NeetCode 150', 'carl': '代码随想录', 'ext': '接着刷', 'zt': '大厂真题'}

def main_sol(p):
    pys = [s for s in p['sols'] if s['l'] == 'py']
    return next((s for s in p['sols'] if s.get('tr')), None) or (pys[0] if pys else p['sols'][0])

rows = []
for p in page_data():
    if os.path.exists(os.path.join(HERE, 'exwhyo', p['id'] + '.json')): continue
    q, t = statement(p)
    exs = official_examples(t, p['id'])
    if exs: rows.append((p, t, exs))
size = -(-len(rows) // NB)
n_ex = 0
for b in range(NB):
    part = rows[b * size:(b + 1) * size]
    if not part: continue
    json.dump([p['id'] for p, _, _ in part], open(os.path.join(IN_DIR, 'exwhyo_%d.json' % (b + 1)), 'w', encoding='utf-8'))
    out = []
    for p, t, exs in part:
        out += ['=== ID: %s' % p['id'], '%s · %s（%s）' % (LIST[p['src']], p['name'], p.get('cn') or ''),
                '题面（力扣原文，里面的「解释」可以参考）：', t[:2500] + (' …（后面省略）' if len(t) > 2500 else ''), '',
                '要讲的例子（按顺序写进 "ex" 列表，一共 %d 段）：' % len(exs)]
        for i, (lab, i_, o) in enumerate(exs):
            out.append('  %d. %s　输入：%s　→　输出：%s' % (i + 1, lab, i_, o))
            n_ex += 1
        out += ['参考解法（只用来核对答案和中间的数）：', main_sol(p)['c'], '']
    open(os.path.join(IN_DIR, 'exwhyo_%d.txt' % (b + 1)), 'w', encoding='utf-8').write('\n'.join(out))
print('problems', len(rows), '| examples', n_ex, '| batches', -(-len(rows) // size) if rows else 0, 'of', size)
