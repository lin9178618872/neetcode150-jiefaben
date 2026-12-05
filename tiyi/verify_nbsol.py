"""v187 check the 「新手写法」 solutions: python verify_nbsol.py tiyi/in_nbsol/n_K   (n_K.json = meta, n_K_out.json = [{id, code, ex}]).
  · none of the one-line tricks (make_simp_batches.BAD); `class Solution` and every `def` line the same as the first solution's;
  · one ex per code line (blank line → ""), each code line explained in Chinese (6–200 characters), no ex still about an old trick;
  · the same algorithm: every line of the old code that has no trick is still there, in order; at most 12 lines longer;
  · the same answers: both run on the statement's examples (run_site_code.run_job) and on the 运行动画's example (trace_runner)
    and must give the same results. Needs python 3.12."""
import difflib, json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE); sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, 'pyrun'))
from make_simp_batches import bad_kinds, bad_lines
from verify_simp import TRICK
CJK = re.compile(r'[一-鿿]')
_P = None

def probs():
    global _P
    if _P is None:
        from common import page_data
        _P = {p['id']: p for p in page_data()}
    return _P

def job_for(p, code):
    import run_site_code as R
    from common import statement, official_examples
    from make_step2_batches import shown_sol
    tr = shown_sol(p).get('tr') or next((s.get('tr') for s in p['sols'] if s.get('tr')), None)
    try: exs = official_examples(statement(p)[1], p['id'])
    except Exception: exs = []
    body = re.split(r'(?m)^class\s+Solution\b', code)
    defs = re.findall(r'(?m)^\s+def\s+(\w+)\s*\(\s*self', body[1]) if len(body) > 1 else []
    fn = (tr or {}).get('method') if (tr or {}).get('method') in defs else (defs[0] if defs else None)
    cls = re.search(r'(?m)^class\s+(\w+)', code); design = not fn and cls
    tests = []
    for lab, inp, o in exs:
        try: tests.append(R.example_test(inp, o, design or inp.lstrip().startswith('["')))
        except Exception: pass
    if p['id'] in R.JUDGE_ONLY: tests = []
    return {'job': {'code': code, 'fn': cls.group(1) if design else fn, 'tests': tests, 'kind': 'leet', 'pid': p['id']}, 'meta': {'what': 'sol'}}, tr

def outcome(job):
    import run_site_code as R
    r = R.run_job(job)
    return r.get('fail'), [(t.get('got'), t.get('ok'), (t.get('err') or {}).get('type') if isinstance(t.get('err'), dict) else t.get('err')) for t in r['tests']]

def trace_ret(pid, code, tr):
    import trace_runner as T
    case = '\n'.join('%s=%s' % (k, json.dumps(v)) for k, v in (tr.get('args') or {}).items())
    try: r = T.run_one(pid, code, case, tr.get('method'))
    except Exception as e: return 'ERR %s' % type(e).__name__
    if r.get('trunc') and r.get('ret') is None: return plain_ret(code, tr)   # v211: recording cut short — run the code itself
    return r['ret']

def plain_ret(code, tr):
    import typing, collections, heapq, math, bisect
    g = {'__name__': 'x'}; exec('from typing import *\nfrom collections import *\nimport heapq, math, bisect\n' + code, g)
    try: return json.loads(json.dumps(getattr(g['Solution'](), tr['method'])(**tr['args'])))
    except Exception as e: return 'ERR %s' % type(e).__name__

def check(it, o):
    errs = []
    if not isinstance(o, dict) or set(o) != {'id', 'code', 'ex'}: return ['字段要正好是 id、code、ex']
    code, ex, old = o.get('code') or '', o.get('ex'), it['old_code']
    if not isinstance(code, str) or 'class Solution' not in code and 'class ' not in code: return ['code 要是完整的解法（带 class）']
    if code.rstrip('\n') != code: errs.append('code 结尾不要空行')
    try: compile(code, 'x', 'exec')
    except SyntaxError as e: return ['代码有语法错误：%s' % e]
    left = bad_kinds(code)
    if left: errs.append('还在用：%s' % '、'.join(left))
    dl = lambda c: [l for l in c.split('\n') if re.match(r'\s*(class|def)\s', l)]
    nd, od = dl(code), dl(old)
    if [x for x in od if x not in nd]: errs.append('原来的 class / def 行要一字不差保留（少了 %s）' % [x for x in od if x not in nd][0].strip()[:60])
    bl = set(bad_lines(old)) | set(it.get('drop') or []); ol = old.split('\n'); nl = code.split('\n')   # v211: meta may name more old lines to rewrite ([::-1], map, *, one-line if)
    keep = [l for i, l in enumerate(ol, 1) if i not in bl and l.strip()]
    sm = difflib.SequenceMatcher(None, keep, nl, autojunk=False)
    got = sum(b.size for b in sm.get_matching_blocks())
    if got < len(keep): errs.append('没有毛病的原来那些行要原样留着、顺序不变（有 %d 行变了，比如：%s）' % (len(keep) - got, next((l.strip() for l in keep if l not in nl), '')[:60]))
    if len(nl) > len(ol) + 12: errs.append('比原来长太多（原来 %d 行，现在 %d 行）' % (len(ol), len(nl)))
    if not isinstance(ex, list) or len(ex) != len(nl): errs.append('ex 要每行代码一句（代码 %d 行，ex %s 句）' % (len(nl), len(ex) if isinstance(ex, list) else '没写'))
    else:
        for k, (l, x) in enumerate(zip(nl, ex), 1):
            if not isinstance(x, str): errs.append('ex 第 %d 句要是字符串' % k); break
            if l.strip() and not (6 <= len(x) <= 200 and CJK.search(x)): errs.append('ex 第 %d 句要用中文讲这一行（6–200 字）' % k); break
            m = TRICK.search(x)
            if m: errs.append('ex 第 %d 句还在讲旧写法：%s' % (k, m.group(0)[:50])); break
    if errs: return errs
    p = probs()[it['id']]
    jo, tr = job_for(p, old); jn, _ = job_for(p, code)
    a, b = outcome(jo), outcome(jn)
    if b[0]: errs.append('新代码跑不起来：%s' % json.dumps(b[0], ensure_ascii=False)[:120])
    elif a != b: errs.append('在题目的例子上和原来答案不一样：原来 %s，现在 %s' % (json.dumps(a[1], ensure_ascii=False)[:120], json.dumps(b[1], ensure_ascii=False)[:120]))
    if tr and tr.get('args') is not None:
        ra, rb = trace_ret(p['id'], old, tr), trace_ret(p['id'], code, tr)
        if ra != rb: errs.append('在运行动画的例子上答案不一样：原来 %s，现在 %s' % (json.dumps(ra, ensure_ascii=False)[:80], json.dumps(rb, ensure_ascii=False)[:80]))
    return errs

if __name__ == '__main__':
    base = sys.argv[1]
    meta = json.load(open(base + '.json', encoding='utf-8'))
    try: outs = {o.get('id'): o for o in json.load(open(base + '_out.json', encoding='utf-8'))}
    except Exception as x: print('✗ 输出文件读不出来：', x); sys.exit(1)
    ok = 0
    for it in meta:
        o = outs.get(it['id'])
        if o is None: print('✗', it['id'], '没有写'); continue
        errs = check(it, o)
        if errs: print('✗', it['id'], '；'.join(errs[:6]))
        else: ok += 1
    print('通过 %d / %d' % (ok, len(meta)))
