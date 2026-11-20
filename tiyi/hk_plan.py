"""v194 困难题的 ① 宝宝题 / ② 宝宝题 2 练原题不同的关键句 (the user: 「你把原题的难题的宝宝题1跟2练的改成原题的不同的关键句吧」, chose
「135 道一次做完」). For every Hard problem of nc / carl / ext: the ★ key lines S of the shown solution, the lines the ③ 过渡题 practises
(kept as is), then ① and ② each get ONE key line of their own, all three different where the problem has 3 key lines:
  ① keeps its card if it already practises a key line the 过渡题 doesn't; else it is rewritten onto the shortest free key line;
  ② keeps its card if it practises a key line that is neither ①'s nor the 过渡题's; else it is rewritten onto the next free one
     (problems with only 2 key lines: ② may share the 过渡题's line).
→ hk_plan.json {id: {stars, brg, baby: [line, text], bb2: [line, text], rb, rb2}}, hk_baby_list.json (① to rewrite),
  hk_bb2_a.json (② only), hk_bb2_b.json (② of the problems whose ① is rewritten too — after the ① wave)."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from common import page_data
from make_step2_batches import shown_sol, stars, norm
from evo_common import main_sol
from make_okey import card

def links(p, lv, S):
    return set(x for x in (((card(p, lv) or {}).get('link') or {}).get('lines') or []) if x in S)

if __name__ == '__main__':
    plan, lb, la, lbb = {}, [], [], []
    for p in page_data():
        if p['src'] not in ('nc', 'carl', 'ext') or p['diff'] != 'Hard': continue
        s = shown_sol(p)['c'].rstrip('\n'); L = s.split('\n'); S = set(stars(p, s))
        assert norm(main_sol(p)['c']) == norm(shown_sol(p)['c']), p['id']      # ① and ② number the same solution
        B, B2, R = links(p, 'baby', S), links(p, 'bb2', S), links(p, 'brg', S)
        free = sorted(S - R, key=lambda x: (len(norm(L[x - 1])), x))           # shortest key line first: it goes to ①
        keep_b = sorted(B - R)
        rb = not keep_b
        kb = keep_b[0] if keep_b else (free[0] if free else sorted(S)[0])
        left = [x for x in free if x != kb] or [x for x in sorted(S) if x != kb]
        keep_b2 = [x for x in sorted(B2) if x in left]
        rb2 = not keep_b2
        k2 = keep_b2[0] if keep_b2 else left[0]
        plan[p['id']] = {'stars': sorted(S), 'brg': sorted(R), 'baby': [kb, L[kb - 1].strip()], 'bb2': [k2, L[k2 - 1].strip()], 'rb': rb, 'rb2': rb2}
        if rb: lb.append(p['id'])
        if rb2: (lbb if rb else la).append(p['id'])
    J = lambda f, x: json.dump(x, open(os.path.join(HERE, f), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    J('hk_plan.json', plan); J('hk_baby_list.json', lb); J('hk_bb2_a.json', la); J('hk_bb2_b.json', lbb)
    print('hard', len(plan), '| ① rewrite', len(lb), '| ② only', len(la), '| ② after ①', len(lbb),
          '| all fine', sum(1 for v in plan.values() if not v['rb'] and not v['rb2']))
