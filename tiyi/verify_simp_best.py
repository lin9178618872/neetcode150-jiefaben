"""v191 check one batch of the 🏆 最优解 rewrites: python verify_simp_best.py tiyi/in_simpb/b_N  (reads b_N.json + b_N_out.json).
The agent's b_N_out.json is {id: {code, lines, and only the text fields it changed: one, idea, why_best, steps, traps, why}}.
Merged onto the current tiyi/best/<id>.json (or its backup in simp_old_v190 once applied) it must pass verify_best.check (fields,
every line explained, no comments, the statement's examples and 200 random inputs against the reference solution), AND answer
exactly like the OLD 🏆 code on the examples and the random inputs, use no trick (bad_kinds), add no squeezed lines (one-line
for/if, `a, b = 1, 2`, map / filter / .strip()), keep the class / def lines, and no text may still quote a trick in backticks."""
import ast, json, os, re, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from make_simp_batches import bad_kinds
from verify_best import check as best_check
from verify_simp import TRICK, sq
from vary_run import same

TEXT = ('one', 'idea', 'why_best', 'steps', 'traps', 'why')
BAK = os.path.join(HERE, 'simp_old_v190')

def old_entry(pid):
    b = os.path.join(BAK, 'best__' + pid + '.json')
    return json.load(open(b if os.path.exists(b) else os.path.join(HERE, 'best', pid + '.json'), encoding='utf-8'))

def heads(c):
    return [l.strip() for l in c.split('\n') if re.match(r'\s*(class |def )', l)]

def oneline(c):
    try: t = ast.parse(c)
    except SyntaxError: return 0
    return sum(1 for n in ast.walk(t) if isinstance(n, (ast.For, ast.While, ast.If, ast.With)) and n.body and n.body[0].lineno == n.lineno)

multi = lambda c: sum(1 for l in c.split('\n') if re.match(r'\s*\w+\s*,\s*\w+(\s*,\s*\w+)*\s*=[^=]', l) or re.match(r'\s*\w+\s*=\s*\w+\s*=[^=]', l))
fm = lambda c: len(re.findall(r'\b(map|filter|reduce)\(|\.strip\(\)', c))

def against_old(it, old, new):
    """the new code answers like the old 🏆 code: the examples, and gen's random inputs"""
    if it['design']: brute = old['code'].replace('class %s' % it['fn'], 'class %s' % it['fn'], 1)
    else: brute = old['code'] + '\n\ndef brute(**kw):\n    return Solution().%s(**kw)\n' % it['fn']
    job = {'pid': it['id'], 'code': new['code'], 'fn': it['fn'], 'tests': it['tests'], 'brute': brute if old.get('gen') else None,
           'gen': old.get('gen'), 'n': 200}
    r = subprocess.run([sys.executable, os.path.join(HERE, 'vary_run.py')], input=json.dumps(job), capture_output=True, text=True, timeout=300)
    o = subprocess.run([sys.executable, os.path.join(HERE, 'vary_run.py')], input=json.dumps(dict(job, code=old['code'], brute=None, gen=None)),
                       capture_output=True, text=True, timeout=300)
    try: rn, ro = json.loads(r.stdout.strip().split('\n')[-1]), json.loads(o.stdout.strip().split('\n')[-1])
    except Exception: return ['和原来的最优解对答案时运行出错：%s' % (r.stderr.strip().split('\n')[-1][:160] if r.stderr else '没有输出')]
    errs = []
    for k, (a, b) in enumerate(zip(rn['tests'], ro['tests'])):
        if a.get('err') and not b.get('err'): errs.append('例子 %d 出错：%s' % (k + 1, a['err'][:100]))
        elif not same(a.get('got'), b.get('got'), it['tests'][k].get('anyOrder')): errs.append('例子 %d 和原来的最优解答案不一样' % (k + 1))
    rnd = rn.get('random')
    if old.get('gen') and rnd and rnd.get('bad'): errs.append('随机数据和原来的最优解对不上：%s' % json.dumps(rnd['bad'], ensure_ascii=False, default=str)[:220])
    return errs

def check(it, o):
    errs, warns = [], []
    old = old_entry(it['id'])
    if not isinstance(o, dict) or not {'code', 'lines'} <= set(o) or not set(o) <= {'code', 'lines'} | set(TEXT):
        return ['要写 code、lines，再加上改过的文字字段（只能是 %s）' % '、'.join(TEXT)], []
    code = o['code']
    if not isinstance(code, str) or not code.strip(): return ['没有 code'], []
    left = bad_kinds(code)
    if left: errs.append('还在用：%s——要拆成普通的 if / for / def 几行' % '、'.join(left))
    if heads(code)[:2] != heads(old['code'])[:2]: errs.append('class / def 那几行要和原来一样：%s' % ' / '.join(heads(old['code'])[:2]))
    if fm(code) > fm(old['code']): errs.append('不要用 map( / filter( / .strip() 来代替循环，写普通的 for / if / append')
    if oneline(code) > oneline(old['code']): errs.append('不要把 for / if / while 和下面那句写在同一行，冒号后面换行再缩进')
    if multi(code) > multi(old['code']): errs.append('不要把几个变量挤在一行赋值（像 `a, b = 1, 2` 或 `a = b = 0`），一行写一个')
    nb, ob = (len([l for l in c.split('\n') if l.strip()]) for c in (code, old['code']))
    if nb > ob * 1.6 + 4: warns.append('(提醒) 代码从 %d 行变成 %d 行，看看能不能写得更紧凑一点（清楚第一）' % (ob, nb))
    e = dict(old); e.update(o)
    errs += best_check(it, e)
    if not errs: errs += against_old(it, old, e)
    for k in ('lines',) + TEXT:
        v = e.get(k)
        for t in (v.values() if isinstance(v, dict) else v if isinstance(v, list) else [v]):
            m = TRICK.search(t or '') if isinstance(t, str) else None
            if m: errs.append('%s 里还在讲旧写法：%s' % (k, m.group(0)[:60])); break
    return errs, warns

if __name__ == '__main__':
    base = sys.argv[1]
    meta = json.load(open(base + '.json', encoding='utf-8'))
    try: out = json.load(open(base + '_out.json', encoding='utf-8'))
    except Exception as x: print('✗ 输出文件读不出来：', x); sys.exit(1)
    ok = 0
    for it in meta:
        if it['id'] not in out: print('✗', it['id'], '没有写'); continue
        errs, warns = check(it, out[it['id']])
        for w in warns: print('  ', it['id'], w)
        if errs: print('✗', it['id'], '；'.join(errs[:6]))
        else: ok += 1
    print('通过 %d / %d' % (ok, len(meta)))
