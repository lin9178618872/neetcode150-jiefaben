"""v143: check tiyi/best/<id>.json for one batch (tiyi/in_best/best_N.json or pilot.json): the fields and their lengths, the
code (LeetCode style, the same class / method / parameters as the reference, no comments, every non-blank line explained),
its complexity (verify_cx rules), and that it RUNS RIGHT: the statement's examples, plus `gen`'s 200 random inputs answered
the same as the reference solution (vary_run.py, the same runner as the 🔀 cards). Standard library only. Prints 通过 X / X."""
import io, json, os, re, subprocess, sys, tokenize
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from verify_cx import check as cx_check
from vary_run import same

ZH = re.compile(r'[一-鿿]')

def text(e, k, lo, hi, errs):
    v = e.get(k)
    if not isinstance(v, str) or not (lo <= len(v.strip()) <= hi): errs.append('%s 长度要 %d–%d（现在 %s）' % (k, lo, hi, len(v) if isinstance(v, str) else '没写'))
    elif not ZH.search(v): errs.append('%s 要用中文写' % k)

def lst(e, k, lo, hi, a, b, errs):
    v = e.get(k)
    if not isinstance(v, list) or not (lo <= len(v) <= hi): errs.append('%s 要 %d–%d 条' % (k, lo, hi)); return
    for i, x in enumerate(v):
        if not isinstance(x, str) or not (a <= len(x) <= b): errs.append('%s 第 %d 条长度要 %d–%d' % (k, i + 1, a, b))

def run(item, e):
    code, fn = e['code'], item['fn']
    if item['design']: brute = item['ref']
    else: brute = item['ref'] + '\n\ndef brute(**kw):\n    return Solution().%s(**kw)\n' % fn
    job = {'pid': item['id'], 'code': code, 'fn': fn, 'tests': item['tests'], 'brute': None if e.get('nocheck') else brute,
           'gen': None if e.get('nocheck') else e.get('gen'), 'n': 200}
    r = subprocess.run([sys.executable, os.path.join(HERE, 'vary_run.py')], input=json.dumps(job), capture_output=True, text=True, timeout=300)
    if not r.stdout.strip(): return None, '运行出错：%s' % (r.stderr.strip().split('\n')[-1][:200] if r.stderr else '没有输出')
    return json.loads(r.stdout.strip().split('\n')[-1]), None

def check(item, e):
    errs = []
    if e.get('id') != item['id']: errs.append('id 不对')
    for k, lo, hi in (('name', 2, 16), ('one', 10, 60), ('idea', 60, 300), ('why_best', 30, 220)): text(e, k, lo, hi, errs)
    if not isinstance(e.get('same'), bool): errs.append('same 要写 true 或 false')
    lst(e, 'steps', 3, 7, 8, 70, errs); lst(e, 'traps', 1, 4, 8, 80, errs)
    errs += cx_check({'cards': {'best': {k: e.get(k) for k in ('t', 's', 'def', 'why')}}}, ['best'])
    code = e.get('code')
    if not isinstance(code, str) or not code.strip(): return errs + ['没有 code']
    try: compile(code, '<best>', 'exec')
    except SyntaxError as x: return errs + ['code 语法错：第 %s 行 %s' % (x.lineno, x.msg)]
    try:
        if any(t.type == tokenize.COMMENT for t in tokenize.generate_tokens(io.StringIO(code).readline)): errs.append('code 里不要写注释（解释放进 lines）')
    except tokenize.TokenError: pass
    lines, ex = code.split('\n'), e.get('lines') or {}
    if not isinstance(ex, dict): errs.append('lines 要是 {"行号": "解析"}')
    else:
        miss = [str(i + 1) for i, l in enumerate(lines) if l.strip() and not str(ex.get(str(i + 1), '')).strip()]
        if miss: errs.append('这些行没有解析：%s' % ', '.join(miss[:12]))
        extra = [k for k in ex if not k.isdigit() or int(k) > len(lines) or not lines[int(k) - 1].strip()]
        if extra: errs.append('lines 里这些行号是空行或不存在：%s' % ', '.join(extra[:8]))
        long = [k for k, v in ex.items() if not (4 <= len(str(v)) <= 100)]
        if long: errs.append('这些行的解析长度要 4–100：%s' % ', '.join(long[:8]))
    if not e.get('nocheck') and not (isinstance(e.get('gen'), str) and 'def gen' in e['gen']): errs.append('要写 gen（或者 nocheck 写原因）')
    res, err = run(item, e)
    if err: return errs + [err]
    if res.get('err'): return errs + [res['err']]
    if not item['design'] and item['params'] and sorted(res.get('params') or []) != sorted(item['params']):
        errs.append('方法参数要是 %s（现在是 %s）' % (', '.join(item['params']), ', '.join(res.get('params') or [])))
    for k, (t, r) in enumerate(zip(item['tests'], res['tests'])):
        if r.get('err'):
            if not e.get('nocheck'): errs.append('例子 %d 出错：%s' % (k + 1, r['err']))
            continue
        if not same(r.get('got'), t['out'], t.get('anyOrder')) and not e.get('nocheck'):
            errs.append('例子 %d 答案不对：应该 %s，得到 %s' % (k + 1, json.dumps(t['out'], ensure_ascii=False)[:80], json.dumps(r.get('got'), ensure_ascii=False)[:80]))
    rnd = res.get('random')
    if not e.get('nocheck'):
        if not rnd: errs.append('随机数据没跑起来')
        elif rnd.get('bad'): errs.append('随机数据和参考解法对不上：%s' % json.dumps(rnd['bad'], ensure_ascii=False, default=str)[:260])
        elif rnd['ran'] < 150 or rnd['distinct'] < 20: errs.append('随机数据太少：跑了 %d 组，不同的 %d 组（gen 要造得更多样）' % (rnd['ran'], rnd['distinct']))
    return errs

if __name__ == '__main__':
    items = []
    for a in sys.argv[1:]: items += json.load(open(a, encoding='utf-8'))
    ok = 0
    for it in items:
        f = os.path.join(HERE, 'best', it['id'] + '.json')
        if not os.path.exists(f): print('✗', it['id'], '没有文件'); continue
        try: e = json.load(open(f, encoding='utf-8'))
        except Exception as x: print('✗', it['id'], 'JSON 错', x); continue
        errs = check(it, e)
        if errs: print('✗', it['id'], '；'.join(errs[:8]))
        else: ok += 1
    print('通过 %d / %d' % (ok, len(items)))
