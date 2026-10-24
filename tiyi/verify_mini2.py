"""v150: check the new 🧩 热身小题 of one batch: python verify_mini2.py tiyi/in_mini2/<name>.json — the user: 「把热身小题改成既有宝宝题
那些基础升级，又有原题联系的缩小版，而不是等下比原题还难的题目」. A new warm-up is one step up from the new 🍼 baby (tiyi/baby2: the
baby's answer lines are kept or changed in it — the 🔍 宝宝题 → 热身小题 table b2m), a shrunken original (the original's own
names; the 🔍 热身小题 → 原题 table m2s and the 🪜 steps evo against the solution build.rb marks `m`, evo_common.main_sol) and
SHORTER than that solution. It RUNS the answer on its tests and checks every part the page shows. Prints 通过 X / X."""
import json, os, re, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from verify_baby import RUNNER, same, OK_IMPORT
from verify_baby2 import zh, split_params, orig_params, orig_vars, CJK
from verify_cx import check as cx_check
from evo_common import main_sol, need_lines
from common import page_data
import verify_b2m, verify_m2s, tokenize, io

KEYS = {'id', 'title', 'ask', 'fn', 'args', 'tests', 'hint', 'code', 'bridge', 'idea', 'ex', 'en', 'why', 'nick', 'plain', 'cx',
        'b2m', 'm2s', 'evo', 'baby_bridge', 'baby_s2'}
EKEYS, SKEYS = {'start', 'base', 'steps', 'end'}, {'title', 'why', 'how', 'lines'}
_P = None

def prob(pid):
    global _P
    if _P is None: _P = {p['id']: p for p in page_data()}
    return _P[pid]

def evo_text(errs, name, s, lo, hi, codes, need_zh=6):
    if not isinstance(s, str) or not (lo <= len(s) <= hi): errs.append('evo 的 %s 要 %d–%d 字' % (name, lo, hi)); return
    if '\n' in s: errs.append('evo 的 %s 里不要换行' % name)
    if s.count('`') % 2: errs.append('evo 的 %s 的反引号没有成对' % name); return
    miss = [x for x in re.findall(r'`([^`]*)`', s) if x.strip() and not any(x in c for c in codes)]
    if miss: errs.append('evo 的 %s 反引号里的 %s 在热身小题答案和原题解法里都找不到' % (name, miss[:3]))
    if len(CJK.findall(re.sub(r'`[^`]*`', '', s))) < need_zh: errs.append('evo 的 %s 要用中文写' % name)

def evo_check(errs, j, code, mini):
    """🪜 how the warm-up grows into the original: the start (base lines) and 2–6 steps share out every line that counts of the
    original solution, each exactly once (like verify_evo.py)"""
    if not isinstance(j, dict) or set(j) != EKEYS: errs.append('evo 要正好有 %s' % sorted(EKEYS)); return
    lines, codes, used = code.split('\n'), [code, mini], {}
    evo_text(errs, 'start', j['start'], 20, 150, codes); evo_text(errs, 'end', j['end'], 20, 150, codes)
    def nums(name, v):
        if not isinstance(v, list) or not all(isinstance(x, int) and not isinstance(x, bool) and 1 <= x <= len(lines) for x in v):
            errs.append('evo 的 %s 要是原题解法的行号（1–%d）' % (name, len(lines))); return []
        return v
    for x in nums('base', j['base']): used.setdefault(x, []).append('base')
    st = j['steps']
    if not isinstance(st, list) or not (2 <= len(st) <= 6): errs.append('evo 的 steps 要 2–6 步'); return
    for k, s in enumerate(st):
        nm = '第 %d 步' % (k + 1)
        if not isinstance(s, dict) or set(s) != SKEYS: errs.append('evo %s 要正好有 %s' % (nm, sorted(SKEYS))); continue
        evo_text(errs, nm + '的 title', s['title'], 3, 20, codes, 2)
        evo_text(errs, nm + '的 why', s['why'], 12, 130, codes)
        evo_text(errs, nm + '的 how', s['how'], 12, 160, codes)
        for x in nums(nm + '的 lines', s['lines']): used.setdefault(x, []).append(nm)
    need = need_lines(code)
    if any(x not in need for x in used): errs.append('evo 里有空行或不用分的行：%s' % sorted(x for x in used if x not in need)[:5])
    twice = sorted(x for x, w in used.items() if len(w) > 1)
    if twice: errs.append('evo 里这些行分了不止一次：%s' % twice[:5])
    miss = [x for x in need if x not in used]
    if miss: errs.append('evo 里原题解法这些行还没分（每行要在 base 或某一步里）：%s' % miss[:12])

