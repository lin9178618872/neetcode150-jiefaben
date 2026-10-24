"""v150 🧩 新热身小题 (the user: 「把热身小题改成既有宝宝题那些基础升级，又有原题联系的缩小版，而不是等下比原题还难的题目」):
the warm-up becomes one step up from the new 🍼 baby (tiyi/baby2) and a shrunken original that is shorter than the solution.
Batches for the agents:
  tiyi/in_mini2/<name>.txt   statement, the solution build.rb marks `m` (numbered — the 🔍 / 🪜 line numbers), the new 🍼 baby,
                             the old 🧩 warm-up (to replace), the 🧗 进阶 card when there is one (the warm-up stays below it)
  tiyi/in_mini2/<name>.json  [{id}] for tiyi/verify_mini2.py
usage: make_mini2_batches.py NAME id …      (one batch of these ids)
       PER=5 make_mini2_batches.py           (every nc / carl / ext problem not yet in tiyi/mini2/ → m2_N)"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from common import page_data, statement
from evo_common import main_sol, need_lines

def numbered(code):
    return '\n'.join('%2d | %s' % (i + 1, l) for i, l in enumerate(code.split('\n')))

def block(p):
    s = main_sol(p); m = p.get('mini') or {}; mid = p.get('mid')
    b = json.load(open(os.path.join(HERE, 'baby2', p['id'] + '.json'), encoding='utf-8'))
    _, text = statement(p)
    out = ['=== ID: %s\n原题：%s. %s（%s）\n' % (p['id'], p.get('n'), p['name'], p.get('cn', '')),
           '--- 题目原文\n%s\n' % text.strip(),
           '--- 原题的解法（行号就是 m2s 的 s、evo 的 base / lines 要写的行号；要紧的行有 %d 行，热身小题必须比它短）\n%s\n' % (len(need_lines(s['c'])), numbered(s['c'].rstrip('\n')))]
    if s.get('idea'): out.append('这份解法的思路：%s\n' % s['idea'])
    out.append('--- 🍼 新宝宝题「%s」（热身小题的上一级；行号就是 b2m 的 b）\n题目：%s\n答案：\n%s\n它连到原题的哪一步：%s\n' % (b['title'], b['ask'], numbered(b['code']), b['link']['text']))
    if m: out.append('--- 旧的 🧩 热身小题「%s」（要换掉的）\n题目：%s\n答案：\n```python\n%s\n```\n' % (m.get('title'), m.get('ask'), (m.get('code') or '').rstrip()))
    if mid: out.append('--- 🧗 进阶小题「%s」（热身小题的下一级，热身小题要比它简单）\n题目：%s\n' % (mid.get('title'), mid.get('ask')))
    return ''.join(out) + '\n', {'id': p['id']}

if __name__ == '__main__':
    ps = {p['id']: p for p in page_data() if p['src'] in ('nc', 'carl', 'ext')}
    out = os.path.join(HERE, 'in_mini2'); os.makedirs(out, exist_ok=True)
    if len(sys.argv) > 2:
        groups = [(sys.argv[1], [ps[i] for i in sys.argv[2:]])]
    else:
        todo = [p for p in ps.values() if not os.path.exists(os.path.join(HERE, 'mini2', p['id'] + '.json'))]
        per = int(os.environ.get('PER', 5))
        groups = [('m2_%d' % (k + 1), todo[i:i + per]) for k, i in enumerate(range(0, len(todo), per))]
    for name, part in groups:
        bs = [block(p) for p in part]
        open(os.path.join(out, name + '.txt'), 'w', encoding='utf-8').write(''.join(x[0] for x in bs))
        json.dump([x[1] for x in bs], open(os.path.join(out, name + '.json'), 'w', encoding='utf-8'), ensure_ascii=False)
    print('batches', len(groups), '| problems', sum(len(g[1]) for g in groups))
