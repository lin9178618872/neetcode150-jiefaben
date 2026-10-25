"""v149 🍼 新宝宝题 (the user: 「你前三个主题的宝宝题能不能改既简单又能联系到原题的题目…感觉很多都不联系到原题的」; chose
「先改 10 道给我看」): the old 🍼 card was the first small step of the 🧩 warm-up's answer, often a new story (names / people)
far from the problem. The new one is the original problem made tiny: the original's own data and names (nums, target…), ONE
key step of the original solution, and it says which line of the solution that step is. Batches for the agents:
  tiyi/in_baby2/<name>.txt   statement, the site's solution (numbered lines — the one 「我的解法」 shows first), the 🧩 warm-up,
                             the old 🍼 card (what NOT to do)
  tiyi/in_baby2/<name>.json  [{id, sol: code, mini_title}] for tiyi/verify_baby2.py
usage: make_baby2_batches.py NAME id …      (one batch of these ids)
       PER=6 make_baby2_batches.py           (every nc / carl / ext problem not yet in tiyi/baby2/ → b2_N)"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from common import page_data, statement

from evo_common import shown_sol

def main_sol(p):
    """the solution 「我的解法」 opens on (the newest; the page sorts by date) — the one 「原题解法第 N 行」 means"""
    return shown_sol(p)

def numbered(code):
    return '\n'.join('%2d | %s' % (i + 1, l) for i, l in enumerate(code.split('\n')))

def block(p):
    s = main_sol(p); m = p.get('mini') or {}; b = p.get('baby') or {}
    _, text = statement(p)
    out = ['=== ID: %s\n原题：%s. %s（%s）\n' % (p['id'], p.get('n'), p['name'], p.get('cn', '')),
           '--- 题目原文\n%s\n' % text.strip(),
           '--- 原题的解法（网站「我的解法」第一份；行号就是 link.lines 要写的行号）\n%s\n' % numbered(s['c'].rstrip('\n'))]
    if s.get('idea'): out.append('这份解法的思路：%s\n' % s['idea'])
    if m: out.append('--- 🧩 热身小题「%s」（宝宝题的下一级）\n题目：%s\n答案：\n```python\n%s\n```\n' % (m.get('title'), m.get('ask'), (m.get('code') or '').rstrip()))
    if b: out.append('--- 旧的 🍼 宝宝题「%s」（要换掉的：它和原题联系不上）\n题目：%s\n' % (b.get('title'), b.get('ask')))
    return ''.join(out) + '\n', {'id': p['id'], 'sol': s['c'], 'mini_title': m.get('title', '')}

if __name__ == '__main__':
    ps = {p['id']: p for p in page_data() if p['src'] in ('nc', 'carl', 'ext')}
    out = os.path.join(HERE, 'in_baby2'); os.makedirs(out, exist_ok=True)
    if len(sys.argv) > 2:
        groups = [(sys.argv[1], [ps[i] for i in sys.argv[2:]])]
    else:
        todo = [p for p in ps.values() if not os.path.exists(os.path.join(HERE, 'baby2', p['id'] + '.json'))]
        per = int(os.environ.get('PER', 6))
        groups = [('b2_%d' % (k + 1), todo[i:i + per]) for k, i in enumerate(range(0, len(todo), per))]
    for name, part in groups:
        bs = [block(p) for p in part]
        open(os.path.join(out, name + '.txt'), 'w', encoding='utf-8').write(''.join(b[0] for b in bs))
        json.dump([b[1] for b in bs], open(os.path.join(out, name + '.json'), 'w', encoding='utf-8'), ensure_ascii=False)
    print('batches', len(groups), '| problems', sum(len(g[1]) for g in groups))
