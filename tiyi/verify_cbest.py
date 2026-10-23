"""v146: check tiyi/cbest/<problem>.json for one batch (tiyi/in_cbest/cb_N.json or pilot.json): every listed ⭐ card's 🏆 answer,
with the same rules as tiyi/verify_best.py (fields, every line explained, complexity, the card's tests + 200 random inputs
answered the same as the card's own answer). Standard library only. Prints 通过 X / X (cards)."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from verify_best import check

if __name__ == '__main__':
    items = []
    for a in sys.argv[1:]: items += json.load(open(a, encoding='utf-8'))
    ok = 0
    for it in items:
        f = os.path.join(HERE, 'cbest', it['pid'] + '.json')
        if not os.path.exists(f): print('✗', it['id'], '没有文件'); continue
        try: doc = json.load(open(f, encoding='utf-8'))
        except Exception as x: print('✗', it['id'], 'JSON 错', x); continue
        e = (doc.get('cards') or {}).get(it['lv'])
        if doc.get('id') != it['pid']: print('✗', it['id'], 'id 要写 %s' % it['pid']); continue
        if not isinstance(e, dict): print('✗', it['id'], 'cards 里没有 %s' % it['lv']); continue
        errs = check(dict(it, id=it['pid']), dict(e, id=it['pid']))
        if errs: print('✗', it['id'], '；'.join(errs[:8]))
        else: ok += 1
    print('通过 %d / %d' % (ok, len(items)))
