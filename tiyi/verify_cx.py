"""v142: check tiyi/cx/<id>.json for one batch (tiyi/in_cx/cx_N.json, or ids): every listed card, t / s in big-O form,
every letter in them explained in def, why a short Chinese sentence. Prints 通过 X / X."""
import json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
OPS = {'log', 'O', 'sqrt', 'min', 'max', 'add', 'get', 'put', 'pop', 'push', 'top'}

def letters(s):
    out = set()
    for o in re.findall(r'O\(((?:[^()]|\([^()]*\))*)\)', s):
        out |= {w for w in re.findall(r'[A-Za-z_][A-Za-z_0-9]*', o) if w not in OPS}
    return out

def bigo(s):
    if not isinstance(s, str) or 'O(' not in s or len(s) > 70: return False
    return s.count('(') == s.count(')')

def check(e, lvs):
    errs = []
    cs = e.get('cards') if isinstance(e, dict) else None
    if not isinstance(cs, dict): return ['没有 cards']
    if set(cs) != set(lvs): errs.append('卡不对：少 %s 多 %s' % (sorted(set(lvs) - set(cs)), sorted(set(cs) - set(lvs))))
    for lv in lvs:
        c = cs.get(lv)
        if not isinstance(c, dict): continue
        for k in ('t', 's'):
            if not bigo(c.get(k)): errs.append('%s.%s 不是大 O：%r' % (lv, k, c.get(k)))
        d, w = str(c.get('def') or ''), str(c.get('why') or '')
        if not (2 <= len(d) <= 80): errs.append('%s.def 长度 %d' % (lv, len(d)))
        if not (12 <= len(w) <= 110): errs.append('%s.why 长度 %d（要 12–110）' % (lv, len(w)))
        for x in (d, w):
            if not re.search(r'[一-鿿]', x) or re.search(r'[A-Za-z]{3,}(\s+[A-Za-z]{2,}){3,}', x): errs.append('%s 要用中文写：%s' % (lv, x[:30]))
        ls = letters(str(c.get('t')) + ' ' + str(c.get('s')))
        miss = [l for l in ls if not re.search(r'(?<![A-Za-z_])%s(?![A-Za-z_0-9])' % re.escape(l), d)]
        if miss: errs.append('%s.def 没说明字母 %s' % (lv, '、'.join(sorted(miss))))
    return errs

if __name__ == '__main__':
    items = []
    for a in sys.argv[1:]:
        items += json.load(open(a)) if a.endswith('.json') else [{'id': a, 'cards': None}]
    ok = 0
    for it in items:
        f = os.path.join(HERE, 'cx', it['id'] + '.json')
        if not os.path.exists(f): print('✗', it['id'], '没有文件'); continue
        try: e = json.load(open(f, encoding='utf-8'))
        except Exception as x: print('✗', it['id'], 'JSON 错', x); continue
        lvs = it['cards'] or list((e.get('cards') or {}).keys())
        errs = check(e, lvs) + ([] if e.get('id') == it['id'] else ['id 不对'])
        if errs: print('✗', it['id'], '；'.join(errs[:8]))
        else: ok += 1
    print('通过 %d / %d' % (ok, len(items)))
