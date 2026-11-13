"""verify_sv.py <name>: star_logic/<name>.json has [type, how] for every ⭐ card of in_sv/<name>.json; one of the 18 原题 types; 12–100 chars ending in 。;
balanced backticks; every backticked snippet appears in that card's answer code (spaces ignored; `…` / `...` may join two parts)"""
import json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
TAGS = {'hash', 'twoptr', 'window', 'prefix', 'stack', 'bsearch', 'linked', 'tree', 'graph', 'graph2', 'heap', 'back', 'trie', 'dp', 'greedy', 'sort', 'math', 'bit'}
sq = lambda s: re.sub(r'\s+', '', s)
name = sys.argv[1]
meta = json.load(open(os.path.join(HERE, 'in_sv', name + '.json'), encoding='utf-8'))
f = os.path.join(HERE, 'star_logic', name + '.json')
got = json.load(open(f, encoding='utf-8')) if os.path.exists(f) else {}
bad, n = [], 0
for pid, cards in meta.items():
    for lv, code in cards.items():
        n += 1; v = (got.get(pid) or {}).get(lv); where = pid + ':' + lv
        if not (isinstance(v, list) and len(v) == 2): bad.append(where + ' missing'); continue
        tag, how = v
        if tag not in TAGS: bad.append(where + ' unknown tag ' + str(tag)); continue
        if not isinstance(how, str) or not 12 <= len(how) <= 100: bad.append(where + ' length %d (12–100)' % len(how or '')); continue
        if how.count('`') % 2: bad.append(where + ' unbalanced backticks'); continue
        if not how.endswith('。'): bad.append(where + ' should end with 。'); continue
        c = sq(code)
        for sn in re.findall(r'`([^`]+)`', how):
            parts = [x for x in re.split(r'\.\.\.|…', sn) if x.strip()]
            if not all(sq(x) in c for x in parts): bad.append(where + ' snippet not in its code: `' + sn + '`'); break
extra = [k for k in got if k not in meta]
if extra: bad.append('ids not in this batch: ' + ', '.join(extra[:5]))
for b in bad[:30]: print(b)
print('通过 %d / %d' % (n - len([b for b in bad if not b.startswith('ids')]), n))
