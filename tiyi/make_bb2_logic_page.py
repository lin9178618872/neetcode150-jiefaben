"""逻辑清单 of the practice cards (NeetCode 150 / 代码随想录 / 接着刷): for every 🍼 宝宝题, 🍼 宝宝题 2, 🌉 过渡题 and 🧩 热身小题, the logic its answer
code uses (one of 13 types) and one plain sentence.
  宝宝题 2: NeetCode hand-written in bb2_logic_how.HOW, 代码随想录 + 接着刷 by agents in bb2_logic/<batch>.json {id: [tag, how]} (verify_bl.py)
  宝宝题 / 过渡题 / 热身小题: agents in card_logic/<batch>.json {id: {baby|brg|mini: [tag, how]}} (verify_cl.py)
  原题 (v172): the 原题逻辑清单's type (orig_logic/<batch>.json {id: type}, verify_ol.py), 口诀 p.sum.rhyme, sentence p.sum.sum; rows lv 'orig'
  ⭐ 高频变形题 (v171): agents in star_logic/<batch>.json {id: {v2|u0|…: [type, how]}} with the 18 原题 types (verify_sv.py); rows lv 'star'
→ docs/bb2_logic.html (the standalone page, tabs for the 题单 and the 4 steps) and tiyi/clogic.json {id: {lv: [tag, how, title, one]}}, which
  build.rb writes into zt/logic.js for the site (patch_blogic.py)"""
import json, os, sys
from collections import Counter
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from bb2_logic_how import HOW

CAT = {'Arrays & Hashing': '数组与哈希', 'Two Pointers': '双指针', 'Sliding Window': '滑动窗口', 'Stack': '栈', 'Binary Search': '二分查找',
       'Linked List': '链表', 'Trees': '树', 'Heap / Priority Queue': '堆', 'Backtracking': '回溯', 'Tries': '字典树', 'Graphs': '图',
       'Advanced Graphs': '高级图论', '1-D Dynamic Programming': '一维动态规划', '2-D Dynamic Programming': '二维动态规划', 'Greedy': '贪心',
       'Intervals': '区间', 'Math & Geometry': '数学与几何', 'Bit Manipulation': '位运算'}
LVS = ['baby', 'bb2', 'brg', 'mini']

def load_dir(name):
    out, d = {}, os.path.join(HERE, name)
    for f in sorted(os.listdir(d), key=lambda f: (f.startswith('redo_hk'), f)) if os.path.isdir(d) else []:   # v194: the 困难题 key-line wave wins over older redo_r* files
        if f.endswith('.json'): out.update(json.load(open(os.path.join(d, f), encoding='utf-8')))
    return out

def card(p, lv):
    if lv in ('bb2', 'brg'):
        f = os.path.join(HERE, lv, p['id'] + '.json')
        return json.load(open(f, encoding='utf-8')) if os.path.exists(f) else None
    return p.get(lv) if isinstance(p.get(lv), dict) else None

if __name__ == '__main__':
    from common import page_data
    from make_sv_batches import stars
    BB2, CL, SV, OL = load_dir('bb2_logic'), load_dir('card_logic'), load_dir('star_logic'), load_dir('orig_logic')
    BABY = load_dir('baby_logic')   # v177: the rewritten 宝宝题 (baby_logic/redo_rbb_N.json) win over card_logic
    BRG = load_dir('brg_logic')   # v176: the rewritten 过渡题 (brg_logic/redo_rb_N.json) win over card_logic
    MINI = load_dir('mini_logic')   # v188: the 拆开写法 热身小题 (mini_logic/redo_zs.json) win over card_logic
    rows, site, missing = [], {}, Counter()
    for p in page_data():
        if p['src'] not in ('nc', 'carl', 'ext'): continue
        for lv in LVS:
            # v175: the rewritten 宝宝题 2 (bb2_logic/redo_rd_N.json, loaded last) win over HOW / the first batches
            if lv == 'bb2': v = BB2.get(p['id']) or (HOW.get(int(p['n'])) if p['src'] == 'nc' else None)
            elif lv == 'brg' and BRG.get(p['id']): v = BRG[p['id']]
            elif lv == 'baby' and BABY.get(p['id']): v = BABY[p['id']]
            elif lv == 'mini' and MINI.get(p['id']): v = MINI[p['id']]
            else: v = (CL.get(p['id']) or {}).get(lv)
            m = card(p, lv)
            if not m: continue
            if not v: missing[lv] += 1; continue
            tag, how = v
            one = (m.get('plain') or {}).get('one', '')
            rows.append({'id': p['id'], 'src': p['src'], 'lv': lv, 'n': p['n'], 'cn': p.get('cn') or p['name'], 'en': p['name'], 'cat': p['cat'],
                         'zh': CAT.get(p['cat'], p['cat']), 'title': m.get('title', ''), 'one': one, 'how': how, 'tag': tag})
            site.setdefault(p['id'], {})[lv] = [tag, how, m.get('title', ''), one]
        sm = p.get('sum') or {}
        if OL.get(p['id']) and sm.get('sum'):
            rows.append({'id': p['id'], 'src': p['src'], 'lv': 'orig', 'n': p['n'], 'cn': p.get('cn') or p['name'], 'en': p['name'], 'cat': p['cat'],
                         'zh': CAT.get(p['cat'], p['cat']), 'title': sm.get('rhyme', ''), 'one': '', 'how': sm['sum'], 'tag': OL[p['id']]})
            site.setdefault(p['id'], {})['orig'] = [OL[p['id']], sm['sum'], sm.get('rhyme', ''), '']
        else: missing['orig'] += 1
        for clv, nm, m in stars(p):
            v = (SV.get(p['id']) or {}).get(clv)
            if not v: missing['star'] += 1; continue
            one = (m.get('plain') or {}).get('one', '')
            rows.append({'id': p['id'], 'src': p['src'], 'lv': 'star', 'card': clv, 'n': p['n'], 'cn': p.get('cn') or p['name'], 'en': p['name'], 'cat': p['cat'],
                         'zh': CAT.get(p['cat'], p['cat']), 'title': m.get('title', ''), 'one': one, 'how': v[1], 'tag': v[0]})
            site.setdefault(p['id'], {})[clv] = [v[0], v[1], m.get('title', ''), one]
    if missing: print('not written yet:', dict(missing))
    tpl = open(os.path.join(HERE, 'bb2_logic_tpl.html'), encoding='utf-8').read()
    out = os.path.join(os.path.dirname(HERE), 'docs', 'bb2_logic.html'); os.makedirs(os.path.dirname(out), exist_ok=True)
    open(out, 'w', encoding='utf-8').write(tpl.replace('/*DATA*/[]', json.dumps(rows, ensure_ascii=False)))
    print('wrote', out, dict(Counter((r['src'], r['lv']) for r in rows)))
    json.dump(site, open(os.path.join(HERE, 'clogic.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    print('site data tiyi/clogic.json:', len(site), 'problems,', sum(len(v) for v in site.values()), 'cards')
