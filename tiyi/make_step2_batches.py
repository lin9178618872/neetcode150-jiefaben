"""v165 🍼 宝宝题 2 + 🌉 过渡题 (README_step2.md, verify_step2.py) for NeetCode 150: batches for the agents —
  tiyi/in_step2/<name>.txt   statement, the solution 「我的解法」 shows first (numbered, ★ = the problem's key lines and why),
                             the 🍼 baby (and the lines it already covers), the 🧩 warm-up
  tiyi/in_step2/<name>.json  [{id, sol, star, baby_lines, baby_code, mini_code}] for verify_step2.py
usage: make_step2_batches.py NAME id …    (one batch of these ids)
       [SRC=carl] [NAME=c2] PER=5 make_step2_batches.py   (every NeetCode 150 / 代码随想录 problem not yet in tiyi/bb2 + tiyi/brg → s2_N)"""
import json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from common import page_data, statement
from evo_common import shown_sol

norm = lambda s: re.sub(r'\s+', '', s or '')

def stars(p, code):
    """the key lines (★, on the solution that has them) found on the shown solution: {line number: why}"""
    ks = next((s for s in p['sols'] if isinstance(s.get('key'), list) and s['key']), None)
    if not ks: return {}
    klines = ks['c'].split('\n'); lines = code.split('\n'); out = {}
    for k in ks['key']:
        if not isinstance(k, dict) or not isinstance(k.get('l'), int) or not (1 <= k['l'] <= len(klines)): continue
        t = norm(klines[k['l'] - 1])
        for i, l in enumerate(lines, 1):
            if t and norm(l) == t and i not in out: out[i] = k.get('why', ''); break
    return out

def block(p):
    s = shown_sol(p)['c'].rstrip('\n'); st = stars(p, s); b = p.get('baby') or {}; m = p.get('mini') or {}
    _, text = statement(p)
    num = '\n'.join('%s%2d | %s' % ('★' if i in st else ' ', i, l) for i, l in enumerate(s.split('\n'), 1))
    bl = (b.get('link') or {}).get('lines') or []
    out = ['=== ID: %s\n原题：%s. %s（%s）\n' % (p['id'], p.get('n'), p['name'], p.get('cn', '')),
           '--- 题目原文\n%s\n' % text.strip(),
           '--- 原题的解法（「我的解法」第一份；行号就是 link.lines 要写的；★ = 这题的关键行）\n%s\n' % num]
    if st: out.append('★ 关键行为什么关键：\n' + '\n'.join('  第 %d 行：%s' % (k, v) for k, v in sorted(st.items())) + '\n')
    out.append('--- 🍼 宝宝题「%s」（第 ① 级；它练的是原题第 %s 行）\n题目：%s\n答案：\n```python\n%s\n```\n' % (b.get('title'), '、'.join(map(str, bl)) or '?', b.get('ask'), (b.get('code') or '').rstrip()))
    out.append('--- 🧩 热身小题「%s」（你的两张新卡之后的下一级）\n题目：%s\n答案：\n```python\n%s\n```\n' % (m.get('title'), m.get('ask'), (m.get('code') or '').rstrip()))
    new = [k for k in sorted(st) if k not in bl]
    out.append('→ 过渡题要练的重点句：%s\n' % ('宝宝题没练过的 ★ 行 ' + '、'.join('第 %d 行' % k for k in new) if new else '★ 行宝宝题都练过了：挑一行宝宝题没练过、最要紧的'))
    return ''.join(out) + '\n', {'id': p['id'], 'sol': s, 'star': sorted(st), 'baby_lines': bl, 'baby_code': b.get('code', ''), 'mini_code': m.get('code', '')}

if __name__ == '__main__':
    ps = {p['id']: p for p in page_data() if p['src'] == os.environ.get('SRC', 'nc')}   # v167: SRC=carl for 代码随想录
    out = os.path.join(HERE, 'in_step2'); os.makedirs(out, exist_ok=True)
    if len(sys.argv) > 2: groups = [(sys.argv[1], [ps[i] for i in sys.argv[2:]])]
    else:
        todo = [p for p in ps.values() if not (os.path.exists(os.path.join(HERE, 'bb2', p['id'] + '.json')) and os.path.exists(os.path.join(HERE, 'brg', p['id'] + '.json')))]
        per = int(os.environ.get('PER', 5))
        groups = [(os.environ.get('NAME', 's2') + '_%d' % (k + 1), todo[i:i + per]) for k, i in enumerate(range(0, len(todo), per))]
    for name, part in groups:
        bs = [block(p) for p in part]
        open(os.path.join(out, name + '.txt'), 'w', encoding='utf-8').write(''.join(x[0] for x in bs))
        json.dump([x[1] for x in bs], open(os.path.join(out, name + '.json'), 'w', encoding='utf-8'), ensure_ascii=False)
    print('batches', len(groups), '| problems', sum(len(g[1]) for g in groups))
