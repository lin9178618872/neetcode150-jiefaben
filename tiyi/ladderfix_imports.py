"""🪜 台阶修改: the agents put `import heapq` / `from collections import deque` on line 2, inside the function (the checker
first wanted `def` on line 1). The page's other cards have it on line 1, above the def: move it back up, swapping lines 1 and 2
of that card's code and of its explanations, and every line number that points into that card (the 🔍 rows and 🪜 steps).
Writes the tiyi/ladderfix files in place (a copy first in tiyi/ladderfix.before-imports/)."""
import json, glob, os, re, shutil
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, 'ladderfix')
BAK = os.path.join(HERE, 'ladderfix.before-imports')
if not os.path.exists(BAK): shutil.copytree(SRC, BAK)
sw = lambda n: 2 if n == 1 else 1 if n == 2 else n
n_cards = 0
for f in sorted(glob.glob(os.path.join(SRC, '*.json'))):
    j = json.load(open(f, encoding='utf-8')); changed = False
    for lv, side_rows in (('baby', [('mini', 'b2m', 'b')]), ('mini', [('mini', 'b2m', 'm'), ('mini', 'm2s', 'm'), ('mid', 'm2d', 'm')]),
                          ('mid', [('mid', 'm2d', 'd'), ('mid', 'm2s', 'd')])):
        c = j.get(lv)
        if not (c and c.get('code')): continue
        L = c['code'].split('\n')
        if len(L) < 2 or not L[0].startswith('def ') or not re.match(r'\s+(import|from)\s', L[1]): continue
        L[0], L[1] = L[1].strip(), L[0]
        c['code'] = '\n'.join(L)
        if isinstance(c.get('ex'), list) and len(c['ex']) >= 2: c['ex'][0], c['ex'][1] = c['ex'][1], c['ex'][0]
        for owner, key, side in side_rows:
            rows = ((j.get(owner) or {}).get(key) or {}).get('rows')
            for r in rows or []: r[side] = [sw(x) for x in r.get(side, [])]
        # 🪜 steps that build this card: the 热身小题's steps lead to the 进阶小题
        if lv == 'mid' and isinstance((j.get('mini') or {}).get('evo'), dict):
            e = j['mini']['evo']; e['base'] = [sw(x) for x in e.get('base', [])]
            for st in e.get('steps', []): st['lines'] = sorted(sw(x) for x in st.get('lines', []))
        changed = True; n_cards += 1
        print(j['id'], lv, '→', L[0])
    if changed: json.dump(j, open(f, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('cards with the import moved up:', n_cards)
