"""Check the 🍼 宝宝题 of one batch: python verify_baby.py tiyi/in/baby_N.json — RUNS each answer on its tests, and checks its
explanations like verify_miniex.py; the baby is compared with that problem's 热身小题 (tiyi/mini/<id>.json)."""
import ast, json, os, re, sys, subprocess
HERE = os.path.dirname(os.path.abspath(__file__))
# the same runner and answer comparison as verify_mini.py
OK_IMPORT = re.compile(r'^\s*(from\s+(collections|heapq|math|bisect|itertools|functools|string)\s+import\s+[\w, *]+|import\s+(collections|heapq|math|bisect|itertools|functools|string)(\s*,\s*\w+)*)\s*$')
RUNNER = r'''
import json, sys, copy, resource
resource.setrlimit(resource.RLIMIT_CPU, (4, 4))
try: resource.setrlimit(resource.RLIMIT_AS, (512 * 1024 * 1024, 512 * 1024 * 1024))
except Exception: pass
job = json.loads(sys.stdin.read())
ns = {}
exec(job['code'], ns)
fn = ns[job['fn']]
out = []
for t in job['tests']:
    try:
        r = fn(*copy.deepcopy(t['in']))
        out.append({'ok': True, 'got': json.loads(json.dumps(r, default=list))})
    except Exception as e:
        out.append({'ok': False, 'err': type(e).__name__ + ': ' + str(e)[:120]})
print(json.dumps(out))
'''
def same(a, b, any_order):
    if isinstance(a, float) or isinstance(b, float):
        try: return abs(float(a) - float(b)) < 1e-6
        except Exception: return False
    if any_order and isinstance(a, list) and isinstance(b, list):
        key = lambda x: json.dumps(sorted(x) if isinstance(x, list) and all(not isinstance(y, list) for y in x) else x, sort_keys=True)
        return sorted(map(key, a)) == sorted(map(key, b))
    return a == b

CJK = re.compile(r'[一-鿿]')
KEYS = {'id', 'title', 'ask', 'fn', 'args', 'tests', 'hint', 'code', 'bridge', 'idea', 'ex'}
EN = re.compile(r'[A-Za-z]{2,}(?:[\s,]+[A-Za-z]{2,}){2,}')        # three English words in a row: an English sentence

def pyrepr(v):
    """the way the page shows a value (like Python): True / False / None, "text", [..], {"k": v}"""
    if v is None: return 'None'
    if v is True: return 'True'
    if v is False: return 'False'
    if isinstance(v, str): return json.dumps(v, ensure_ascii=False)
    if isinstance(v, list): return '[' + ', '.join(pyrepr(x) for x in v) + ']'
    if isinstance(v, dict): return '{' + ', '.join(json.dumps(k, ensure_ascii=False) + ': ' + pyrepr(x) for k, x in v.items()) + '}'
    return str(v)

def forms(v):
    """ways an answer may be written in the idea: [0, 1] / [0,1] / True / "abc" / abc / 2.5"""
    out = {pyrepr(v), json.dumps(v, ensure_ascii=False), json.dumps(v, ensure_ascii=False, separators=(',', ':')), pyrepr(v).replace(', ', ',')}
    if isinstance(v, str): out |= {v, "'" + v + "'", '「' + v + '」', '“' + v + '”'}
    if isinstance(v, float) and v.is_integer(): out.add(str(int(v)))
    return {x for x in out if x}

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
    if EN.search(plain): bad.append('%s 里不要写英文句子：「%s」' % (name, EN.search(plain).group(0)[:30]))
    return spans

def has_def(code, fn, args):
    """code has a top-level `def fn(args…)` (with or without types: def f(nums: list[int], k: int) -> int:)"""
    try: tree = ast.parse(code)
    except SyntaxError: return False
    return any(isinstance(n, ast.FunctionDef) and n.name == fn and [a.arg for a in n.args.args] == list(args) for n in tree.body)

