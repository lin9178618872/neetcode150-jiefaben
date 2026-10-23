"""After all batches: run every batch's checker, then print stats + a few things worth a human look."""
import json, os, glob, subprocess, sys, collections, re, random
HERE = os.path.dirname(os.path.abspath(__file__))
tot = ok = 0
for f in sorted(glob.glob(os.path.join(HERE, 'in', 'batch_*.json')), key=lambda x: int(re.search(r'(\d+)\.json', x).group(1))):
    r = subprocess.run([sys.executable, os.path.join(HERE, 'verify.py'), f], capture_output=True, text=True)
    last = r.stdout.strip().split('\n')[-1]
    m = re.search(r'通过 (\d+) / (\d+)', last)
    ok += int(m.group(1)); tot += int(m.group(2))
    if m.group(1) != m.group(2):
        print(os.path.basename(f), last); print('\n'.join(r.stdout.strip().split('\n')[:-1][:6]))
print('ALL: 通过 %d / %d' % (ok, tot))
cards = {os.path.basename(f)[:-5]: json.load(open(f, encoding='utf-8')) for f in glob.glob(os.path.join(HERE, 'out', '*.json'))}
print('cards', len(cards))
src = collections.Counter(re.sub(r'\d', 'N', c['ex']['src']) for c in cards.values())
print('example source', dict(src))
print('story starts', collections.Counter(c['story'][:4] for c in cards.values()).most_common(6))
print('one starts', collections.Counter(c['one'][:3] for c in cards.values()).most_common(6))
L = lambda k: [len(c[k]) for c in cards.values()]
for k in ('one', 'story', 'want'):
    v = L(k); print(k, 'avg %.0f max %d' % (sum(v) / len(v), max(v)))
print('watch count', collections.Counter(len(c['watch']) for c in cards.values()))
dup = collections.Counter(c['story'] for c in cards.values())
print('duplicate stories', [s[:30] for s, n in dup.items() if n > 1])
