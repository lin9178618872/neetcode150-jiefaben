"""tiyi/chipctx/<id>.json (line numbers) → tiyi/chipctx.json {id: {s|b: {line code stripped: {chip: text}}}} for zt/chip.js (window.NC_CHIP)."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from common import page_data
from make_chip_batches import items
out = {}; n = 0
for p in page_data():
    f = os.path.join(HERE, 'chipctx', p['id'] + '.json')
    if p['src'] not in ('nc', 'carl', 'ext') or not os.path.exists(f): continue
    d = json.load(open(f, encoding='utf-8')); it = items(p); o = {}
    for k, kk in (('sol', 's'), ('brg', 'b')):
        m = {}
        for ln, code, ex, cs in it[k]:
            g = (d.get(k) or {}).get(str(ln)) or {}
            g = {c: g[c] for c in cs if isinstance(g.get(c), str)}
            if g: m.setdefault(code.strip(), {}).update(g); n += len(g)
        if m: o[kk] = m
    if o: out[p['id']] = o
json.dump(out, open(os.path.join(HERE, 'chipctx.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print('chipctx: %d problems, %d chips' % (len(out), n))
