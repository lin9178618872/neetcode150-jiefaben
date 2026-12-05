"""tiyi/lineshort/<id>.json (line numbers of shown_sol) → tiyi/lshort.json {id: {line code stripped: short}} for zt/lshort.js (window.NC_LSHORT)."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from common import page_data
from make_lshort_batches import items, OUT, KIND
out = {}; n = 0
for p in page_data():
    f = os.path.join(HERE, OUT, p['id'] + '.json')
    if p['src'] not in ('nc', 'carl', 'ext') or not os.path.exists(f): continue
    d = (json.load(open(f, encoding='utf-8')).get('lines') or {}); m = {}
    it = items(p); cnt = {}
    for ln, code, ex in it: cnt[code.strip()] = cnt.get(code.strip(), 0) + 1
    for ln, code, ex in it:
        t = d.get(str(ln))
        if isinstance(t, str) and t.strip():
            m.setdefault(code.strip(), t.strip()); n += 1
            # v212: two lines with the same text (two `left += 1`) each keep their own short: '#d' = {line index: [text, short]}
            if cnt[code.strip()] > 1: m.setdefault('#d', {})[str(ln - 1)] = [code.strip(), t.strip()]
    if m: out[p['id']] = m
json.dump(out, open(os.path.join(HERE, 'lshort.json' if KIND == 'sol' else 'lshort_' + KIND + '.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print(KIND + ' lshort: %d problems, %d lines' % (len(out), n))
