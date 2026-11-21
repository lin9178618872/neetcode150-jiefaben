"""v198 运行动画「简单版」: one short 白话 per line of the shown solution (我的解法 first tab) of every nc/carl/ext problem
(the user: 「你把前三个主题的原题的动画设置多一个简单解析版吧，太长的动画解析我不习惯看」 → chose 每行一句短白话).
→ tiyi/in_lshort/l_N.txt + l_N.json. usage: make_lshort_batches.py [PER]. items(p) → [(n, code, note)]"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from common import page_data
from make_step2_batches import shown_sol

KIND = os.environ.get('LS', 'sol')          # LS=brg: the ③ 过渡题 card (tiyi/brg/<id>.json) → tiyi/lineshort_brg/, in_lshort/b_N
OUT = 'lineshort' if KIND == 'sol' else 'lineshort_' + KIND
PRE = {'sol': 'l', 'brg': 'b', 'baby2': 'y', 'bb2': 'z'}[KIND]     # LS=baby2 ① 宝宝题, LS=bb2 ② 宝宝题 2 (v200)

def items(p):
    if KIND == 'sol':
        s = shown_sol(p); L = s['c'].split('\n'); ex = s.get('ex') or []
    else:
        f = os.path.join(HERE, KIND, p['id'] + '.json')
        if not os.path.exists(f): return []
        b = json.load(open(f, encoding='utf-8')); L = (b.get('code') or '').split('\n'); ex = b.get('ex') or []
    return [(i + 1, L[i], e) for i, e in enumerate(ex) if e and i < len(L) and L[i].strip()]

def todo(): return [p for p in page_data() if p['src'] in ('nc', 'carl', 'ext')]

if __name__ == '__main__':
    PER = int(sys.argv[1]) if len(sys.argv) > 1 else 30
    P = todo(); n = 0; tot = 0
    for b in range(0, len(P), PER):
        n += 1; ids = []; txt = []
        for p in P[b:b + PER]:
            ids.append(p['id']); it = items(p); tot += len(it)
            txt.append('=' * 50 + '\nID: ' + p['id'] + '   ' + p['name'])
            txt += ['%3d | %s\n    讲解：%s' % (ln, code, ex) for ln, code, ex in it]
        open(os.path.join(HERE, 'in_lshort', PRE + '_%d.txt' % n), 'w', encoding='utf-8').write('\n'.join(txt) + '\n')
        json.dump(ids, open(os.path.join(HERE, 'in_lshort', PRE + '_%d.json' % n), 'w'))
    print('batches', n, 'problems', len(P), 'lines', tot)
