"""v128 🧭 这题会往哪几个方向变 (the user: 「在每一题原题下面写一个按钮出来，假如他变形的话大概会有哪几个方向会变形？」, chose
NeetCode 150 only, 5–8 directions with explanations): tiyi/in_dirs/dirs_N.txt / .json = 10 problems each with the statement,
the Python solution and the six variant / follow-up cards already on the site (so a direction can point at its card)."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from common import page_data, statement
LV = [('v2', '🏢 大厂面试追问'), ('v3', '🏢 大厂面试追问 2'), ('v5', '🏢 大厂面试追问 3'), ('v0', '🔀 变式 1'), ('v1', '🔀 变式 2'), ('v4', '🔀 变式 3')]
OUT = os.path.join(HERE, 'in_dirs'); os.makedirs(OUT, exist_ok=True)
SRC = (sys.argv[1:] or ['nc'])[0]                          # v130: `make_dirs_batches.py carl` → 代码随想录, batches dirs_carl_N
PRE = 'dirs_' if SRC == 'nc' else 'dirs_%s_' % SRC
todo = [p for p in page_data() if p['src'] == SRC and len(p.get('vary') or []) >= 6]
n = 0
for b in range(0, len(todo), 10):
    part = todo[b:b + 10]; n += 1; txt = []
    for p in part:
        sol = next((s for s in p['sols'] if s.get('l') == 'py'), p['sols'][0])
        try: st = statement(p)[1]
        except Exception: st = (p.get('ti') or {}).get('one', '')
        txt.append('=== ID: %s（%s / %s · %s）\n--- 原题\n%s\n--- 原题解法（Python）\n%s\n' % (p['id'], p.get('name'), p.get('cn'), '、'.join(p.get('topics') or []), st[:1500], sol['c']))
        for lv, name in LV:
            v = p['vary'][int(lv[1])]
            txt.append('--- 已有的卡 %s：%s「%s」\n改了：%s → %s\n' % (lv, name, v['title'], v.get('was', ''), v.get('now', '')))
        txt.append('\n')
    open(os.path.join(OUT, PRE + '%d.txt' % n), 'w', encoding='utf-8').write(''.join(txt))
    json.dump([{'id': p['id']} for p in part], open(os.path.join(OUT, PRE + '%d.json' % n), 'w'))
print('problems', len(todo), '| batches', n)
