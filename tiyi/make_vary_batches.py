"""Batches for 🔀 一题多变: the problem, its example, its summary, the names of its baby / warm-up questions, and its own
solution (the one build.rb marks `m`) with line numbers and every line's explanation.
Writes tiyi/in/vary_N.json (ids, for verify_vary.py) and tiyi/in/vary_N.txt (for the writer)."""
import json, os, sys
IN_DIR = os.environ.get('TIYI_IN') or os.path.join(os.path.dirname(os.path.abspath(__file__)), 'in')   # batches of one list can go elsewhere
os.makedirs(IN_DIR, exist_ok=True)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import HERE, page_data
from make_miniex_batches import LIST, pyrepr      # noqa: E402  (importing it rewrites the miniex batches: harmless, same content)
from verify_vary import main_solution             # noqa: E402
NB = int(os.environ.get('TIYI_NB', 60))
SEEDS = {'two-integer-sum', 'count-number-of-islands'}      # already written: the examples in README_vary.md

def plain(v):
    """a recorded value (trace_runner.conv) as the JSON a test would use, and what kind of thing it is"""
    if isinstance(v, dict) and '__t' in v:
        t = v['__t']
        if t in ('llist', 'tree', 'tuple', 'deque', 'set'): return [plain(x) for x in v['v']]
        if t == 'dict': return {k: plain(x) for k, x in v['v'].items()}
        if t == 'interval': return [plain(x) for x in v['v']]
        return v.get('v')
    if isinstance(v, list): return [plain(x) for x in v]
    return v

def kinds(args):
    out = []
    for k, v in (args or {}).items():
        if isinstance(v, dict) and v.get('__t') == 'llist': out.append('%s 是链表' % k)
        if isinstance(v, dict) and v.get('__t') == 'tree': out.append('%s 是二叉树（按层写，空位 null）' % k)
    return '（' + '，'.join(out) + '）' if out else ''

def example(tr):
    if not tr: return '（没有录到）'
    if tr.get('ops'):
        labels = [st['op'] for st in tr['steps'] if st.get('op')]
        rets = dict()
        outs = [r[1] for r in (tr.get('ret') or {}).get('v', [])]
        return '设计题，一串操作：' + ', '.join(labels[:12]) + (' …' if len(labels) > 12 else '') + ' → 各个操作交出 ' + pyrepr([plain(x) for x in outs])[:200]
    return '%s(%s) → %s %s' % (tr.get('method'), ', '.join('%s=%s' % (k, pyrepr(plain(v))) for k, v in (tr.get('args') or {}).items()), pyrepr(plain(tr.get('ret'))), kinds(tr.get('args')))

SPECIAL = {   # inputs that trace_runner.adapt builds in its own way for these problems
    'linked-list-cycle-detection': '测试的 in 除了 `head` 还要写 `index`：尾巴连回第几个节点（从 0 数），-1 表示没有环，比如 {"head": [1, 2, 3, 4], "index": 1}。',
    'clone-graph': '测试的 in 照原题写邻接表（第 i 个列表是节点 i+1 的邻居），检查会把它建成 `Node` 图；交出 `Node` 时只比较它的 `val`，所以最好让变式交出数或列表。',
    'copy-linked-list-with-random-pointer': '测试的 in 照原题写 [[val, random 指向第几个], …]，检查会把它建成带 random 的链表；交出链表时比较的是每个节点的 val。',
}
rows = []
for p in page_data():
    if p['id'] in SEEDS: continue
    rows.append(p)
n = len(rows)
cuts = [round(k * n / NB) for k in range(NB + 1)]
for b in range(NB):
    part = rows[cuts[b]:cuts[b + 1]]
    json.dump([{'id': p['id']} for p in part], open(os.path.join(IN_DIR, 'vary_%d.json' % (b + 1)), 'w', encoding='utf-8'), ensure_ascii=False)
    out = []
    for p in part:
        s = main_solution(p)
        card = json.load(open(os.path.join(HERE, 'out', p['id'] + '.json'), encoding='utf-8'))
        sm = p.get('sum') or {}
        lines = s['c'].split('\n')
        out += ['=== ID: %s' % p['id'], '原题：%s · %s（%s）' % (LIST[p['src']], p['name'], p.get('cn') or ''),
                '原题题意：' + card['one'],
                '原题例子：' + example(s.get('tr')),
                '解题总结：' + (sm.get('sum') or ''), '技巧：' + ' / '.join(sm.get('tricks') or []),
                '已经有的小题（变式不要和它们一样）：🍼 宝宝题「%s」；🧩 热身小题「%s」' % ((p.get('baby') or {}).get('title', ''), (p.get('mini') or {}).get('title', ''))]
        note = SPECIAL.get(p['id'])
        if note: out.append('注意：' + note)
        if s['l'] != 'py':
            out.append('注意：这道题的原解法是 Java。变式用 Python 写成 class Solution，照着原解法的思路一行行翻过来再改（这道题不检查「原样留下一半」）。')
        out.append('原题的解法（变式的 code 就在它上面改；%d 行，其中 %d 行不是空行）：' % (len(lines), len([l for l in lines if l.strip()])))
        out += ['%3d | %s' % (i + 1, ln) for i, ln in enumerate(lines)]
        ex = s.get('ex') or []
        if ex:
            out.append('原题每一行的解析（写变式的 ex 可以照着改；例子的数要换成变式自己的例子）：')
            out += ['%3d | %s' % (i + 1, e) for i, e in enumerate(ex) if e]
        out.append('')
    open(os.path.join(IN_DIR, 'vary_%d.txt' % (b + 1)), 'w', encoding='utf-8').write('\n'.join(out))
print('problems', n, '| batches', NB, '| sizes', sorted(set(cuts[k + 1] - cuts[k] for k in range(NB))))
