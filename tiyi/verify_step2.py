"""v165 two new steps between 🍼 宝宝题 and 🧩 热身小题 on NeetCode 150 (the user: 「宝宝题跟热身小题跨度太大了…再做一个宝宝题2…内容是原题的
重点句」, then chose the outline's two steps): 🍼 宝宝题 2 (tiyi/bb2/<id>.json — a basic skill the original needs that the baby did
not practise) and 🌉 过渡题 (tiyi/brg/<id>.json — the original's 重点句: a ★ key line the baby did not cover, on its own). Both are
the baby's card format (verify_baby2.check, without s2; bb2 also has baby_bridge) plus the ladder: 宝宝题 < 宝宝题 2, 宝宝题 < 过渡题 ≤
热身小题 in length, no card copies another, 过渡题 links a ★ line the baby did not. python verify_step2.py tiyi/in_step2/<name>.json"""
import json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import verify_baby2 as vb

PAD_S2 = '这一段只是占位，宝宝题 2 和过渡题不显示总结。'

def body(code): return [l for l in (code or '').split('\n') if l.strip()]
def norm(code): return re.sub(r'\s+', '', re.sub(r'def\s+\w+', 'def', code or ''))

def check(it, kind, e, other):
    if not isinstance(e, dict): return ['不是一个对象']
    e2 = {k: v for k, v in e.items() if k != 'baby_bridge'}
    e2['s2'] = PAD_S2
    errs = [x for x in vb.check(it, e2) if not x.startswith('代码太长了') and '宝宝题写成一个普通函数' not in x]
    code = e.get('code') or ''
    n, nb, nm = len(body(code)), len(body(it['baby_code'])), len(body(it['mini_code']))
    if 'class ' in code: errs.append('写成一个普通函数，不要 class')
    if len(code.split('\n')) > 10: errs.append('代码最多 10 行（现在 %d 行）' % len(code.split('\n')))
    if n <= nb: errs.append('要比宝宝题多一步（宝宝题 %d 行，这里 %d 行）' % (nb, n))
    if kind == 'brg' and n > max(nm, nb + 2): errs.append('过渡题不能比热身小题长（热身小题 %d 行，这里 %d 行）' % (nm, n))
    for nm_, c in (('宝宝题', it['baby_code']), ('热身小题', it['mini_code']), ('另一张新卡', other)):
        if c and norm(c) == norm(code): errs.append('代码和%s一模一样' % nm_)
    if kind == 'bb2':
        vb.zh(errs, 'baby_bridge', e.get('baby_bridge'), 15, 220)
    elif set(e) - vb.KEYS - {'s2'}: errs.append('过渡题不要 baby_bridge 这些多余的字段')
    if kind == 'brg':
        ls = set((e.get('link') or {}).get('lines') or [])
        new_star = [x for x in it['star'] if x not in it['baby_lines']]
        if new_star and not ls & set(new_star):
            errs.append('过渡题要练原题的重点句：link.lines 至少包含一行宝宝题没练过的 ★ 关键行（%s）' % ', '.join(map(str, new_star)))
        elif not new_star and not ls - set(it['baby_lines']):
            errs.append('过渡题的 link.lines 要有宝宝题没练过的行')
    return errs

if __name__ == '__main__':
    items = []
    for a in sys.argv[1:]: items += json.load(open(a, encoding='utf-8'))
    ok = tot = 0
    for it in items:
        es = {}
        for kind in ('bb2', 'brg'):
            f = os.path.join(HERE, kind, it['id'] + '.json')
            try: es[kind] = json.load(open(f, encoding='utf-8'))
            except FileNotFoundError: es[kind] = None
            except Exception as x: es[kind] = 'JSON 错 %s' % x
        for kind, other in (('bb2', 'brg'), ('brg', 'bb2')):
            tot += 1
            e = es[kind]
            if e is None: print('✗', it['id'], kind, '没有文件'); continue
            if isinstance(e, str): print('✗', it['id'], kind, e); continue
            errs = check(it, kind, e, (es[other] or {}).get('code') if isinstance(es[other], dict) else '')
            if errs: print('✗', it['id'], kind, '；'.join(errs[:8]))
            else: ok += 1
    print('通过 %d / %d' % (ok, tot))
