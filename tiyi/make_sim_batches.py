"""v127 🔗 网站上相似的题 (the user: 「麻烦你给我写出这些一题多变跟大厂追问的题目跟你这个网站其他哪些题目相似」, all three lists, shown on each card):
tiyi/sim_site.txt = every site problem (id | LeetCode slug | English name | 中文名 | topics) for the agents to grep, and
tiyi/in_sim/sim_N.txt / .json = 15 problems each with their six variant / follow-up cards (task, what changed)."""
import json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from common import page_data
LV = [('v2', '🏢 大厂面试追问'), ('v3', '🏢 大厂面试追问 2'), ('v5', '🏢 大厂面试追问 3'), ('v0', '🔀 变式 1'), ('v1', '🔀 变式 2'), ('v4', '🔀 变式 3')]
ps = page_data()
with open(os.path.join(HERE, 'sim_site.txt'), 'w', encoding='utf-8') as f:
    for p in ps:
        m = re.search(r'problems/([^/]+)', str(p.get('lc', '')))
        f.write('%s | %s | %s | %s | %s\n' % (p['id'], m.group(1) if m else '', p.get('name', ''), p.get('cn', ''), '、'.join(p.get('topics') or [])))
# `make_sim_batches.py new` → v129: only the new 🧭 方向练习 cards (v6…) of the NeetCode 150, sim_new_N, to add to tiyi/sim/<id>.json
NEWM = sys.argv[1:2] == ['new']                                     # v130: `new carl` → sim_new_carl_N
UPM = sys.argv[1:2] == ['up']                                       # v136: `up` → the ⬆️ 升级追问 cards of all three lists, sim_up_N
NSRC = (sys.argv[2:] or ['nc'])[0]
todo = [p for p in ps if p['src'] in ('nc', 'carl', 'ext') and p.get('up')] if UPM else [p for p in ps if (p['src'] == NSRC and len(p.get('vary') or []) > 6) if NEWM] or [p for p in ps if not NEWM and p['src'] in ('nc', 'carl', 'ext') and len(p.get('vary') or []) >= 6]
n = 0
for b in range(0, len(todo), 30 if NEWM else 15):
    part = todo[b:b + (30 if NEWM else 15)]; n += 1; txt = []
    for p in part:
        txt.append('=== ID: %s（%s / %s）\n' % (p['id'], p.get('name'), p.get('cn')))
        lvs = [('u%d' % k, '⬆️ 升级追问 %d' % (k + 1)) for k in range(len(p['up']))] if UPM else [('v%d' % k, '🧭 方向练习 %d' % (k - 5)) for k in range(6, len(p['vary']))] if NEWM else LV
        for lv, name in lvs:
            v = (p['up'] if lv[0] == 'u' else p['vary'])[int(lv[1:])]
            txt.append('--- 卡 %s：%s「%s」\n改了：%s → %s\n题目：%s\n' % (lv, name, v['title'], v.get('was', ''), v.get('now', ''), v['ask']))
        txt.append('\n')
    pre = 'sim_up_' if UPM else ('sim_new_' if NSRC == 'nc' else 'sim_new_%s_' % NSRC) if NEWM else 'sim_'
    open(os.path.join(HERE, 'in_sim', pre + '%d.txt' % n), 'w', encoding='utf-8').write(''.join(txt))
    json.dump([{'id': p['id']} for p in part], open(os.path.join(HERE, 'in_sim', pre + '%d.json' % n), 'w'))
print('site', len(ps), '| problems', len(todo), '| batches', n)
