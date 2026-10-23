"""Batches for v122 🏢🔀 更多大厂变形题 (the user: 「给我的 neetcode 题目组每一题再加点不一样的大厂变形题」, chose 2 more per problem,
one 🏢 面试官追问 + one 🔀 改条件的变形题): per NeetCode 150 problem its statement in kid words, its own solution as the page has
it (line numbers + every line's explanation), and the five cards it already has (宝宝题, 热身小题, the two 🔀 变式, the 🏢 追问),
which the new two must not repeat. Writes tiyi/in_vary4/vary4_N.txt and vary4_N.json ([{id}]); problems done are left out."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import HERE, page_data
from verify_vary import main_solution
OUT = os.environ.get('TIYI_IN') or os.path.join(HERE, 'in_vary4'); os.makedirs(OUT, exist_ok=True)
SRCS = (os.environ.get('TIYI_SRC') or 'nc').split(',')        # v123: also 代码随想录 (carl) and 接着刷 (ext)
NB = int(os.environ.get('TIYI_NB', 15))
rows = [p for p in page_data() if p['src'] in SRCS and p.get('vary') and len(p['vary']) >= 3
        and not os.path.exists(os.path.join(HERE, 'vary4', p['id'] + '.json'))]
def block(p):
    s = main_solution(p); ti = p.get('ti') or {}
    out = ['=== ID: %s' % p['id'], '题目：%s. %s（%s）· %s' % (p.get('n'), p['name'], p.get('cn') or '', p['diff'])]
    if ti.get('one'): out.append('题意：' + ti['one'])
    out += ['', '## 原题解法（「我的解法」，新题都在它上面改；每行后面是它的解析）']
    ex = s.get('ex') or []
    for i, l in enumerate(s['c'].split('\n')):
        out.append('  %2d| %s' % (i + 1, l) + (('    ← ' + ex[i]) if i < len(ex) and ex[i] else ''))
    out += ['', '## 这道题已经有的（新的两道都不要和它们一样）',
            '- 🍼 宝宝题「%s」、🧩 热身小题「%s」' % (p['baby']['title'] if p.get('baby') else '', p['mini']['title'] if p.get('mini') else '')]
    for k, v in enumerate(p['vary'][:3]):
        lab = '🏢 大厂面试追问' if k == 2 else '🔀 变式 %d' % (k + 1)
        out.append('- %s「%s」：原题 %s → 改成 %s%s' % (lab, v['title'], v['was'], v['now'], ('；面试官问：' + v['q']) if v.get('q') else ''))
    if p.get('mid'): out.append('- 🧗 进阶小题「%s」' % p['mid']['title'])
    return '\n'.join(out) + '\n'
size = -(-len(rows) // NB) if rows else 1
for b in range(NB):
    part = rows[b * size:(b + 1) * size]
    if not part: continue
    json.dump([{'id': p['id']} for p in part], open(os.path.join(OUT, 'vary4_%d.json' % (b + 1)), 'w', encoding='utf-8'))
    open(os.path.join(OUT, 'vary4_%d.txt' % (b + 1)), 'w', encoding='utf-8').write('\n'.join(block(p) for p in part))
print('problems', len(rows), '| batches', -(-len(rows) // size) if rows else 0, 'of', size)
