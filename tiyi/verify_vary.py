"""Check the 🔀 一题多变 of one batch: python verify_vary.py tiyi/in/vary_N.json
Each problem: tiyi/vary/<id>.json = {id, vars: [two variants]} and tiyi/vary_check/<id>.json = {id, vars: [{brute, gen} | {nocheck}]}.
A variant is the problem's own solution (the one build.rb marks `m`) with a few lines changed. The check RUNS it on its tests and
on 100 random inputs against `brute`, and compares its lines with the original solution (vary_run.py does the running)."""
import difflib, json, math, os, re, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
CJK = re.compile(r'[一-鿿]')
EN = re.compile(r'[A-Za-z]{2,}(?:[\s,]+[A-Za-z]{2,}){2,}')        # three English words in a row: an English sentence
KEYS = {'was', 'now', 'title', 'ask', 'fn', 'tests', 'hint', 'code', 'bridge', 'idea', 'ex'}
N_RANDOM = 100

def pyrepr(v):
    if v is None: return 'None'
    if v is True: return 'True'
    if v is False: return 'False'
    if isinstance(v, str): return json.dumps(v, ensure_ascii=False)
    if isinstance(v, list): return '[' + ', '.join(pyrepr(x) for x in v) + ']'
    if isinstance(v, dict): return '{' + ', '.join(json.dumps(k, ensure_ascii=False) + ': ' + pyrepr(x) for k, x in v.items()) + '}'
    return str(v)

def forms(v):
    out = {pyrepr(v), json.dumps(v, ensure_ascii=False), json.dumps(v, ensure_ascii=False, separators=(',', ':')), pyrepr(v).replace(', ', ',')}
    if isinstance(v, str): out |= {v, "'" + v + "'", '「' + v + '」', '“' + v + '”'}
    if isinstance(v, float) and v.is_integer(): out.add(str(int(v)))
    return {x for x in out if x}

def shown(v, t):
    """the example as the page writes it: twoSumCount(nums=[1, 5], target=6) → 2 / MinStack(), push(3), getMin() → [None, None, 3]"""
    if 'ops' in t:
        args = t.get('args') or []
        return ', '.join('%s(%s)' % (o, ', '.join(pyrepr(a) for a in (args[k] if k < len(args) else []))) for k, o in enumerate(t['ops'])) + ' → ' + pyrepr(t.get('out'))
    return '%s(%s) → %s' % (v.get('fn'), ', '.join('%s=%s' % (k, pyrepr(x)) for k, x in (t.get('in') or {}).items()), pyrepr(t.get('out')))

def diff_lines(orig, var):
    """compare the lines (spaces around them ignored, blank lines skipped): which variant lines are new or changed, which
    original lines are gone, how many stayed the same"""
    a, b = [l.strip() for l in orig.split('\n')], [l.strip() for l in var.split('\n')]
    ai, bi = [i for i, x in enumerate(a) if x], [i for i, x in enumerate(b) if x]
    sm = difflib.SequenceMatcher(None, [a[i] for i in ai], [b[i] for i in bi], autojunk=False)
    marks, gone, equal = {}, [], 0
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == 'equal': equal += i2 - i1; continue
        olds = [a[ai[i]] for i in range(i1, i2)]
        used, at = set(), 0
        for j in range(j1, j2):                # each new line takes the most alike old line after the last one taken
            new = b[bi[j]]
            best, score = None, 0.45
            for k in range(at, len(olds)):
                r = difflib.SequenceMatcher(None, olds[k], new, autojunk=False).ratio()
                if r > score: best, score = k, r
            if best is None: marks[bi[j] + 1] = {'t': 'new'}
            else: marks[bi[j] + 1] = {'t': 'chg', 'was': olds[best]}; used.add(best); at = best + 1
        gone += [x for k, x in enumerate(olds) if k not in used]
    return marks, gone, equal, len(ai)

