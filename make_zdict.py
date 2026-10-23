"""zdict.bin — the shared 32 KB preset dictionary build.rb packs every problem's details with (raw DEFLATE, one problem
at a time, so the page unpacks only the problem being opened; patch_lazy.py). Pieces that many problems repeat (JSON keys,
the 小学生 phrases, trace shapes) are put in it, the most useful last (DEFLATE reaches the end of the window cheapest).
Made ONCE and kept: every data file packed with it (also zt/zt-<batch>.js published earlier) needs the same dictionary.
usage: python3.12 make_zdict.py [--force]   (reads the problems from the built page, tiyi/common.page_data())"""
import collections, json, os, sys, zlib
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, 'tiyi'))
from common import page_data

OUT = os.path.join(HERE, 'zdict.bin')
if os.path.exists(OUT) and '--force' not in sys.argv:
    raise SystemExit('zdict.bin is already there (data files packed with it must keep it); --force makes a new one')
HEAVY_P, HEAVY_S = ['vary', 'mini', 'ti', 'baby', 'sum'], ['ex', 'tr', 'sk', 'idea']
J = lambda o: json.dumps(o, ensure_ascii=False, separators=(',', ':')).encode('utf-8')
def heavy(p):
    h = {k: p[k] for k in HEAVY_P if k in p}
    h['s'] = [{k: s[k] for k in HEAVY_S if k in s} for s in p['sols']]
    return J(h)
docs = [heavy(p) for p in page_data()]
# COVER-like: 64-byte segments scored by how many problems contain their 12-byte pieces (each piece counted once)
K, SEG, SIZE = 12, 64, 32768
df = collections.Counter()
for d in docs:
    df.update({d[i:i + K] for i in range(0, len(d) - K, 3)})
cands = collections.Counter()
for d in docs[::2]:
    for a in range(0, len(d) - SEG, SEG // 2):
        cands[d[a:a + SEG]] += 0
chosen, used, total = [], set(), 0
scored = []
for seg in cands:
    ks = {seg[i:i + K] for i in range(0, SEG - K, 3)}
    scored.append((sum(df[k] for k in ks), seg, ks))
scored.sort(key=lambda x: -x[0])
for _, seg, ks in scored:
    new = [k for k in ks if k not in used]
    if len(new) < len(ks) * 0.6: continue          # mostly covered already
    chosen.append(seg); used.update(ks); total += len(seg)
    if total >= SIZE: break
zd = b''.join(reversed(chosen))[-SIZE:]               # most useful last
def size(zd):
    n = 0
    for d in docs:
        c = zlib.compressobj(9, zlib.DEFLATED, -15, 9, zlib.Z_DEFAULT_STRATEGY, zd) if zd else zlib.compressobj(9, zlib.DEFLATED, -15, 9)
        n += len(c.compress(d) + c.flush())
    return n
sample = b''.join(d[:2000] for d in docs[::max(1, len(docs) // 40)])[-SIZE:]
a, b, c = size(b''), size(sample), size(zd)
print('problems', len(docs), '| packed one by one: no dictionary %.2f MB, sampled %.2f MB, chosen pieces %.2f MB' % (a / 1e6, b / 1e6, c / 1e6))
best = zd if c <= b else sample
open(OUT, 'wb').write(best)
print('wrote zdict.bin', len(best), 'bytes', '(chosen pieces)' if best is zd else '(sampled)')
