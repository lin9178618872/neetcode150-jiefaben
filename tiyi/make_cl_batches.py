"""卡片逻辑清单: 🍼 宝宝题 / 🌉 过渡题 / 🧩 热身小题 of NeetCode 150, 代码随想录, 接着刷 (宝宝题 2 is done: bb2_logic_how.py + bb2_logic/)
→ in_cl/<name>.txt (per problem: the three cards, each with title, task and ANSWER CODE) + in_cl/<name>.json {id: {lv: code}};
answers card_logic/<name>.json {id: {baby|brg|mini: [tag, how]}} checked by verify_cl.py"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from common import page_data
LV = [('baby', '🍼 宝宝题（第 ① 级）'), ('brg', '🌉 过渡题（第 ③ 级）'), ('mini', '🧩 热身小题（第 ④ 级）')]
def card(p, lv):
    if lv == 'brg':
        f = os.path.join(HERE, 'brg', p['id'] + '.json')
        return json.load(open(f, encoding='utf-8')) if os.path.exists(f) else None
    return p.get(lv) if isinstance(p.get(lv), dict) and p[lv].get('code') else None
ps = [p for p in page_data() if p['src'] in ('nc', 'carl', 'ext')]
PER = 32
for k, i in enumerate(range(0, len(ps), PER)):
    name = 'cl_%d' % (k + 1); txt = []; meta = {}
    for p in ps[i:i + PER]:
        meta[p['id']] = {}
        txt.append('=== %s\n原题：%s %s（%s）' % (p['id'], p.get('n'), p.get('cn') or p['name'], p['cat']))
        for lv, label in LV:
            m = card(p, lv)
            if not m: continue
            meta[p['id']][lv] = m['code']
            txt.append('--- %s「%s」：%s\n答案代码：\n%s' % (label, m.get('title', ''), (m.get('plain') or {}).get('one', '') or (m.get('ask') or '')[:120], m['code'].rstrip()))
        txt.append('')
    open(os.path.join(HERE, 'in_cl', name + '.txt'), 'w', encoding='utf-8').write('\n'.join(txt))
    json.dump(meta, open(os.path.join(HERE, 'in_cl', name + '.json'), 'w', encoding='utf-8'), ensure_ascii=False)
    print(name, len(meta), sum(len(v) for v in meta.values()))
