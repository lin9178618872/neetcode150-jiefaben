"""Batches for v124 🏢 大厂面试追问 3 (the user: 「给我 neetcode 150，代码随想录跟接着刷继续加一条没有的大厂级别的变形题」): one
harder, interview-level follow-up per problem of the three lists, unlike the five cards each already has (listed in the batch).
Writes tiyi/in_vary5/vary5_N.txt and vary5_N.json ([{id}]); problems done are left out."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import HERE, page_data
from verify_vary import main_solution
OUT = os.path.join(HERE, 'in_vary5'); os.makedirs(OUT, exist_ok=True)
NB = int(os.environ.get('TIYI_NB', 67))
LAB = ['🔀 变式 1', '🔀 变式 2', '🏢 大厂面试追问', '🏢 大厂面试追问 2', '🔀 变式 3']
rows = [p for p in page_data() if p['src'] in ('nc', 'carl', 'ext') and len(p.get('vary') or []) >= 5
        and not os.path.exists(os.path.join(HERE, 'vary5', p['id'] + '.json'))]
def block(p):
    s = main_solution(p); ti = p.get('ti') or {}; ex = s.get('ex') or []
    out = ['=== ID: %s' % p['id'], '题目：%s. %s（%s）· %s' % (p.get('n'), p['name'], p.get('cn') or '', p['diff'])]
    if ti.get('one'): out.append('题意：' + ti['one'])
    out += ['', '## 原题解法（「我的解法」，新题在它上面改；每行后面是它的解析）']
    out += ['  %2d| %s' % (i + 1, l) + (('    ← ' + ex[i]) if i < len(ex) and ex[i] else '') for i, l in enumerate(s['c'].split('\n'))]
    out += ['', '## 这道题已经有的（新题不要和它们一样，而且要比它们难一档）',
            '- 🍼 宝宝题「%s」、🧩 热身小题「%s」' % (p['baby']['title'] if p.get('baby') else '', p['mini']['title'] if p.get('mini') else '')]
    if p.get('mid'): out.append('- 🧗 进阶小题「%s」' % p['mid']['title'])
    for k, v in enumerate(p['vary'][:5]):
        out.append('- %s「%s」：原题 %s → 改成 %s%s' % (LAB[k], v['title'], v['was'], v['now'], ('；面试官问：' + v['q']) if v.get('q') else ''))
    return '\n'.join(out) + '\n'
size = -(-len(rows) // NB) if rows else 1
for b in range(NB):
    part = rows[b * size:(b + 1) * size]
    if not part: continue
    json.dump([{'id': p['id']} for p in part], open(os.path.join(OUT, 'vary5_%d.json' % (b + 1)), 'w', encoding='utf-8'))
    open(os.path.join(OUT, 'vary5_%d.txt' % (b + 1)), 'w', encoding='utf-8').write('\n'.join(block(p) for p in part))
print('problems', len(rows), '| batches', -(-len(rows) // size) if rows else 0, 'of', size)