def check(pid):
    bad = []
    try:
        j = json.load(open(os.path.join(HERE, 'baby', pid + '.json'), encoding='utf-8'))
    except FileNotFoundError:
        return ['缺少 tiyi/baby/%s.json' % pid]
    except Exception as e:
        return ['JSON 读不出来 %s' % e]
    m = json.load(open(os.path.join(HERE, 'mini', pid + '.json'), encoding='utf-8'))
    if not isinstance(j, dict) or set(j) != KEYS: bad.append('字段要正好是 %s' % sorted(KEYS))
    if not isinstance(j, dict): return bad
    if j.get('id') != pid: bad.append('id 应该是 %s' % pid)
    fn, args, code, tests = j.get('fn'), j.get('args'), j.get('code'), j.get('tests')
    if not isinstance(fn, str) or not re.fullmatch(r'[A-Za-z_]\w*', fn): bad.append('fn 要是英文函数名')
    if not isinstance(args, list) or not all(isinstance(a, str) and re.fullmatch(r'[A-Za-z_]\w*', a) for a in args) or not (0 <= len(args) <= 5): bad.append('args 要是参数名列表')
    if not isinstance(code, str) or not code.strip(): bad.append('code 要有参考答案'); code = ''
    lines = code.split('\n')
    full = [l for l in lines if l.strip()]
    mfull = [l for l in m['code'].split('\n') if l.strip()]
    most = min(7, max(3, len(mfull) - 1))
    if len(full) > most: bad.append('code 最多 %d 行（连 def 那行；热身小题的答案有 %d 行，宝宝题要更短），现在 %d 行' % (most, len(mfull), len(full)))
    if code.strip() == m['code'].strip(): bad.append('code 和热身小题的答案一模一样了，要更简单')
    for l in full:
        if re.match(r'^\s*(import|from)\s', l) and not OK_IMPORT.match(l): bad.append('不允许的 import：%s' % l.strip())
    if isinstance(fn, str) and isinstance(args, list) and code and not has_def(code, fn, args):
        bad.append('code 里要有 def %s(%s)' % (fn, ', '.join(args)))
    if isinstance(fn, str) and re.search(r'\b' + re.escape(fn) + r'\s*\(', '\n'.join(l for l in full if not re.match(r'\s*def\s+' + re.escape(fn) + r'\s*\(', l))):
        bad.append('宝宝题不要用递归（函数自己叫自己）')          # (the def line itself does not count, wherever it is)
    if not isinstance(tests, list) or not (2 <= len(tests) <= 5): bad.append('tests 要 2–5 组'); tests = []
    for i, t in enumerate(tests):
        if not isinstance(t, dict) or not ({'in', 'out'} <= set(t) <= {'in', 'out', 'anyOrder'}) or not isinstance(t.get('in'), list) or (isinstance(args, list) and len(t['in']) != len(args)):
            bad.append('tests[%d] 要像 {"in": [参数…], "out": 答案}，参数个数和 args 一样' % i)
    if tests and isinstance(tests[0], dict) and isinstance(tests[0].get('in'), list) and isinstance(fn, str):
        shown = '%s(%s) → %s' % (fn, ', '.join(pyrepr(a) for a in tests[0]['in']), pyrepr(tests[0].get('out')))
        if len(shown) > 100: bad.append('第 1 组测试是页面上的例子，要短一点（现在写出来是 %d 字：%s…）' % (len(shown), shown[:50]))
    # the words
    def L(name, s, lo, hi):
        if not isinstance(s, str) or not (lo <= len(s) <= hi) or '\n' in s:
            bad.append('%s 要 %d–%d 字、不换行（现在 %s）' % (name, lo, hi, len(s) if isinstance(s, str) else '不是字符串'))
    L('title', j.get('title'), 3, 16)
    check_text('ask', j.get('ask'), 20, 160, [code], 10, bad)
    check_text('hint', j.get('hint'), 8, 90, [code], 4, bad)
    spans = check_text('bridge', j.get('bridge'), 30, 160, [code, m['code']], 10, bad, '宝宝题或热身小题的代码')
    if isinstance(j.get('bridge'), str) and not any(x.strip() and x in m['code'] for x in spans):
        bad.append('bridge 要用反引号原样引用热身小题答案里用到这一招的那句代码')
    text = ' '.join(str(j.get(k, '')) for k in ('title', 'ask', 'hint', 'bridge'))
    if len(CJK.findall(text)) < 30: bad.append('要用中文写')
    idea = j.get('idea')
    check_text('idea', idea, 40, 180, [code], 20, bad)
    if isinstance(idea, str):
        if '例子' not in idea: bad.append('idea 最后要用例子说出答案（写「例子里……所以交出 …」）')
        elif tests and isinstance(tests[0], dict) and 'out' in tests[0] and not any(x in idea.replace('`', '') for x in forms(tests[0]['out'])):
            bad.append('idea 要写出例子的答案 %s（照页面上的样子写）' % pyrepr(tests[0]['out'])[:40])
    ex = j.get('ex')
    if not isinstance(ex, list): bad.append('ex 要是一个列表')
    elif len(ex) != len(lines): bad.append('ex 要正好 %d 句（code 有 %d 行，空行写 ""），现在 %d 句' % (len(lines), len(lines), len(ex)))
    else:
        for k, (ln, e) in enumerate(zip(lines, ex)):
            if not ln.strip():
                if e != '': bad.append('第 %d 行是空行，ex[%d] 要写 ""' % (k + 1, k))
                continue
            if not isinstance(e, str) or not e.strip(): bad.append('第 %d 行 `%s` 还没有解析' % (k + 1, ln.strip()[:30])); continue
            check_text('第 %d 行的解析' % (k + 1), e, 6, 320 if ln.startswith('def ') else 120, [code], 4, bad)
    # run it
    if not bad and tests:
        try:
            r = subprocess.run([sys.executable, '-c', RUNNER], input=json.dumps({'code': code, 'fn': fn, 'tests': tests}), capture_output=True, text=True, timeout=8)
            res = json.loads(r.stdout.strip().split('\n')[-1]) if r.stdout.strip() else None
            if res is None: bad.append('code 运行出错：%s' % (r.stderr.strip().split('\n')[-1][:160] if r.stderr else '没有输出'))
            else:
                for i, (t, x) in enumerate(zip(tests, res)):
                    if not x['ok']: bad.append('tests[%d] 运行出错：%s' % (i, x['err']))
                    elif not same(x['got'], t['out'], t.get('anyOrder')): bad.append('tests[%d] 答案不对：code 交出 %s，tests 写的是 %s' % (i, json.dumps(x['got'], ensure_ascii=False)[:80], json.dumps(t['out'], ensure_ascii=False)[:80]))
        except subprocess.TimeoutExpired:
            bad.append('code 跑太久（超过 8 秒），是不是死循环了')
    return bad

if __name__ == '__main__':
    batch = json.load(open(sys.argv[1], encoding='utf-8'))
    ok = 0
    for b in batch:
        bad = check(b['id'])
        if bad: print('✗ %s: %s' % (b['id'], '；'.join(dict.fromkeys(bad))))
        else: ok += 1
    print('通过 %d / %d' % (ok, len(batch)))
    sys.exit(0 if ok == len(batch) else 1)
