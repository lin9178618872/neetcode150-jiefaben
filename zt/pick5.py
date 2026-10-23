"""Batch 5 of 🏢 大厂真题 (2026-10-14, the user: 「补上中频大厂题目」): the free problems the site still lacks that were NOT asked
in 近两年 (so not in batches 1–4) but that at least 4 of the 15 big companies asked at some time (all-time list), most asked
first (companies, then summed all-time rank weight). Appended to zt/picked.json with batch 5 (backup picked.before-b5.json)."""
import json, os, collections
HERE = os.path.dirname(os.path.abspath(__file__))
d = json.load(open(os.path.join(HERE, '..', 'freq', 'zhenti.json'), encoding='utf-8'))
Q, C, BIG = d['q'], d['c'], d['meta']['big']
COL = 5                                                   # all time
cos, h = collections.defaultdict(list), collections.Counter()
for c in BIG:
    rs = sorted((r for r in C[c] if r[COL] > 0), key=lambda r: -r[COL])
    rank = 0
    for k, r in enumerate(rs):
        if k == 0 or r[COL] < rs[k - 1][COL]: rank = k + 1
        cos[r[0]].append(c); h[r[0]] += 1 - (rank - 1) / len(rs)
picked = json.load(open(os.path.join(HERE, 'picked.json'), encoding='utf-8'))
have = {x['slug'] for x in picked}
new = [q for q in cos if not Q[q][6] and not Q[q][5] and Q[q][0] not in have and len(cos[q]) >= 4]
new.sort(key=lambda q: (-len(cos[q]), -h[q], Q[q][1]))
out = [{'slug': Q[q][0], 'n': Q[q][1], 'title': Q[q][2], 'cn': Q[q][3], 'diff': ['Easy', 'Medium', 'Hard'][Q[q][4]],
        'cos': cos[q], 'h': round(h[q], 2), 'batch': 5} for q in new]
json.dump(picked + out, open(os.path.join(HERE, 'picked.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
json.dump(['zt-' + x['slug'] for x in out], open(os.path.join(HERE, 'ids_5.json'), 'w'))
print('batch 5:', len(out), '| first', [(x['n'], x['cn'], len(x['cos'])) for x in out[:5]])
