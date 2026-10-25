"""v149: check the new 🍼 宝宝题 of one batch: python verify_baby2.py tiyi/in_baby2/<name>.json — RUNS each answer on its tests,
checks that it is tied to the original: it uses the original's own names (a parameter of the original's method), `link.lines`
are lines of the site's solution and `link.text` quotes code that is on those lines; and checks every part the page shows
(line explanations, 🤔 why, English, nicknames, 大白话, complexity, 总结). Prints 通过 X / X."""
import ast, io, json, os, re, subprocess, sys, tokenize
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from verify_baby import RUNNER, same, OK_IMPORT
from verify_cx import check as cx_check

CJK = re.compile(r'[一-鿿]')
KEYS = {'id', 'title', 'ask', 'fn', 'args', 'tests', 'hint', 'code', 'link', 'bridge', 'idea', 'ex', 'en', 'why', 'nick', 'plain', 'cx', 's2'}

def zh(errs, name, v, lo, hi):
    if not isinstance(v, str) or not (lo <= len(v) <= hi): errs.append('%s 长度要 %d–%d（现在 %s）' % (name, lo, hi, len(v) if isinstance(v, str) else '没写'))
    elif not CJK.search(v): errs.append('%s 要用中文写' % name)

def split_params(txt):
    out, depth, cur = [], 0, ''
    for ch in txt:
        depth += ch in '[('; depth -= ch in '])'
        if ch == ',' and depth == 0: out.append(cur); cur = ''
        else: cur += ch
    out.append(cur)
    return [a.split(':')[0].split('=')[0].strip() for a in out if a.strip()]

def orig_params(code):
    """parameters of every method / function of the solution; a helper class that only has __init__ (class Interval, ListNode…)
    does not count, a design class's __init__ (MKAverage(m, k)) does"""
    try: tree = ast.parse(code)
    except SyntaxError: tree = None
    helper = set()
    if tree:
        for c in ast.walk(tree):
            if isinstance(c, ast.ClassDef) and [f.name for f in c.body if isinstance(f, ast.FunctionDef)] == ['__init__']:
                helper |= {id(f) for f in c.body}
        return [a.arg for f in ast.walk(tree) if isinstance(f, ast.FunctionDef) and id(f) not in helper
                for a in f.args.args + f.args.kwonlyargs if a.arg != 'self']
    ps = []
    for m in re.finditer(r'def\s+(\w+)\s*\(([^)]*)\)', code):
        if m.group(1) != '__init__': ps += [a for a in split_params(m.group(2)) if a != 'self']
    return ps

def orig_vars(code):
    """names the original solution gives its own data (dp, dist, seen, count…): assigned or looped over; 2+ letters"""
    try: tree = ast.parse(code)
    except SyntaxError: return set()
    out = set()
    for n in ast.walk(tree):
        if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store) and len(n.id) >= 2: out.add(n.id)
        if isinstance(n, ast.Attribute) and isinstance(n.ctx, ast.Store) and isinstance(n.value, ast.Name) and n.value.id == 'self' and len(n.attr) >= 2: out.add(n.attr)
    return out

