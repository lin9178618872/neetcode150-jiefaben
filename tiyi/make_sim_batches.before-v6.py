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
todo = [p for p in ps if p['src'] in ('nc', 'carl', 'ext') and len(p.get('vary') or []) >= 6]
n = 0
for b in range(0, len(todo), 15):
    part = todo[b:b + 15]; n += 1; txt = []
    for p in part:
        txt.append('=== ID: %s（%s / %s）\n' % (p['id'], p.get('name'), p.get('cn')))
        for lv, name in LV:
            v = p['vary'][int(lv[1])]
            txt.append('--- 卡 %s：%s「%s」\n改了：%s → %s\n题目：%s\n' % (lv, name, v['title'], v.get('was', ''), v.get('now', ''), v['ask']))
        txt.append('\n')
    open(os.path.join(HERE, 'in_sim', 'sim_%d.txt' % n), 'w', encoding='utf-8').write(''.join(txt))
    json.dump([{'id': p['id']} for p in part], open(os.path.join(HERE, 'in_sim', 'sim_%d.json' % n), 'w'))
print('site', len(ps), '| problems', len(todo), '| batches', n)
