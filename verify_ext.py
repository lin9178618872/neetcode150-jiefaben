"""Check the 「接着刷」 problem set: ext3/sol/<slug>.json
usage: python3.12 verify_ext.py ext3/in/batch_3.json      (a whole batch)
       python3.12 verify_ext.py --slug contains-duplicate-ii

A solution file looks like:
{"slug": "...", "brief": "题意（大白话）", "code": "class Solution: ...", "cx": "时间 O(n) · 空间 O(n)",
 "idea": "整体思路（小学生版）", "lines": {"1": "...", ...}, "tests": [ ... ]}
Tests (pick the mode that fits):
  function   {"args": {"nums": [1,2,3,1], "k": 3}, "expect": true}
  design     {"ops": ["MyHashMap", "put", "get"], "vals": [[], [1, 1], [1]], "expect": [null, null, 1]}
  anything   {"prelude": "python code run first", "call": "python expression", "expect": ...}
  linked lists / trees in args or expect: {"__list": [1,2,3]} / {"__tree": [1,null,2]}
  "cmp": "exact" (default) | "set" | "unordered" | "float" | "any" (expect = list of allowed answers) | "check" (+ "check": "python bool expr using ret, args")
  in-place: "expect_args": {"nums": [...]}, or "expect_args_prefix": {"nums": [...]} (first k items, any order, k = return value)
"""
import json, sys, os, signal, math
import verify_new as V

BANNED = ['O(', '复杂度', '哈希']
MAX_SECONDS = 6
SOL_DIR = os.environ.get('SOL_DIR', 'ext3/sol')     # zt/verify_sol.py points these at zt/
IN_DIR = os.environ.get('IN_DIR', 'ext3/in')


def close(a, b):
    if isinstance(a, bool) or isinstance(b, bool):
        return a == b
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        return math.isclose(a, b, rel_tol=1e-5, abs_tol=1e-5)
    if isinstance(a, list) and isinstance(b, list):
        return len(a) == len(b) and all(close(x, y) for x, y in zip(a, b))
    return a == b


def same(got, exp, cmp):
    got, exp = V.plain(got), V.want(exp)
    if cmp == 'set':
        return V.norm(got, 'set') == V.norm(exp, 'set')
    if cmp == 'unordered':
        key = lambda x: json.dumps(x, sort_keys=True)
        return sorted(map(key, got)) == sorted(map(key, exp))
    if cmp == 'float':
        return close(got, exp)
    if cmp == 'any':
        return any(close(got, V.want(e)) for e in exp)
    return got == exp if not isinstance(exp, float) else close(got, exp)


def run_test(sj, t, method):
    ns = dict(V.NS)
    ns.update(build_list=V.build_list, build_tree=V.build_tree, dump_list=V.dump_list, dump_tree=V.dump_tree)

    def on_alarm(signum, frame):
        raise V.TimeLimit()
    signal.signal(signal.SIGALRM, on_alarm)
    signal.setitimer(signal.ITIMER_REAL, MAX_SECONDS)
    try:
        if t.get('prelude'):
            exec(t['prelude'], ns)
        exec(compile(sj['code'], '<solution>', 'exec'), ns)
        args = {}
        if 'ops' in t:
            vals = t.get('vals') or [[] for _ in t['ops']]
            obj = ns[t['ops'][0]](*[V.build(x) for x in vals[0]])
            ret = [None]
            for op, a in zip(t['ops'][1:], vals[1:]):
                ret.append(getattr(obj, op)(*[V.build(x) for x in a]))
        elif 'call' in t:
            ret = eval(t['call'], ns)
            args = ns
        else:
            args = {k: V.build(v) for k, v in (t.get('args') or {}).items()}
            ret = getattr(ns['Solution'](), method)(**args)
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
    cmp = t.get('cmp', 'exact')
    bad = []
    if cmp == 'check':
        env = dict(ns); env.update(ret=ret, args=args)
        if not eval(t['check'], env):
            bad.append('check 不成立：%s（ret=%r）' % (t['check'], V.plain(ret)))
    elif 'expect' in t and not same(ret, t['expect'], cmp):
        bad.append('返回 %r，应该是 %r' % (V.plain(ret), V.want(t['expect'])))
    for k, v in (t.get('expect_args') or {}).items():
        if not same(args.get(k), v, cmp if cmp in ('exact', 'set', 'unordered', 'float') else 'exact'):
            bad.append('参数 %s 改完是 %r，应该是 %r' % (k, V.plain(args.get(k)), V.want(v)))
    for k, v in (t.get('expect_args_prefix') or {}).items():
        n = ret if isinstance(ret, int) else len(V.want(v))
        if sorted(V.plain(args.get(k))[:n]) != sorted(V.want(v)):
            bad.append('参数 %s 前 %s 个是 %r，应该是 %r' % (k, n, V.plain(args.get(k))[:n], V.want(v)))
    return bad


