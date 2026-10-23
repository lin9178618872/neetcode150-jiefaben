"""🏢 大厂真题 as a 4th 题单 (src 'zt', ids zt-<slug>): every algorithm problem the 15 big overseas companies asked in 近两年 that
the site does not have yet and that is free on LeetCode (🔒 ones have no public statement) — from freq/zhenti.json.
Most asked first: how many of the 15 asked it in 近两年, then how high up in each (1 − (rank − 1)/count, summed), then
the number. Batches: 1 = asked by ≥5 companies, 2 = 3–4, 3 = 2, 4 = 1. → zt/picked.json [{slug, n, title, cn, diff, cos,
h, batch}]"""
import json, os, collections
HERE = os.path.dirname(os.path.abspath(__file__))
d = json.load(open(os.path.join(HERE, '..', 'freq', 'zhenti.json'), encoding='utf-8'))
Q, C, BIG = d['q'], d['c'], d['meta']['big']
COL = 4                                                   # 近两年
cos, h = collections.defaultdict(list), collections.Counter()
for c in BIG:
    rs = sorted((r for r in C[c] if r[COL] > 0), key=lambda r: -r[COL])
    rank = 0
    for k, r in enumerate(rs):
        if k == 0 or r[COL] < rs[k - 1][COL]:
            rank = k + 1
        cos[r[0]].append(c)
        h[r[0]] += 1 - (rank - 1) / len(rs)
picked = [q for q in cos if not Q[q][6] and not Q[q][5]]
picked.sort(key=lambda q: (-len(cos[q]), -h[q], Q[q][1]))
batch = lambda n: 1 if n >= 5 else 2 if n >= 3 else 3 if n == 2 else 4
out = [{'slug': Q[q][0], 'n': Q[q][1], 'title': Q[q][2], 'cn': Q[q][3], 'diff': ['Easy', 'Medium', 'Hard'][Q[q][4]],
        'cos': cos[q], 'h': round(h[q], 2), 'batch': batch(len(cos[q]))} for q in picked]
json.dump(out, open(os.path.join(HERE, 'picked.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
print('picked', len(out), dict(sorted(collections.Counter(x['batch'] for x in out).items())))
print('first', [(x['n'], x['cn']) for x in out[:6]])
