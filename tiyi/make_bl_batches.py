"""宝宝题 2 逻辑清单 for 代码随想录 + 接着刷: batches for the agents → in_bl/<name>.txt (per problem: id, 原题, 宝宝题 2 title, task,
the baby_bridge sentence, the answer code) + in_bl/<name>.json [ids]; answers go to bb2_logic/<name>.json {id: [tag, how]}"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from common import page_data
ps = [p for p in page_data() if p['src'] in ('carl', 'ext')]
groups = []
for src, per in (('carl', 56), ('ext', 81)):
    sp = [p for p in ps if p['src'] == src]
    for k, i in enumerate(range(0, len(sp), per)):
        groups.append(('%s_%d' % (src, k + 1), sp[i:i + per]))
for name, part in groups:
    out = []
    for p in part:
        b = json.load(open(os.path.join(HERE, 'bb2', p['id'] + '.json'), encoding='utf-8'))
        out.append('=== %s\n原题：%s %s（%s）\n宝宝题 2「%s」：%s\n为什么练它：%s\n答案代码：\n%s\n' % (
            p['id'], p.get('n'), p.get('cn') or p['name'], p['cat'], b['title'], (b.get('plain') or {}).get('one', ''),
            b.get('baby_bridge', ''), b['code'].rstrip()))
    open(os.path.join(HERE, 'in_bl', name + '.txt'), 'w', encoding='utf-8').write('\n'.join(out))
    json.dump([p['id'] for p in part], open(os.path.join(HERE, 'in_bl', name + '.json'), 'w'), ensure_ascii=False)
    print(name, len(part))
