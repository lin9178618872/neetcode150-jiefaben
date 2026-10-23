"""Batches for 从热身小题到原题: the mini problem and its answer, and the original solution with its explanations and the
lines to hand out. Writes tiyi/in/evo_N.json (for verify_evo.py) and tiyi/in/evo_N.txt (for the writer)."""
import json, os, sys
IN_DIR = os.environ.get('TIYI_IN') or os.path.join(os.path.dirname(os.path.abspath(__file__)), 'in')   # batches of one list can go elsewhere
os.makedirs(IN_DIR, exist_ok=True)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import HERE, page_data
from evo_common import main_sol, need_lines
NB = int(os.environ.get('TIYI_NB', 20))
LIST = {'nc': 'NeetCode 150', 'carl': '代码随想录', 'ext': '接着刷', 'zt': '大厂真题'}
SEEDS = {'two-integer-sum', 'count-number-of-islands'}      # already written: the examples in README_evo.md
rows = []
for p in page_data():
    if p['id'] in SEEDS: continue
    m = json.load(open(os.path.join(HERE, 'mini', p['id'] + '.json'), encoding='utf-8'))
    card = json.load(open(os.path.join(HERE, 'out', p['id'] + '.json'), encoding='utf-8'))
    rows.append({'p': p, 'm': m, 'card': card, 's': main_sol(p)})
size = -(-len(rows) // NB)
for b in range(NB):
    part = rows[b * size:(b + 1) * size]
    json.dump([{'id': r['p']['id'], 'code': r['s']['c'], 'mini_code': r['m']['code']} for r in part],
              open(os.path.join(IN_DIR, 'evo_%d.json' % (b + 1)), 'w', encoding='utf-8'), ensure_ascii=False)
    out = []
    for r in part:
        p, m, s = r['p'], r['m'], r['s']
        lines, ex = s['c'].split('\n'), s.get('ex') or []
        out += ['=== ID: %s' % p['id'], '原题：%s · %s（%s）' % (LIST[p['src']], p['name'], p.get('cn') or ''),
                '原题题意：' + r['card']['one'],
                '热身小题：' + m['title'], '小题题目：' + m['ask'],
                '页面上已有的一句话「怎么用到原题」（你要写的是它的详细版）：' + m['bridge'],
                '热身小题的答案（%d 行）：' % len(m['code'].split('\n'))]
        out += ['%3d | %s' % (i + 1, ln) for i, ln in enumerate(m['code'].split('\n'))]
        out.append('原题解法（%s，%d 行；「⟶」后面是页面上这一行的解析）：' % ('Python' if s['l'] == 'py' else 'Java', len(lines)))
        out += ['%3d | %s%s' % (i + 1, ln, ('    ⟶ ' + ex[i]) if i < len(ex) and ex[i] else '') for i, ln in enumerate(lines)]
        out.append('要分的行（每行正好分一次：给 base 或某一步的 lines）：' + ', '.join(str(x) for x in need_lines(s['c'])))
        out.append('')
    open(os.path.join(IN_DIR, 'evo_%d.txt' % (b + 1)), 'w', encoding='utf-8').write('\n'.join(out))
json.dump([{'id': p['id'], 'code': main_sol(p)['c'], 'mini_code': json.load(open(os.path.join(HERE, 'mini', p['id'] + '.json'), encoding='utf-8'))['code']}
           for p in page_data() if p['id'] in SEEDS], open(os.path.join(IN_DIR, 'evo_seeds.json'), 'w', encoding='utf-8'), ensure_ascii=False)
print('problems', len(rows), '| batches', NB, 'of', size)
