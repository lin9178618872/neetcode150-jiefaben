"""Inputs for the v124 overlap scan: tiyi/v5dup/site.txt (every site problem: id, LeetCode number, name) and
tiyi/v5dup/cards_N.txt (each new 🏢 大厂面试追问 3 card: the problem it belongs to, its title and the full ask)."""
import glob, json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from common import page_data
ps = page_data(); by = {p['id']: p for p in ps}
with open(os.path.join(HERE, 'v5dup', 'site.txt'), 'w', encoding='utf-8') as f:
    for p in ps:
        m = re.search(r'problems/([^/]+)', str(p.get('lc', '')))
        f.write('%s | %s\n' % (p['id'], p.get('name', '')) if not m or m.group(1) in p['id'] else '%s (%s) | %s\n' % (p['id'], m.group(1), p.get('name', '')))
cards = []
for fn in sorted(glob.glob(os.path.join(HERE, 'vary5', '*.json'))):
    pid = os.path.basename(fn)[:-5]; v = json.load(open(fn, encoding='utf-8'))['var']; p = by[pid]
    cards.append('=== %s (%s)\n标题：%s\n题目：%s\n' % (pid, p.get('name', ''), v['title'], v['ask']))
n = 4; k = (len(cards) + n - 1) // n
for i in range(n):
    open(os.path.join(HERE, 'v5dup', 'cards_%d.txt' % (i + 1)), 'w', encoding='utf-8').write('\n'.join(cards[i * k:(i + 1) * k]))
print('site', len(ps), '| cards', len(cards))
