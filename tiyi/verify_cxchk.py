"""v143: check tiyi/cxchk/<id>.json for one batch (tiyi/in_cxchk/chk_N.json, or ids): the same rules as verify_cx.py (t / s in big-O,
every letter in def, why in Chinese), plus `talk`: "ok" when the card's 面试时这样说 got the complexity right, "wrong" (with
`note`: what it says and why the code is different, ≤ 80 字) when it did not. Prints 通过 X / X. Needs only the standard library."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from verify_cx import check

if __name__ == '__main__':
    items = []
    for a in sys.argv[1:]:
        items += json.load(open(a)) if a.endswith('.json') else [{'id': a, 'cards': None}]
    ok = wrong = 0
    for it in items:
        f = os.path.join(HERE, 'cxchk', it['id'] + '.json')
        if not os.path.exists(f): print('✗', it['id'], '没有文件'); continue
        try: e = json.load(open(f, encoding='utf-8'))
        except Exception as x: print('✗', it['id'], 'JSON 错', x); continue
        lvs = it['cards'] or list((e.get('cards') or {}).keys())
        errs = check(e, lvs) + ([] if e.get('id') == it['id'] else ['id 不对'])
        for lv in lvs:
            c = (e.get('cards') or {}).get(lv) or {}
            if c.get('talk') not in ('ok', 'wrong'): errs.append('%s.talk 要写 "ok" 或 "wrong"' % lv)
            elif c['talk'] == 'wrong':
                wrong += 1
                if not (8 <= len(str(c.get('note') or '')) <= 120): errs.append('%s.talk 是 wrong，要写 note（8–120 字）' % lv)
        if errs: print('✗', it['id'], '；'.join(errs[:8]))
        else: ok += 1
    print('通过 %d / %d（其中「面试时这样说」写错的卡 %d 张）' % (ok, len(items), wrong))