def check_text(name, s, lo, hi, codes, need_zh, bad, where='代码'):
    if not isinstance(s, str):
        bad.append('%s 不是字符串' % name); return []
    if '\n' in s: bad.append('%s 里不要换行' % name)
    if not (lo <= len(s) <= hi): bad.append('%s 要 %d–%d 字（现在 %d）' % (name, lo, hi, len(s)))
    if s.count('`') % 2: bad.append('%s 的反引号没有成对' % name); return []
    spans = re.findall(r'`([^`]*)`', s)
    if any(not x.strip() for x in spans): bad.append('%s 里有空的反引号' % name)
    miss = [x for x in spans if x.strip() and not any(x in c for c in codes)]
    if miss: bad.append('%s 反引号里的 %s 在%s里找不到（反引号里只写代码里原样出现的东西）' % (name, miss[:3], where))
    plain = re.sub(r'`[^`]*`', '', s)
    if len(CJK.findall(plain)) < need_zh: bad.append('%s 要用中文写（现在中文太少）' % name)
    words = re.sub(r'\b(True|False|None)\b', '', plain)          # answers like [None, None, 3] are not English sentences
    if EN.search(words): bad.append('%s 里不要写英文句子：「%s」' % (name, EN.search(words).group(0)[:30]))
    return spans

def main_solution(p):
    return next((s for s in p['sols'] if s.get('m')), None) or next((s for s in p['sols'] if s.get('tr')), None) or p['sols'][0]

def run_job(pid, v, chk):
    job = {'pid': pid, 'code': v['code'], 'fn': v['fn'], 'tests': v['tests'], 'n': N_RANDOM}
    if chk and not chk.get('nocheck'): job.update(brute=chk.get('brute'), gen=chk.get('gen'))
    try:
        r = subprocess.run([sys.executable, os.path.join(HERE, 'vary_run.py')], input=json.dumps(job), capture_output=True, text=True, timeout=120)
    except subprocess.TimeoutExpired:
        return {'err': '跑太久（超过 2 分钟），是不是死循环了，或者 gen 造的数据太大'}
    if not r.stdout.strip(): return {'err': '运行出错：%s' % (r.stderr.strip().split('\n')[-1][:200] if r.stderr else '没有输出')}
    return json.loads(r.stdout.strip().split('\n')[-1])

