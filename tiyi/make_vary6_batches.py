"""Batches for v129 🧭 方向练习 (the user: 「根据刚才的变形方向，把已经变形的题目下面标签放链接上去，没有变形的题目补充上去，只改
neetcode 150的」, chose full cards): every 🧭 变形方向 of a NeetCode 150 problem that no card covers yet (tiyi/dirs/<id>.json, cards
== []) gets a full card. Writes tiyi/in_vary6/vary6_N.txt and vary6_N.json ([{id}]), about 10 cards per batch; problems done are left out."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import HERE, page_data
from verify_vary import main_solution
OUT = os.path.join(HERE, 'in_vary6'); os.makedirs(OUT, exist_ok=True)
PER = int(os.environ.get('TIYI_PER', 10))
LAB = {'v0': '🔀 变式 1', 'v1': '🔀 变式 2', 'v2': '🏢 大厂面试追问', 'v3': '🏢 大厂面试追问 2', 'v4': '🔀 变式 3', 'v5': '🏢 大厂面试追问 3'}

def todo_dirs(pid):
    d = json.load(open(os.path.join(HERE, 'dirs', pid + '.json'), encoding='utf-8'))
    return d, [k + 1 for k, x in enumerate(d['dirs']) if not x['cards']]

def block(p):
    s = main_solution(p); ti = p.get('ti') or {}; ex = s.get('ex') or []
    d, want = todo_dirs(p['id'])
    out = ['=== ID: %s（要写 %d 张：方向 %s）' % (p['id'], len(want), '、'.join(map(str, want))), '题目：%s. %s（%s）· %s' % (p.get('n'), p['name'], p.get('cn') or '', p['diff'])]
    if ti.get('one'): out.append('题意：' + ti['one'])
    out += ['', '## 原题解法（「我的解法」，新题在它上面改；每行后面是它的解析）']
    out += ['  %2d| %s' % (i + 1, l) + (('    ← ' + ex[i]) if i < len(ex) and ex[i] else '') for i, l in enumerate(s['c'].split('\n'))]
    out += ['', '## 🧭 这道题的变形方向（标 ✍️ 的就是你要写成卡的；别的方向已经有卡了，写在后面）']
    for k, x in enumerate(d['dirs'], 1):
        out.append('%s 方向 %d「%s」（难度 %d）' % ('✍️' if k in want else '  ', k, x['name'], x['hard']))
        out.append('     题目变成：' + x['how'])
        out.append('     解法要改：' + x['fix'])
        if x['cards']: out.append('     已有的卡：' + '、'.join('%s「%s」' % (LAB[c], p['vary'][int(c[1])]['title']) for c in x['cards']))
    out += ['', '## 这道题已经有的卡（新题不要和它们一样）',
            '- 🍼 宝宝题「%s」、🧩 热身小题「%s」' % (p['baby']['title'] if p.get('baby') else '', p['mini']['title'] if p.get('mini') else '')]
    if p.get('mid'): out.append('- 🧗 进阶小题「%s」' % p['mid']['title'])
    for k, v in enumerate(p['vary'][:6]):
        out.append('- %s「%s」：原题 %s → 改成 %s' % (LAB['v%d' % k], v['title'], v['was'], v['now']))
    return '\n'.join(out) + '\n'

SRC = (sys.argv[1:] or ['nc'])[0]                          # v130: `make_vary6_batches.py carl` → batches vary6_carl_N
PRE = os.environ.get('TIYI_PRE') or ('vary6_' if SRC == 'nc' else 'vary6_%s_' % SRC)
rows = [p for p in page_data() if p['src'] == SRC and os.path.exists(os.path.join(HERE, 'dirs', p['id'] + '.json'))
        and not os.path.exists(os.path.join(HERE, 'vary6', p['id'] + '.json'))]
batches, cur, n = [], [], 0
for p in rows:
    k = len(todo_dirs(p['id'])[1])
    if not k: continue
    if cur and n + k > PER: batches.append(cur); cur, n = [], 0
    cur.append(p); n += k
if cur: batches.append(cur)
for b, part in enumerate(batches, 1):
    json.dump([{'id': p['id']} for p in part], open(os.path.join(OUT, PRE + '%d.json' % b), 'w', encoding='utf-8'))
    open(os.path.join(OUT, PRE + '%d.txt' % b), 'w', encoding='utf-8').write('\n'.join(block(p) for p in part))
print('problems', sum(len(x) for x in batches), '| cards', sum(len(todo_dirs(p['id'])[1]) for x in batches for p in x), '| batches', len(batches))
