"""原题逻辑清单 (NeetCode 150 / 代码随想录 / 接着刷): batches for agents that only pick the logic TYPE of each original problem; the sentence
is the problem's own 📝 解题总结 p.sum.sum and 口诀 p.sum.rhyme. → in_ol/<name>.txt / .json, answers orig_logic/<name>.json {id: tag}"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from common import page_data
from evo_common import shown_sol
from make_step2_batches import stars
ps = [p for p in page_data() if p['src'] in ('nc', 'carl', 'ext')]
groups = [('ol_%d' % (k + 1), ps[i:i + 95]) for k, i in enumerate(range(0, len(ps), 95))]
for name, part in groups:
    out = []
    for p in part:
        s = shown_sol(p)['c'].rstrip('\n'); st = stars(p, s); lines = s.split('\n')
        key = '\n'.join('  ' + lines[i - 1].strip() for i in sorted(st)) or '  (none marked)'
        sm = p.get('sum') or {}
        out.append('=== %s\n原题：%s %s（%s）  分类：%s  标签：%s\n口诀：%s\n解题总结：%s\n关键行：\n%s\n' % (
            p['id'], p.get('n'), p.get('cn') or p['name'], p['name'], p['cat'], '、'.join(p.get('topics') or []),
            sm.get('rhyme', ''), sm.get('sum', ''), key))
    open(os.path.join(HERE, 'in_ol', name + '.txt'), 'w', encoding='utf-8').write('\n'.join(out))
    json.dump([p['id'] for p in part], open(os.path.join(HERE, 'in_ol', name + '.json'), 'w'), ensure_ascii=False)
    print(name, len(part))
