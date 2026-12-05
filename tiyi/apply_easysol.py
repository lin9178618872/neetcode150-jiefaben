"""v212 check and put in place the 💡 好懂版 solutions: python apply_easysol.py tiyi/in_easy/e1.json
Each must: compile, have no one-line tricks (make_simp_batches.bad_kinds), one ex + one short per line, keep the first solution's
`def <method>(` name, and give the SAME answers as the first solution on the statement's examples (run_site_code) and on the 运行动画's
example (trace_runner / plain run when the recording is cut short). Then records its own 运行动画 on that example → tiyi/easysol/<id>.json
{id, code, ex, short, idea, cx, vs, tr}. build.rb adds it to p.sols as {ez: 1}."""
import json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE); sys.path.insert(0, ROOT)
from verify_nbsol import probs, job_for, outcome, trace_ret, plain_ret
from make_simp_batches import bad_kinds
from make_step2_batches import shown_sol
import trace_runner as T

def check(o):
    errs, code = [], o['code']
    try: compile(code, 'x', 'exec')
    except SyntaxError as e: return ['语法错误 %s' % e]
    if bad_kinds(code): errs.append('一行写法：%s' % bad_kinds(code))
    n = len(code.split('\n'))
    if len(o['ex']) != n or len(o['short']) != n: errs.append('ex / short 要每行一句')
    for l, s in zip(code.split('\n'), o['short']):
        if l.strip() and not (2 <= len(s) <= 16): errs.append('短白话 4–16 字：%r' % s)
    p = probs()[o['id']]; old = shown_sol(p)['c']
    m = re.search(r'(?m)^\s+def\s+(\w+)\s*\(\s*self', old.split('class Solution')[-1])
    if m and not re.search(r'(?m)^\s+def\s+%s\s*\(' % m.group(1), code): errs.append('方法名要和原来一样：%s' % m.group(1))
    if errs: return errs
    jo, tr = job_for(p, old); jn, _ = job_for(p, code)
    a, b = outcome(jo), outcome(jn)
    if b[0]: errs.append('跑不起来：%s' % str(b[0])[:120])
    elif a != b: errs.append('题目例子上答案不一样：原来 %s，现在 %s' % (str(a[1])[:100], str(b[1])[:100]))
    if tr and tr.get('args') is not None:
        ra, rb = trace_ret(p['id'], old, tr), trace_ret(p['id'], code, tr)
        if ra != rb: errs.append('动画例子上答案不一样：原来 %s，现在 %s' % (str(ra)[:80], str(rb)[:80]))
    return errs

if __name__ == '__main__':
    od = os.path.join(HERE, 'easysol'); os.makedirs(od, exist_ok=True)
    ok = ntr = 0
    for o in json.load(open(sys.argv[1], encoding='utf-8')):
        e = check(o)
        if e: print('✗', o['id'], '；'.join(e)); continue
        ok += 1
        j = dict(o)
        _, tr = job_for(probs()[o['id']], shown_sol(probs()[o['id']])['c'])
        if tr and tr.get('args') is not None:
            case = '\n'.join('%s=%s' % (k, json.dumps(v)) for k, v in tr['args'].items())
            try:
                r = T.run_one(o['id'], o['code'], case, tr.get('method'))
                if not r.get('trunc'): r.pop('trunc', None)
                j['tr'] = r; ntr += 1
                print('  ', o['id'], 'animation', len(r['steps']), 'steps', '(cut short)' if r.get('trunc') else '')
            except Exception as x: print('  no animation', o['id'], type(x).__name__, x)
        json.dump(j, open(os.path.join(od, o['id'] + '.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('通过并装入 %d | 带运行动画 %d' % (ok, ntr))