def check_one(item):
    slug = item['slug']
    f = os.path.join(SOL_DIR, '%s.json' % slug)
    if not os.path.exists(f):
        return ['缺少 %s' % f]
    try:
        sj = json.load(open(f, encoding='utf-8'))
    except Exception as e:
        return ['JSON 解析失败 %s' % e]
    errs = []
    if sj.get('slug') != slug:
        errs.append('slug 应为 %s' % slug)
    code = sj.get('code') or ''
    try:
        compile(code, '<solution>', 'exec')
    except SyntaxError as e:
        return ['代码有语法错误：%s' % e]
    if item.get('classname'):
        if 'class %s' % item['classname'] not in code:
            errs.append('代码里要有 class %s（和 LeetCode 一样）' % item['classname'])
    elif 'class Solution' not in code or 'def %s(' % item['method'] not in code:
        errs.append('代码要有 class Solution 和 def %s(（和 LeetCode 一样）' % item['method'])
    if 'print(' in code:
        errs.append('代码里不要留 print')
    brief = sj.get('brief') or ''
    if not (10 <= len(brief) <= 90) or '\n' in brief:
        errs.append('brief（题意）%d 字，要 10~90 字、不换行' % len(brief))
    idea = sj.get('idea') or ''
    if not (20 <= len(idea) <= 260) or '\n' in idea:
        errs.append('idea %d 字，要 20~260 字、不换行' % len(idea))
    if not (sj.get('cx') or '').strip():
        errs.append('缺 cx（时间/空间）')
    need = {str(i + 1) for i, l in enumerate(code.split('\n')) if l.strip()}
    got = sj.get('lines') or {}
    miss = sorted(need - set(got), key=int)
    extra = sorted(set(got) - need, key=lambda x: int(x) if x.isdigit() else 0)
    if miss:
        errs.append('这些行缺解释：' + ','.join(miss))
    if extra:
        errs.append('空行或不存在的行不要写解释：' + ','.join(extra))
    for k, v in got.items():
        if k in need and (not isinstance(v, str) or not v.strip() or len(v) > 130 or '\n' in v):
            errs.append('第 %s 行的解释要 1~130 字、不换行' % k)
    for w in BANNED:
        where = [k for k, v in got.items() if isinstance(v, str) and w in v] + (['idea'] if w in idea else []) + (['brief'] if w in brief else [])
        if where:
            errs.append('用了「%s」（换成大白话）：%s' % (w, ','.join(where[:8])))
    tests = sj.get('tests') or []
    if len(tests) < 2:
        errs.append('至少要 2 个测试（题目里的例子 + 边界情况）')
    for i, t in enumerate(tests):
        try:
            errs += ['测试%d %s' % (i + 1, b) for b in run_test(sj, t, item.get('method'))]
        except V.TimeLimit:
            errs.append('测试%d 超时（超过 %d 秒）' % (i + 1, MAX_SECONDS))
        except Exception as e:
            errs.append('测试%d 报错 %s: %s' % (i + 1, type(e).__name__, str(e)[:160]))
    return errs


def main():
    if sys.argv[1:2] == ['--slug']:
        items = [it for f in sorted(os.listdir(IN_DIR)) if f.endswith('.json')
                 for it in json.load(open(os.path.join(IN_DIR, f), encoding='utf-8')) if it['slug'] == sys.argv[2]]
    else:
        items = json.load(open(sys.argv[1], encoding='utf-8'))
    ok = 0
    for it in items:
        errs = check_one(it)
        if errs:
            print('✗ %s: %s' % (it['slug'], '；'.join(errs[:8])))
        else:
            ok += 1
    print('通过 %d / %d' % (ok, len(items)))
    return 0 if ok == len(items) else 1


if __name__ == '__main__':
    sys.exit(main())
