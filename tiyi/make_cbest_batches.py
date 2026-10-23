"""v146 🏆 最优解 on the ⭐ variant cards (the user: 「你帮我把前面三个主题那些高频率的都增加最优解吧 我是指变形题」; chose
「先做 10 张给我看，其余放云端」): every ⭐ 🔀 / 🏢 / 🧭 / ⬆️ card (m.star) of nc / carl / ext gets the same 🏆 box as the problems
(README_best.md, rule B), checked against the card's own answer (its tests + random inputs). Self-contained batches for a cloud session:
  tiyi/in_cbest/cb_N.txt   each card: the problem, the card's task, its tests, the method to keep, its own answer + complexity
  tiyi/in_cbest/cb_N.json  [{id: "<problem>:<lv>", pid, lv, fn, design, params, tests, ref}] for tiyi/verify_cbest.py
usage: make_cbest_batches.py            (every ⭐ card not yet in tiyi/cbest/; PER cards per batch, whole problems)
       PILOT=1 make_cbest_batches.py id:lv …  → tiyi/in_cbest/pilot.*"""
import json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from common import page_data
from make_plain_batches import LV, card, params

MID = bool(os.environ.get('MID'))   # v148: MID=1 → the 🔹 中频 cards (m.midf) instead of the ⭐ ones → tiyi/in_cmid/cm_N

def stars(p):
    key = 'midf' if MID else 'star'
    return [lv for lv, _ in LV if lv[0] in 'vu' and card(p, lv) and card(p, lv).get(key) and card(p, lv).get('code')]

def done(pid, lv):
    f = os.path.join(HERE, 'cbest', pid + '.json')
    return os.path.exists(f) and lv in (json.load(open(f, encoding='utf-8')).get('cards') or {})

def block(p, lv):
    m = card(p, lv); name = dict(LV)[lv]; tests = m.get('tests') or []
    design = bool(tests and 'ops' in tests[0])
    ps = [] if design else params(m)
    cx = m.get('cx') or {}
    txt = ['=== 卡 %s:%s\n原题：%s. %s（%s）\n卡：%s「%s」\n' % (p['id'], lv, p.get('n'), p['name'], p.get('cn', ''), name, m['title'])]
    if m.get('was'): txt.append('原题 %s → 改成 %s\n' % (m['was'], m['now']))
    if m.get('q'): txt.append('面试官问：%s\n' % m['q'])
    txt.append('题目：%s\n' % m['ask'])
    if (m.get('plain') or {}).get('one'): txt.append('大白话：%s\n' % m['plain']['one'])
    txt.append('要用的写法：%s\n' % ('设计题：class %s（类名、方法名、参数名和这张卡的答案一样）' % m['fn'] if design else
                              'class Solution 里的方法 %s(%s)（方法名和参数名要和这张卡的答案一模一样）' % (m['fn'], ', '.join(ps))))
    txt.append('例子（verify_cbest.py 会拿这些检查）：%s\n' % json.dumps(tests, ensure_ascii=False))
    txt.append('这张卡现在的答案（%s）：\n```python\n%s\n```\n\n' % (('时间 %s · 空间 %s' % (cx.get('t'), cx.get('s'))) if cx else '复杂度没写', m['code'].rstrip()))
    return ''.join(txt), {'id': '%s:%s' % (p['id'], lv), 'pid': p['id'], 'lv': lv, 'fn': m['fn'], 'design': design, 'params': ps, 'tests': tests, 'ref': m['code']}

if __name__ == '__main__':
    want = sys.argv[1:]
    ps = [p for p in page_data() if p['src'] in ('nc', 'carl', 'ext')]
    todo = []
    for p in ps:
        lvs = [lv for lv in stars(p) if ('%s:%s' % (p['id'], lv) in want) if want] if want else [lv for lv in stars(p) if not done(p['id'], lv)]
        if lvs: todo.append((p, lvs))
    out = os.path.join(HERE, 'in_cmid' if MID else 'in_cbest'); os.makedirs(out, exist_ok=True)
    per = int(os.environ.get('PER', 16))
    groups, cur, n = [], [], 0
    for p, lvs in todo:
        cur.append((p, lvs)); n += len(lvs)
        if n >= per and not os.environ.get('PILOT'): groups.append(cur); cur, n = [], 0
    if cur: groups.append(cur)
    tot = 0
    for k, part in enumerate(groups, 1):
        name = 'pilot' if os.environ.get('PILOT') else ('cm_%d' if MID else 'cb_%d') % k
        bs = [block(p, lv) for p, lvs in part for lv in lvs]; tot += len(bs)
        open(os.path.join(out, name + '.txt'), 'w', encoding='utf-8').write(''.join(b[0] for b in bs))
        json.dump([b[1] for b in bs], open(os.path.join(out, name + '.json'), 'w', encoding='utf-8'), ensure_ascii=False)
    print('cards', tot, '| batches', len(groups))
