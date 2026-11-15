"""v188 check the 拆开写法 rewrites of the 🧩 热身小题: python verify_simp_mini.py tiyi/in_simp/m_N   (m_N.json = meta, m_N_out.json =
[{id, lv, code, ex, hint, idea, why, en_hint, cx_why, logic, cwhy, b2m_rows, m2s_rows, evo}]). The card = tiyi/mini2/<id>.json with
those put in; it must pass verify_mini2.check (runs the tests; b2m, m2s, evo, ex …) except 「热身小题不能比原题长」 (a warning), keep its
def line, use none of the one-line tricks, and its 🤔 and 逻辑清单 sentence must fit the new code. m2s / evo may quote the ORIGINAL's
code (the first solution keeps its tricks), so only the other texts are checked for the old tricks. Needs python 3.12."""
import copy, json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import verify_mini2 as vm
import verify_cwhy as vc
from make_simp_batches import bad_kinds
from verify_simp import TAGS, TRICK, sq

FIELDS = ['code', 'ex', 'hint', 'idea', 'why', 'en_hint', 'cx_why', 'logic', 'cwhy', 'b2m_rows', 'm2s_rows', 'evo']
WARN = ('热身小题不能比原题长', '代码太长了（')   # the 12-line limit of verify_mini2 → our own 14 below

def merged(old, o):
    e = copy.deepcopy(old)
    for k in ('code', 'ex', 'hint', 'idea', 'why', 'evo'): e[k] = o.get(k)
    if isinstance(e.get('en'), dict): e['en']['hint'] = o.get('en_hint')
    if isinstance(e.get('cx'), dict): e['cx']['why'] = o.get('cx_why')
    e['b2m'] = {'rows': o.get('b2m_rows')}; e['m2s'] = {'rows': o.get('m2s_rows')}
    return e

def texts(o):
    out = list(o.get('ex') or []) + list(o.get('why') or []) + [o.get('hint'), o.get('idea'), o.get('cx_why')]
    if o.get('logic'): out.append(o['logic'][1])
    cw = o.get('cwhy') or {}
    out += [cw.get('intro'), cw.get('end')] + [x for pt in (cw.get('points') or []) for x in (pt.get('need'), pt.get('code'), pt.get('why'))]
    out += [r.get('why') for r in (o.get('b2m_rows') or []) if isinstance(r, dict)]
    return [t for t in out if isinstance(t, str)]

def check(it, o):
    errs, warns = [], []
    if not isinstance(o, dict) or set(o) != set(FIELDS) | {'id', 'lv'}: return ['字段要正好是 id、lv、%s' % '、'.join(FIELDS)], []
    old = json.load(open(os.path.join(HERE, 'mini2', it['id'] + '.json'), encoding='utf-8'))
    code = o.get('code') or ''
    if not isinstance(code, str) or not code.strip(): return ['没有 code'], []
    left = bad_kinds(code)
    if left: errs.append('还在用：%s——要拆成普通的 if / for / def 几行' % '、'.join(left))
    if code.split('\n')[0] != old['code'].split('\n')[0]: errs.append('第一行（def …）要和原来一字不差：%s' % old['code'].split('\n')[0])
    if sq(code) == sq(old['code']): errs.append('代码没有改')
    nb = len([l for l in code.split('\n') if l.strip()])
    multi = lambda c: sum(1 for l in c.split('\n') if re.match(r'\s*\w+\s*,\s*\w+(\s*,\s*\w+)*\s*=[^=]', l) or re.match(r'\s*\w+\s*=\s*\w+\s*=[^=]', l))
    def oneline(c):
        import ast
        try: t = ast.parse(c)
        except SyntaxError: return 0
        return sum(1 for n in ast.walk(t) if isinstance(n, (ast.For, ast.While, ast.If, ast.With)) and n.body and n.body[0].lineno == n.lineno)
    fm = lambda c: len(re.findall(r'\b(map|filter|reduce)\(|\.strip\(\)', c))
    if fm(code) > fm(old['code']): errs.append('不要用 map( / filter( / .strip() 来代替循环，写普通的 for / if / append')
    if oneline(code) > oneline(old['code']): errs.append('不要把 for / if / while 和下面那句写在同一行，冒号后面换行再缩进')
    if multi(code) > multi(old['code']): errs.append('不要把几个变量挤在一行赋值（像 `a, b = 1, 2` 或 `a = b = 0`），一行写一个')
    # checked by hand (v188): splitting these cleanly needs more lines; clearer beats shorter
    cap = {'course-schedule-ii': 20, 'ext-move-pieces-to-obtain-a-string': 17, 'course-schedule': 15, 'median-of-two-sorted-arrays': 16, 'ext-number-of-ways-to-arrive-at-destination': 15}.get(it['id'], 14)
    if nb > cap: errs.append('代码太长：最多 %d 行，现在 %d 行' % (cap, nb))
    e = merged(old, o)
    for x in vm.check(it, e): (warns if x.startswith(WARN) else errs).append(x)
    for t in texts(o):
        m = TRICK.search(t)
        if m: errs.append('文字里还在讲旧写法：%s' % m.group(0)[:60]); break
    if it['has_cwhy']:
        vc.card = lambda p, lv: {'code': code}
        errs += ['🤔 ' + x for x in vc.check(it['id'], 'mini', o.get('cwhy'))]
    elif o.get('cwhy') is not None: errs.append('这张卡原来没有 🤔，cwhy 写 null')
    v = o.get('logic')
    if it['has_logic']:
        if not (isinstance(v, list) and len(v) == 2 and v[0] in TAGS and isinstance(v[1], str) and 12 <= len(v[1]) <= 95 and v[1].endswith('。') and v[1].count('`') % 2 == 0):
            errs.append('logic 要是 [种类, 一句话]（种类不变，一句话 12–95 字、以。结尾）')
        else:
            for s in re.findall(r'`([^`]+)`', v[1]):
                if sq(s) not in sq(code): errs.append('logic 那句话里的 `%s` 不在新代码里' % s); break
    elif v is not None: errs.append('这张卡没有逻辑清单，logic 写 null')
    return errs, warns

if __name__ == '__main__':
    base = sys.argv[1]
    meta = json.load(open(base + '.json', encoding='utf-8'))
    try: outs = {o.get('id'): o for o in json.load(open(base + '_out.json', encoding='utf-8'))}
    except Exception as x: print('✗ 输出文件读不出来：', x); sys.exit(1)
    ok = 0
    for it in meta:
        o = outs.get(it['id'])
        if o is None: print('✗', it['id'], '没有写'); continue
        errs, warns = check(it, o)
        if errs: print('✗', it['id'], '；'.join(errs[:8]))
        else:
            ok += 1
            if warns: print('  (提醒)', it['id'], '；'.join(warns))
    print('通过 %d / %d' % (ok, len(meta)))
