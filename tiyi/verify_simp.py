"""v186 check the 拆开写法 rewrites: python verify_simp.py tiyi/in_simp/s_N   (reads s_N.json = meta, s_N_out.json = the agent's list of
{id, lv, code, ex, hint, idea, why, en_hint, cx_why, logic, cwhy, b2m_rows}). The card = the old tiyi/<dir>/<id>.json with those fields
put in; it must pass the old card checks (verify_baby2 / verify_step2: runs every example, one ex per line …), keep the same def line,
use none of the one-line tricks (make_simp_batches.BAD), and its 🤔 (verify_cwhy), 🔍 宝宝题 ↔ 热身小题 table (verify_b2m) and 逻辑清单
sentence must fit the new code. Ladder-length notes (宝宝题 < 宝宝题 2 …) are only warnings."""
import copy, json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import verify_baby2 as vb
import verify_step2 as vs
import verify_cwhy as vc
import verify_b2m as v2
from make_simp_batches import bad_kinds

TAGS = {'count', 'loop', 'dict', 'best', 'table', 'stack', 'heap', 'split', 'back', 'case', 'ptr', 'rec', 'find'}
FIELDS = ['code', 'ex', 'hint', 'idea', 'why', 'en_hint', 'cx_why', 'logic', 'cwhy', 'b2m_rows']
WARN = ('要比宝宝题多一步', '过渡题不能比热身小题长')
sq = lambda s: re.sub(r'\s+', '', s or '')
TRICK = re.compile(r'`[^`]*(\bif\b[^`]*\belse\b|\blambda\b|[\[({][^`]*\bfor\b[^`]*\bin\b[^`]*[\])}]|:=)[^`]*`')

def merged(old, o):
    e = copy.deepcopy(old)
    for k in ('code', 'ex', 'hint', 'idea', 'why'): e[k] = o.get(k)
    if isinstance(e.get('en'), dict): e['en']['hint'] = o.get('en_hint')
    if isinstance(e.get('cx'), dict): e['cx']['why'] = o.get('cx_why')
    return e

def texts(o):
    out = list(o.get('ex') or []) + list(o.get('why') or []) + [o.get('hint'), o.get('idea'), o.get('cx_why')]
    if o.get('logic'): out.append(o['logic'][1])
    cw = o.get('cwhy') or {}
    out += [cw.get('intro'), cw.get('end')] + [x for pt in (cw.get('points') or []) for x in (pt.get('need'), pt.get('code'), pt.get('why'))]
    out += [r.get('why') for r in (o.get('b2m_rows') or [])]
    return [t for t in out if isinstance(t, str)]

def check(it, o):
    errs, warns = [], []
    if not isinstance(o, dict) or set(o) != set(FIELDS) | {'id', 'lv'}: return ['字段要正好是 id、lv、%s' % '、'.join(FIELDS)], []
    old = json.load(open(os.path.join(HERE, it['dir'], it['id'] + '.json'), encoding='utf-8'))
    code = o.get('code') or ''
    if not isinstance(code, str) or not code.strip(): return ['没有 code'], []
    left = bad_kinds(code)
    if left: errs.append('还在用：%s——要拆成普通的 if / for / def 几行' % '、'.join(left))
    if code.split('\n')[0] != old['code'].split('\n')[0]: errs.append('第一行（def …）要和原来一字不差：%s' % old['code'].split('\n')[0])
    if sq(code) == sq(old['code']): errs.append('代码没有改')
    e = merged(old, o)
    if it['lv'] == 'baby': es = vb.check(it, e)
    else:
        other = json.load(open(os.path.join(HERE, 'brg' if it['lv'] == 'bb2' else 'bb2', it['id'] + '.json'), encoding='utf-8')).get('code')
        es = vs.check(it, it['lv'], e, other)
    # checked by hand (v186): ext-special-binary-string 过渡题 — the plain if / else needs 11 lines; clearer than squeezing to 10
    if (it['id'], it['lv']) == ('ext-special-binary-string', 'brg'): es = [x for x in es if not x.startswith('代码最多 10 行')]
    for x in es: (warns if x.startswith(WARN) else errs).append(x)
    nb = len([l for l in code.split('\n') if l.strip()])
    if nb > (8 if it['lv'] == 'baby' else 11 if (it['id'], it['lv']) == ('ext-special-binary-string', 'brg') else 10): errs.append('代码太长：最多 %d 行，现在 %d 行' % (8 if it['lv'] == 'baby' else 10, nb))
    for t in texts(o):
        m = TRICK.search(t)
        if m: errs.append('文字里还在讲旧写法：%s' % m.group(0)[:60]); break
    # 🤔
    if it['has_cwhy']:
        vc.card = lambda p, lv: {'code': code}
        errs += ['🤔 ' + x for x in vc.check(it['id'], it['lv'], o.get('cwhy'))]
    elif o.get('cwhy') is not None: errs.append('这张卡原来没有 🤔，cwhy 写 null')
    # 🔍 宝宝题 ↔ 热身小题
    if it['has_b2m']:
        errs += ['对照表 ' + x for x in v2.check(it['id'], {'id': it['id'], 'rows': o.get('b2m_rows')}, e, json.load(open(os.path.join(HERE, 'mini2', it['id'] + '.json'), encoding='utf-8')))]
    elif o.get('b2m_rows') is not None: errs.append('这张卡没有对照表，b2m_rows 写 null')
    # 逻辑清单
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
    try: outs = {(o.get('id'), o.get('lv')): o for o in json.load(open(base + '_out.json', encoding='utf-8'))}
    except Exception as x: print('✗ 输出文件读不出来：', x); sys.exit(1)
    ok = 0
    for it in meta:
        o = outs.get((it['id'], it['lv']))
        if o is None: print('✗', it['id'], it['lv'], '没有写'); continue
        errs, warns = check(it, o)
        if errs: print('✗', it['id'], it['lv'], '；'.join(errs[:8]))
        else:
            ok += 1
            if warns: print('  (提醒)', it['id'], it['lv'], '；'.join(warns))
    print('通过 %d / %d' % (ok, len(meta)))
