"""Batches for 🏢 大厂面试追问: the problem's block from the 一题多变 batches (in/vary_N.txt: the problem, its example, its own
solution with line numbers and every line's explanation) plus the problem's two variants, which the new one must not repeat.
Writes tiyi/in/vary3_N.json (ids, for verify_vary3.py) and tiyi/in/vary3_N.txt (for the writer)."""
import glob, json, os, sys
IN_DIR = os.environ.get('TIYI_IN') or os.path.join(os.path.dirname(os.path.abspath(__file__)), 'in')   # batches of one list can go elsewhere
os.makedirs(IN_DIR, exist_ok=True)
HERE = os.path.dirname(os.path.abspath(__file__))
NB = int(os.environ.get('TIYI_NB', 40))
SEEDS = {'two-integer-sum', 'count-number-of-islands'}
blocks, order = {}, []
for f in sorted(glob.glob(os.path.join(IN_DIR, 'vary_*.txt')), key=lambda x: int(os.path.basename(x)[5:-4])):
    for part in open(f, encoding='utf-8').read().split('=== ID: ')[1:]:
        pid = part.split('\n', 1)[0].strip()
        if pid in SEEDS or pid in blocks: continue
        blocks[pid] = '=== ID: ' + part.rstrip('\n') + '\n'
        order.append(pid)
for pid in order:
    vs = json.load(open(os.path.join(HERE, 'vary', pid + '.json'), encoding='utf-8'))['vars']
    have = '已经有的两个变式（大厂面试追问不要和它们一样）：' + '；'.join('变式 %d「%s」：原题 %s → 改成 %s' % (k + 1, v['title'], v['was'], v['now']) for k, v in enumerate(vs))
    b = blocks[pid]
    i = b.index('\n', b.index('已经有的小题')) + 1
    blocks[pid] = b[:i] + have + '\n' + b[i:]
n = len(order)
cuts = [round(k * n / NB) for k in range(NB + 1)]
for k in range(NB):
    part = order[cuts[k]:cuts[k + 1]]
    json.dump([{'id': p} for p in part], open(os.path.join(IN_DIR, 'vary3_%d.json' % (k + 1)), 'w', encoding='utf-8'), ensure_ascii=False)
    open(os.path.join(IN_DIR, 'vary3_%d.txt' % (k + 1)), 'w', encoding='utf-8').write('\n'.join(blocks[p] for p in part))
print('problems', n, '| batches', NB, '| sizes', sorted(set(cuts[k + 1] - cuts[k] for k in range(NB))))
