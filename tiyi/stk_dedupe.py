"""All 665 stickers at once: list every clash of the first two emoji (what the list shows) across batches.
Writes tiyi/in/stk_dups.txt (for the helper who fixes them) and stk_dups.json (the IDs to change); prints a summary.
The first problem of a clash in page order (NeetCode, then 代码随想录, then 接着刷) keeps its sticker."""
import json, os, sys, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import HERE, page_data
order = [p['id'] for p in page_data()]
cards = {pid: json.load(open(os.path.join(HERE, 'out', pid + '.json'), encoding='utf-8')) for pid in order}
st = {}
for pid in order:
    f = os.path.join(HERE, 'sticker', pid + '.json')
    if os.path.exists(f): st[pid] = json.load(open(f, encoding='utf-8'))
groups = collections.defaultdict(list)
for pid in order:
    if pid in st: groups[''.join(st[pid]['sym'][:2])].append(pid)
change = [pid for k, v in groups.items() if len(v) > 1 for pid in v[1:]]
used = sorted(groups)
out = ['所有题目已经用过的「前两个 emoji」（改的时候不能和这些一样）：', ' '.join(used), '']
for k, v in groups.items():
    if len(v) < 2: continue
    out.append('### 撞车：%s（保留 %s，改后面的）' % (k, v[0]))
    for pid in v:
        c = cards[pid]
        out += ['=== ID: %s%s' % (pid, '' if pid != v[0] else '（保留，不用改）'), '一句话：' + c['one'], '现在的贴纸：' + json.dumps(st[pid], ensure_ascii=False)]
    out.append('')
open(os.path.join(HERE, 'in', 'stk_dups.txt'), 'w', encoding='utf-8').write('\n'.join(out))
json.dump([{'id': pid, 'name': pid} for pid in change], open(os.path.join(HERE, 'in', 'stk_dups.json'), 'w', encoding='utf-8'), ensure_ascii=False)
print('stickers', len(st), '/', len(order), '| clash groups', sum(1 for v in groups.values() if len(v) > 1), '| stickers to change', len(change))
