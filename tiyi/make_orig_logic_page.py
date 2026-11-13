"""原题逻辑清单 (NeetCode 150 / 代码随想录 / 接着刷): every original problem with its logic type (agents → orig_logic/<batch>.json,
verify_ol.py), its ⭐ 口诀 (p.sum.rhyme) and one-line way (p.sum.sum) → docs/orig_logic.html (published as its own artifact)"""
import json, os, sys
from collections import Counter
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from common import page_data
from make_bb2_logic_page import CAT
TYPES = {}
d = os.path.join(HERE, 'orig_logic')
for f in sorted(os.listdir(d)):
    if f.endswith('.json'): TYPES.update(json.load(open(os.path.join(d, f), encoding='utf-8')))
rows, missing = [], []
for p in page_data():
    if p['src'] not in ('nc', 'carl', 'ext'): continue
    if p['id'] not in TYPES: missing.append(p['id']); continue
    sm = p.get('sum') or {}
    rows.append({'id': p['id'], 'src': p['src'], 'n': p['n'], 'cn': p.get('cn') or p['name'], 'en': p['name'], 'cat': p['cat'],
                 'zh': CAT.get(p['cat'], p['cat']), 'title': sm.get('rhyme', ''), 'one': '', 'how': sm.get('sum', ''), 'tag': TYPES[p['id']]})
if missing: print('not typed yet:', len(missing))
tpl = open(os.path.join(HERE, 'orig_logic_tpl.html'), encoding='utf-8').read()
out = os.path.join(os.path.dirname(HERE), 'docs', 'orig_logic.html')
open(out, 'w', encoding='utf-8').write(tpl.replace('/*DATA*/[]', json.dumps(rows, ensure_ascii=False)))
json.dump({r['id']: r['tag'] for r in rows}, open(os.path.join(HERE, 'olgc.json'), 'w', encoding='utf-8'), separators=(',', ':'))
print('wrote', out, dict(Counter(r['src'] for r in rows)))
