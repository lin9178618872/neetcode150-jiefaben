"""Every sticker of all 665 problems passes the batch rules, and no two problems share their first two emoji."""
import json, os, sys, collections, subprocess, glob, re
HERE = os.path.dirname(os.path.abspath(__file__))
ok = True
for f in sorted(glob.glob(os.path.join(HERE, 'in', 'stk_[0-9]*.json')), key=lambda x: int(re.search(r'(\d+)\.json$', x).group(1))):
    r = subprocess.run([sys.executable, os.path.join(HERE, 'verify_sticker.py'), f], capture_output=True, text=True)
    last = r.stdout.strip().split('\n')[-1]
    if r.returncode: ok = False; print(os.path.basename(f), last); print(r.stdout[:600])
st = {os.path.basename(f)[:-5]: json.load(open(f, encoding='utf-8')) for f in glob.glob(os.path.join(HERE, 'sticker', '*.json'))}
g = collections.defaultdict(list)
for k, v in st.items(): g[''.join(v['sym'][:2])].append(k)
d = {k: v for k, v in g.items() if len(v) > 1}
for k, v in d.items(): print('✗ 撞车 %s: %s' % (k, ', '.join(v)))
print('stickers %d | clashes %d | %s' % (len(st), len(d), '全部通过' if ok and not d and len(st) == 665 else '还没通过'))