def check(it, e):
    errs = []
    pid = it['id']
    if set(e) != KEYS: errs.append('字段要正好是 %s（少 %s，多 %s）' % (sorted(KEYS), sorted(KEYS - set(e)), sorted(set(e) - KEYS)))
    if e.get('id') != pid: errs.append('id 不对')
    zh(errs, 'title', e.get('title'), 3, 16); zh(errs, 'ask', e.get('ask'), 20, 260); zh(errs, 'hint', e.get('hint'), 8, 180)
    zh(errs, 'bridge', e.get('bridge'), 15, 220); zh(errs, 'idea', e.get('idea'), 40, 320)
    zh(errs, 'baby_bridge', e.get('baby_bridge'), 15, 220); zh(errs, 'baby_s2', e.get('baby_s2'), 20, 260)
    code, fn, args, tests = e.get('code') or '', e.get('fn'), e.get('args') or [], e.get('tests') or []
    lines = code.split('\n')
    m = re.match(r'def\s+(\w+)\s*\(([^)]*)\)', lines[0] if lines else '')
    if not m or m.group(1) != fn: errs.append('第一行要是 def %s(…)' % fn)
    elif split_params(m.group(2)) != args: errs.append('args 要和函数的参数一模一样')
    if re.search(r'^\s*class\s', code, re.M): errs.append('热身小题写成普通函数，不要 class')
    for l in lines:
        if re.match(r'\s*(import|from)\s', l) and not OK_IMPORT.match(l): errs.append('不能 import 这个：%s' % l.strip())
    try:
        if any(t.type == tokenize.COMMENT for t in tokenize.generate_tokens(io.StringIO(code).readline)): errs.append('代码里不要写注释（解释放进 ex）')
    except (tokenize.TokenError, SyntaxError): pass
    # smaller than the original, built on the baby
    p = prob(pid); sol = main_sol(p)['c']
    body = [l for l in lines if l.strip()]
    sl = sol.split('\n')
    nsol = len([x for x in need_lines(sol) if not re.match(r'\s*class\s', sl[x - 1])])     # the LeetCode box does not count
    if len(body) > 12: errs.append('代码太长了（%d 行），热身小题最多 12 行' % len(body))
    if nsol > 3 and len(body) > nsol + 1: errs.append('热身小题不能比原题长：原题解法（不算 class 那行）有 %d 行，热身小题最多 %d 行，现在 %d 行' % (nsol, nsol + 1, len(body)))
    try: baby = json.load(open(os.path.join(HERE, 'baby2', pid + '.json'), encoding='utf-8'))
    except Exception: baby = None; errs.append('还没有新宝宝题 tiyi/baby2/%s.json' % pid)
    if baby and len(body) <= len([l for l in baby['code'].split('\n') if l.strip()]): errs.append('热身小题要比宝宝题多走一步（代码要比宝宝题长）')
    op = orig_params(sol)
    if op and not set(args) & (set(op) | orig_vars(sol)): errs.append('参数里至少要有一个原题的名字（原题的参数是 %s，或原题解法里起了名字的变量）' % ', '.join(op))
    # runs right
    if len(tests) < 3: errs.append('至少 3 个例子')
    try:
        r = subprocess.run([sys.executable, '-c', RUNNER], input=json.dumps({'code': code, 'fn': fn, 'tests': tests}), capture_output=True, text=True, timeout=30)
        res = json.loads(r.stdout.strip().split('\n')[-1]) if r.stdout.strip() else None
    except Exception: res, r = None, None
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
    errs += cx_check({'cards': {'mini': e.get('cx') or {}}}, ['mini'])
    # the two 🔍 tables and the 🪜 steps
    mini = {'code': code, 'fn': fn}
    b2m, m2s = e.get('b2m'), e.get('m2s')
    if baby:
        if not isinstance(b2m, dict) or set(b2m) != {'rows'}: errs.append('b2m 要是 {"rows": […]}')
        else:
            errs += ['b2m：' + x for x in verify_b2m.check(pid, j={'id': pid, 'rows': b2m['rows']}, b=baby, m=mini)]
            if not any(isinstance(r, dict) and r.get('b') and r.get('m') for r in b2m['rows']): errs.append('b2m 里至少要有一行把宝宝题的代码留下来或改一改（b 和 m 都有行号）——热身小题是从宝宝题长出来的')
    if not isinstance(m2s, dict) or set(m2s) != {'rows'}: errs.append('m2s 要是 {"rows": […]}')
    else:
        errs += ['m2s：' + x for x in verify_m2s.check(pid, j={'id': pid, 'rows': m2s['rows']}, m=mini)]
        kept = sum(1 for r in m2s['rows'] if isinstance(r, dict) and r.get('m') and r.get('s'))
        if kept < 2: errs.append('m2s 里至少要有 2 行热身小题的代码在原题里留着或改一改——热身小题是原题的缩小版')
    evo_check(errs, e.get('evo'), sol, code)
    return errs

if __name__ == '__main__':
    items = []
    for a in sys.argv[1:]: items += json.load(open(a, encoding='utf-8'))
    ok = 0
    for it in items:
        f = os.path.join(HERE, 'mini2', it['id'] + '.json')
        if not os.path.exists(f): print('✗', it['id'], '没有文件'); continue
        try: e = json.load(open(f, encoding='utf-8'))
        except Exception as x: print('✗', it['id'], 'JSON 错', x); continue
        errs = check(it, e)
        if errs: print('✗', it['id'], '；'.join(list(dict.fromkeys(errs))[:10]))
        else: ok += 1
    print('通过 %d / %d' % (ok, len(items)))