def check_variant(pid, k, v, chk, orig, java, other, bad):
    tag = '变式 %d' % (k + 1)
    if not isinstance(v, dict) or set(v) != KEYS: bad.append('%s 的字段要正好是 %s' % (tag, sorted(KEYS))); return
    code, tests = v['code'], v['tests']
    if not isinstance(code, str) or not code.strip(): bad.append('%s 要有 code' % tag); return
    try: compile(code, '<variant>', 'exec')
    except SyntaxError as e: bad.append('%s 的 code 有语法错误：第 %s 行 %s' % (tag, e.lineno, e.msg)); return
    lines = code.split('\n')
    if not isinstance(v['fn'], str) or not re.fullmatch(r'[A-Za-z_]\w*', v['fn']): bad.append('%s 的 fn 要是方法名（或设计题的类名）' % tag)
    if not java and not re.search(r'^class\s+Solution\b', code, re.M) and not re.search(r'^class\s+' + re.escape(str(v['fn'])) + r'\b', code, re.M):
        bad.append('%s 要像原题一样写成 class（照着原题的解法改）' % tag)
    # it grows out of the original solution
    marks, gone, equal, n0 = diff_lines(orig, code)
    if not java:
        need = min(math.ceil(n0 * 0.5), max(1, n0 - 3))
        if not marks and not gone: bad.append('%s 的 code 和原题解法一模一样，要改一改' % tag)
        if equal < need: bad.append('%s 要在原题解法上改：原题 %d 行里至少要原样留下 %d 行，现在只留下 %d 行' % (tag, n0, need, equal))
    full = [l for l in lines if l.strip()]
    if len(full) > n0 + 15: bad.append('%s 的 code 太长了（%d 行，原题 %d 行）' % (tag, len(full), n0))
    if other is not None and isinstance(other, dict) and other.get('code', '').strip() == code.strip(): bad.append('两个变式的 code 一样了')
    # the words
    codes, both = [code], [code, orig]
    check_text(tag + ' 的 was', v['was'], 8, 80, both, 4, bad, '代码')
    check_text(tag + ' 的 now', v['now'], 8, 100, both, 4, bad, '代码')
    if isinstance(v['title'], str) and not (3 <= len(v['title']) <= 16): bad.append('%s 的 title 要 3–16 字' % tag)
    check_text(tag + ' 的 ask', v['ask'], 30, 220, codes, 15, bad)
    check_text(tag + ' 的 hint', v['hint'], 8, 110, both, 4, bad)
    check_text(tag + ' 的 bridge', v['bridge'], 30, 220, both, 12, bad, '变式或原题的代码')
    check_text(tag + ' 的 idea', v['idea'], 40, 240, codes, 20, bad)
    if other is not None and isinstance(other, dict) and other.get('now') == v['now']: bad.append('两个变式改的条件一样了')
    # tests
    if not isinstance(tests, list) or not (2 <= len(tests) <= 5): bad.append('%s 的 tests 要 2–5 组' % tag); tests = []
    for i, t in enumerate(tests):
        ok = isinstance(t, dict) and 'out' in t and (
            (isinstance(t.get('in'), dict) and set(t) <= {'in', 'out', 'anyOrder'}) or
            (isinstance(t.get('ops'), list) and isinstance(t.get('args'), list) and len(t['ops']) == len(t['args']) and set(t) <= {'ops', 'args', 'out'}))
        if not ok: bad.append('%s 的 tests[%d] 要像 {"in": {参数名: 值}, "out": 答案}（设计题：{"ops": [...], "args": [...], "out": [...]}）' % (tag, i))
    if tests and isinstance(tests[0], dict) and len(shown(v, tests[0])) > 160: bad.append('%s 的第 1 组测试是页面上的例子，要短一点（现在 %d 字）' % (tag, len(shown(v, tests[0]))))
    if isinstance(v['idea'], str) and tests and isinstance(tests[0], dict):
        if '例子' not in v['idea']: bad.append('%s 的 idea 最后要用例子说出答案（写「例子里……所以交出 …」）' % tag)
        elif not any(x in v['idea'].replace('`', '') for x in forms(tests[0].get('out'))): bad.append('%s 的 idea 要写出例子的答案 %s（照页面上的样子写）' % (tag, pyrepr(tests[0].get('out'))[:40]))
    # one explanation per line
    ex = v['ex']
    if not isinstance(ex, list) or len(ex) != len(lines):
        bad.append('%s 的 ex 要正好 %d 句（code 有 %d 行，空行写 ""）' % (tag, len(lines), len(lines)))
    else:
        for j, (ln, e) in enumerate(zip(lines, ex), 1):
            if not ln.strip():
                if e != '': bad.append('%s 第 %d 行是空行，ex 要写 ""' % (tag, j))
                continue
            if not isinstance(e, str) or not e.strip(): bad.append('%s 第 %d 行 `%s` 还没有解析' % (tag, j, ln.strip()[:30])); continue
            check_text('%s 第 %d 行的解析' % (tag, j), e, 4, 140, codes, 2, bad)
            if j in marks and not java:
                if e.startswith('和原题一样'): bad.append('%s 第 %d 行改过了（原来是 `%s`），解析不能写「和原题一样」' % (tag, j, marks[j].get('was', '新加的一行')[:40]))
                elif len(e) < 10: bad.append('%s 第 %d 行是改过的，要好好解析（为什么这样改，最好带上例子的数）' % (tag, j))
    if bad: return
    # run it
    if not isinstance(chk, dict) or not (chk.get('nocheck') or (chk.get('brute') and chk.get('gen'))):
        bad.append('%s 在 vary_check 里要有 brute 和 gen（实在写不了就写 nocheck 和原因）' % tag); return
    if chk.get('nocheck') and not (isinstance(chk['nocheck'], str) and 6 <= len(chk['nocheck']) <= 120): bad.append('%s 的 nocheck 要写原因（6–120 字）' % tag)
    r = run_job(pid, v, chk)
    if r.get('err'): bad.append('%s：%s' % (tag, r['err'])); return
    from vary_run import same
    any_order = any(isinstance(t, dict) and t.get('anyOrder') for t in tests)
    for i, (t, x) in enumerate(zip(tests, r['tests'])):
        if 'err' in x: bad.append('%s 的 tests[%d] 运行出错：%s' % (tag, i, x['err'])); continue
        if not same(x['got'], t['out'], any_order): bad.append('%s 的 tests[%d] 答案不对：code 交出 %s，tests 写的是 %s' % (tag, i, json.dumps(x['got'], ensure_ascii=False)[:80], json.dumps(t['out'], ensure_ascii=False)[:80]))
        if 'brute_err' in x: bad.append('%s 的 brute 在 tests[%d] 上出错：%s' % (tag, i, x['brute_err']))
        elif 'brute' in x and not same(x['brute'], t['out'], any_order): bad.append('%s 的 brute 在 tests[%d] 上交出 %s，和 tests 写的 %s 不一样' % (tag, i, json.dumps(x['brute'], ensure_ascii=False)[:60], json.dumps(t['out'], ensure_ascii=False)[:60]))
    rnd = r.get('random')
    if not chk.get('nocheck'):
        if not rnd: bad.append('%s 没有跑随机对拍' % tag)
        elif rnd.get('bad'):
            b = rnd['bad']
            bad.append('%s 随机对拍不一样（seed %s）：输入 %s，code 交出 %s，brute 交出 %s%s' % (tag, b.get('seed'), json.dumps(b.get('input'), ensure_ascii=False)[:120],
                       json.dumps(b.get('code'), ensure_ascii=False)[:60], json.dumps(b.get('brute'), ensure_ascii=False)[:60], ('，出错：' + b['err']) if b.get('err') else ''))
        elif rnd.get('ran', 0) < N_RANDOM: bad.append('%s 随机对拍只跑了 %d 组' % (tag, rnd.get('ran', 0)))
        elif rnd.get('distinct', 0) < 10: bad.append('%s 的 gen 造出来的数据太单调（100 组里只有 %d 种）' % (tag, rnd.get('distinct', 0)))