def check(it, e):
    errs = []
    if set(e) != KEYS: errs.append('字段要正好是 %s（少 %s，多 %s）' % (sorted(KEYS), sorted(KEYS - set(e)), sorted(set(e) - KEYS)))
    if e.get('id') != it['id']: errs.append('id 不对')
    zh(errs, 'title', e.get('title'), 3, 14); zh(errs, 'ask', e.get('ask'), 20, 280); zh(errs, 'hint', e.get('hint'), 8, 160)
    zh(errs, 'bridge', e.get('bridge'), 15, 220); zh(errs, 'idea', e.get('idea'), 40, 300); zh(errs, 's2', e.get('s2'), 20, 260)
    code, fn, args, tests = e.get('code') or '', e.get('fn'), e.get('args') or [], e.get('tests') or []
    lines = code.split('\n')
    m = re.match(r'def\s+(\w+)\s*\(([^)]*)\)', lines[0] if lines else '')
    if not m or m.group(1) != fn: errs.append('第一行要是 def %s(…)' % fn)
    elif split_params(m.group(2)) != args: errs.append('args 要和函数的参数一模一样')
    if 'class ' in code: errs.append('宝宝题写成一个普通函数，不要 class')
    body = [l for l in lines if l.strip()]
    if len(body) > 8: errs.append('代码太长了（%d 行），宝宝题 2–7 行' % len(body))
    for l in lines:
        if re.match(r'\s*(import|from)\s', l) and not OK_IMPORT.match(l): errs.append('不能 import 这个：%s' % l.strip())
    try:
        if any(t.type == tokenize.COMMENT for t in tokenize.generate_tokens(io.StringIO(code).readline)): errs.append('代码里不要写注释（解释放进 ex）')
    except (tokenize.TokenError, SyntaxError): pass
    # tied to the original
    op = orig_params(it['sol'])
    if op and not set(args) & (set(op) | orig_vars(it['sol'])): errs.append('参数里至少要有一个原题的名字（原题的参数是 %s，或原题解法里起了名字的变量，比如 dp）' % ', '.join(op))
    lk = e.get('link') or {}
    from evo_common import shown_sol
    from common import page_data
    global _SHOWN
    try: _SHOWN
    except NameError: _SHOWN = {q['id']: shown_sol(q)['c'] for q in page_data()}
    sol_lines = _SHOWN.get(it['id'], it['sol']).split('\n')
    ls = lk.get('lines') if isinstance(lk, dict) else None
    if not isinstance(ls, list) or not ls or not all(isinstance(x, int) and 1 <= x <= len(sol_lines) and sol_lines[x - 1].strip() for x in ls):
        errs.append('link.lines 要是原题解法里有代码的行号（1–%d）' % len(sol_lines))
    else:
        text = str(lk.get('text') or '')
        zh(errs, 'link.text', text, 20, 240)
        quoted = re.findall(r'`([^`]+)`', text)
        norm = lambda s: re.sub(r'\s+', '', s)
        if not any(norm(q) and norm(q) in norm(sol_lines[x - 1]) for q in quoted for x in ls):
            errs.append('link.text 要用反引号原样引用 link.lines 那几行里的代码（比如 `%s`）' % sol_lines[ls[0] - 1].strip()[:40])
        if '原题' not in text: errs.append('link.text 要说「原题第几行…」')
    # runs right
    if len(tests) < 3: errs.append('至少 3 个例子')
    try:
        r = subprocess.run([sys.executable, '-c', RUNNER], input=json.dumps({'code': code, 'fn': fn, 'tests': tests}), capture_output=True, text=True, timeout=30)
        res = json.loads(r.stdout.strip().split('\n')[-1]) if r.stdout.strip() else None
    except Exception as x: res, r = None, None
    if res is None: errs.append('代码跑不起来：%s' % ((r.stderr.strip().split('\n')[-1][:160]) if r is not None and r.stderr else '没有输出'))
    else:
        for k, (t, g) in enumerate(zip(tests, res)):
            if not g['ok']: errs.append('例子 %d 出错：%s' % (k + 1, g['err']))
            elif not same(g['got'], t['out'], t.get('anyOrder')): errs.append('例子 %d 答案不对：应该 %s，得到 %s' % (k + 1, json.dumps(t['out'], ensure_ascii=False)[:60], json.dumps(g['got'], ensure_ascii=False)[:60]))
    # what the page shows
    ex = e.get('ex') or []
    if len(ex) != len(lines): errs.append('ex 要每行代码一句（代码 %d 行，ex %d 句）' % (len(lines), len(ex)))
    else:
        for k, (l, x) in enumerate(zip(lines, ex)):
            if l.strip() and not (isinstance(x, str) and 6 <= len(x) <= 200 and CJK.search(x)): errs.append('ex 第 %d 句要用中文讲这一行（6–200 字）' % (k + 1))
    en = e.get('en') or {}
    for k in ('title', 'ask', 'hint'):
        v = en.get(k) if isinstance(en, dict) else None
        if not isinstance(v, str) or not v.strip() or CJK.search(v): errs.append('en.%s 要用英文写' % k)
    why = e.get('why') or []
    if not isinstance(why, list) or len(why) < 2 or not all(isinstance(w, str) and CJK.search(w) and 15 <= len(w) <= 300 for w in why): errs.append('why 要给前两个例子各一段中文讲解（15–300 字）')
    nick = e.get('nick') or {}
    if not isinstance(nick, dict) or any(a not in nick for a in args): errs.append('nick 要给每个参数起中文小名')
    pl = e.get('plain') or {}
    for k, lo, hi in (('one', 8, 50), ('story', 12, 110), ('want', 6, 70), ('walk', 20, 280)):
        zh(errs, 'plain.' + k, pl.get(k), lo, hi)
    if not isinstance(pl.get('give'), list) or not pl.get('give'): errs.append('plain.give 要每个参数一条')
    if not isinstance(pl.get('watch'), list) or not (1 <= len(pl.get('watch') or []) <= 3): errs.append('plain.watch 要 1–3 条')
    if pl.get('k') not in (0, 1): errs.append('plain.k 写 0 或 1')
    errs += cx_check({'cards': {'baby': e.get('cx') or {}}}, ['baby'])
    return errs

if __name__ == '__main__':
    items = []
    for a in sys.argv[1:]: items += json.load(open(a, encoding='utf-8'))
    ok = 0
    for it in items:
        f = os.path.join(HERE, 'baby2', it['id'] + '.json')
        if not os.path.exists(f): print('✗', it['id'], '没有文件'); continue
        try: e = json.load(open(f, encoding='utf-8'))
        except Exception as x: print('✗', it['id'], 'JSON 错', x); continue
        errs = check(it, e)
        if errs: print('✗', it['id'], '；'.join(errs[:8]))
        else: ok += 1
    print('通过 %d / %d' % (ok, len(items)))
