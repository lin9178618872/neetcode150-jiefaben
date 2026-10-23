"""Batches for the 🍼 宝宝题: the problem, its 热身小题 and the warm-up's answer code with line numbers.
Writes tiyi/in/baby_N.json (ids, for verify_baby.py) and tiyi/in/baby_N.txt (for the writer)."""
import json, os, sys
IN_DIR = os.environ.get('TIYI_IN') or os.path.join(os.path.dirname(os.path.abspath(__file__)), 'in')   # batches of one list can go elsewhere
os.makedirs(IN_DIR, exist_ok=True)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import HERE, page_data
from make_miniex_batches import LIST, SEEDS, pyrepr, call      # noqa: E402  (importing it rewrites the miniex batches: harmless, same content)
NB = int(os.environ.get('TIYI_NB', 20))
rows = []
for p in page_data():
    if p['id'] in SEEDS: continue
    m = json.load(open(os.path.join(HERE, 'mini', p['id'] + '.json'), encoding='utf-8'))
    mx = json.load(open(os.path.join(HERE, 'mini_ex', p['id'] + '.json'), encoding='utf-8'))
    card = json.load(open(os.path.join(HERE, 'out', p['id'] + '.json'), encoding='utf-8'))
    rows.append({'p': p, 'm': m, 'mx': mx, 'card': card})
size = -(-len(rows) // NB)
for b in range(NB):
    part = rows[b * size:(b + 1) * size]
    json.dump([{'id': r['p']['id']} for r in part], open(os.path.join(IN_DIR, 'baby_%d.json' % (b + 1)), 'w', encoding='utf-8'), ensure_ascii=False)
    out = []
    for r in part:
        p, m = r['p'], r['m']
        t = m['tests'][0]
        lines = m['code'].split('\n')
        full = [l for l in lines if l.strip()]
        most = min(7, max(3, len(full) - 1))
        out += ['=== ID: %s' % p['id'], '原题：%s · %s（%s）' % (LIST[p['src']], p['name'], p.get('cn') or ''),
                '原题题意：' + r['card']['one'],
                '热身小题：' + m['title'], '热身小题题目：' + m['ask'],
                '热身小题例子：%s → %s' % (call(m, t), pyrepr(t['out'])),
                '热身小题提示：' + m['hint'], '热身小题怎么用到原题：' + m['bridge'],
                '热身小题答案的思路：' + r['mx']['idea'],
                '热身小题的答案代码（%d 行；宝宝题的 code 连 def 最多 %d 行）：' % (len(full), most)]
        out += ['%3d | %s' % (i + 1, ln) for i, ln in enumerate(lines)]
        out.append('')
    open(os.path.join(IN_DIR, 'baby_%d.txt' % (b + 1)), 'w', encoding='utf-8').write('\n'.join(out))
print('babies to write', len(rows), '| batches', NB, 'of', size)