def check(pid, data):
    bad = []
    try:
        j = json.load(open(os.path.join(HERE, 'vary', pid + '.json'), encoding='utf-8'))
    except FileNotFoundError: return ['缺少 tiyi/vary/%s.json' % pid]
    except Exception as e: return ['tiyi/vary/%s.json 读不出来：%s' % (pid, e)]
    try:
        c = json.load(open(os.path.join(HERE, 'vary_check', pid + '.json'), encoding='utf-8'))
    except FileNotFoundError: return ['缺少 tiyi/vary_check/%s.json' % pid]
    except Exception as e: return ['tiyi/vary_check/%s.json 读不出来：%s' % (pid, e)]
    if not isinstance(j, dict) or set(j) != {'id', 'vars'} or j.get('id') != pid: return ['tiyi/vary/%s.json 要是 {"id": "%s", "vars": [两个变式]}' % (pid, pid)]
    if not isinstance(c, dict) or set(c) != {'id', 'vars'} or c.get('id') != pid: return ['tiyi/vary_check/%s.json 要是 {"id": "%s", "vars": [两个对拍]}' % (pid, pid)]
    vs, cs = j['vars'], c['vars']
    if not isinstance(vs, list) or len(vs) != 2: return ['vars 要正好 2 个变式']
    if not isinstance(cs, list) or len(cs) != 2: return ['vary_check 的 vars 要正好 2 个（和变式一一对应）']
    s = main_solution(data[pid])
    java = s['l'] != 'py'
    for k in range(2):
        check_variant(pid, k, vs[k], cs[k], s['c'], java, vs[1 - k] if k else None, bad)
    return bad

if __name__ == '__main__':
    from common import page_data
    data = {p['id']: p for p in page_data()}
    batch = json.load(open(sys.argv[1], encoding='utf-8'))
    ok = 0
    for b in batch:
        bad = check(b['id'], data)
        if bad: print('✗ %s: %s' % (b['id'], '；'.join(dict.fromkeys(bad))))
        else: ok += 1
    print('通过 %d / %d' % (ok, len(batch)))
    sys.exit(0 if ok == len(batch) else 1)
