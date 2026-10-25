"""v155 🤔 代码为什么这样写 on the cards (tiyi/make_cwhy_batches.py): tiyi/cwhy/<id>.json = {id, cards: {lv: {intro, points, end}}},
each card like tiyi/why (verify_why.check) but against the card's own answer code; 🍼 2–5 points, 🧩 3–6, ⭐ 3–7.
python verify_cwhy.py tiyi/in_cwhy/<name>.json → 通过 X / X (cards)"""
import json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from verify_why import prob, text
from make_plain_batches import card
from make_cwhy_batches import KINDS, cards
from evo_common import need_lines

def check(pid, lv, e):
    errs = []
    if not isinstance(e, dict) or set(e) != {'intro', 'points', 'end'}: return ['字段要正好是 intro、points、end']
    code = card(prob(pid), lv)['code']
    lines = code.split('\n'); need = need_lines(code)
    text(errs, 'intro', e['intro'], 15, 160); text(errs, 'end', e['end'], 15, 160)
    lo, hi = KINDS.get(lv, (3, 7))
    pts = e['points']
    if not isinstance(pts, list) or not (lo <= len(pts) <= hi): return errs + ['points 要 %d–%d 条' % (lo, hi)]
    used = set()
    norm = lambda s: re.sub(r'\s+', '', s)
    for k, pt in enumerate(pts):
        nm = '第 %d 条' % (k + 1)
        if not isinstance(pt, dict) or set(pt) != {'need', 'code', 'lines', 'why'}: errs.append('%s 要正好有 need、code、lines、why' % nm); continue
        text(errs, nm + ' need', pt['need'], 6, 80); text(errs, nm + ' why', pt['why'], 15, 220)
        ls = pt['lines']
        if not isinstance(ls, list) or not ls or not all(isinstance(x, int) and x in need for x in ls):
            errs.append('%s lines 要是答案里有代码的行号（%s）' % (nm, need[:3] + ['…'])); continue
        used |= set(ls)
        qs = re.findall(r'`([^`]+)`', pt['code'] if isinstance(pt['code'], str) else '')
        if not qs: errs.append('%s code 要用反引号原样引用那几行的代码' % nm)
        elif not all(any(norm(q) in norm(lines[x - 1]) for x in ls) for q in qs):
            errs.append('%s code 里反引号的代码要在 lines 那几行里原样找得到' % nm)
    body = [x for x in need if not re.match(r'\s*(class|def)\s', lines[x - 1])]
    if body and len(used & set(body)) < 0.5 * len(body): errs.append('这些条一共只讲到 %d / %d 行代码，至少要讲到一半' % (len(used & set(body)), len(body)))
    return errs

if __name__ == '__main__':
    items = []
    for a in sys.argv[1:]: items += json.load(open(a, encoding='utf-8'))
    ok = tot = 0
    for it in items:
        f = os.path.join(HERE, 'cwhy', it['id'] + '.json')
        tot += len(it['lvs'])
        if not os.path.exists(f): print('✗', it['id'], '没有文件'); continue
        try: j = json.load(open(f, encoding='utf-8'))
        except Exception as x: print('✗', it['id'], 'JSON 错', x); continue
        if j.get('id') != it['id'] or not isinstance(j.get('cards'), dict): print('✗', it['id'], '要是 {"id", "cards": {卡: …}}'); continue
        for lv in it['lvs']:
            if lv not in j['cards']: print('✗', it['id'], lv, '没写'); continue
            errs = check(it['id'], lv, j['cards'][lv])
            if errs: print('✗', it['id'], lv, '；'.join(errs[:6]))
            else: ok += 1
        extra = set(j['cards']) - {c[0] for c in cards(prob(it['id']))}
        if extra: print('✗', it['id'], '多了不要的卡', sorted(extra)); ok -= len(extra)
    print('通过 %d / %d' % (ok, tot))
