"""Check the 热身小题 of one batch: python verify_mini.py tiyi/in/mini_N.json — also RUNS each reference answer on its tests."""
import ast, json, os, re, sys, subprocess
HERE = os.path.dirname(os.path.abspath(__file__))
CJK = re.compile(r'[一-鿿]')
KEYS = {'id', 'title', 'ask', 'fn', 'args', 'tests', 'hint', 'code', 'bridge'}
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
def has_def(code, fn, args):
    """code has a top-level `def fn(args…)` (with or without types: def f(nums: list[int], k: int) -> int:)"""
    try: tree = ast.parse(code)
    except SyntaxError: return False
    return any(isinstance(n, ast.FunctionDef) and n.name == fn and [a.arg for a in n.args.args] == list(args) for n in tree.body)

def same(a, b, any_order):
    if isinstance(a, float) or isinstance(b, float):
        try: return abs(float(a) - float(b)) < 1e-6
        except Exception: return False
    if any_order and isinstance(a, list) and isinstance(b, list):
        key = lambda x: json.dumps(sorted(x) if isinstance(x, list) and all(not isinstance(y, list) for y in x) else x, sort_keys=True)
        return sorted(map(key, a)) == sorted(map(key, b))
    return a == b

def L(name, s, lo, hi, bad, nl=False):
    if not isinstance(s, str) or not (lo <= len(s) <= hi) or (not nl and '\n' in s):
        bad.append('%s 要 %d–%d 字%s（现在 %s）' % (name, lo, hi, '' if nl else '、不换行', len(s) if isinstance(s, str) else '不是字符串'))

batch = json.load(open(sys.argv[1], encoding='utf-8'))
ok = 0
for b in batch:
    pid = b['id']
    f = os.path.join(HERE, 'mini', pid + '.json')
    bad = []
    try:
        j = json.load(open(f, encoding='utf-8'))
    except FileNotFoundError:
        print('✗ %s: 缺少 tiyi/mini/%s.json' % (pid, pid)); continue
    except Exception as e:
        print('✗ %s: JSON 读不出来 %s' % (pid, e)); continue
    if not isinstance(j, dict) or set(j) != KEYS: bad.append('字段要正好是 %s' % sorted(KEYS))
    if j.get('id') != pid: bad.append('id 应该是 %s' % pid)
    L('title', j.get('title'), 3, 16, bad); L('ask', j.get('ask'), 20, 160, bad); L('hint', j.get('hint'), 8, 90, bad); L('bridge', j.get('bridge'), 30, 160, bad)
    fn, args, code, tests = j.get('fn'), j.get('args'), j.get('code'), j.get('tests')
    if not isinstance(fn, str) or not re.fullmatch(r'[A-Za-z_]\w*', fn): bad.append('fn 要是英文函数名')
    if not isinstance(args, list) or not all(isinstance(a, str) and re.fullmatch(r'[A-Za-z_]\w*', a) for a in args) or not (0 <= len(args) <= 5): bad.append('args 要是参数名列表')
    if not isinstance(code, str) or not code.strip(): bad.append('code 要有参考答案'); code = ''
    lines = [l for l in code.split('\n') if l.strip()]
    if len(lines) > 15: bad.append('code 最多 15 行（现在 %d）' % len(lines))
    for l in lines:
        if re.match(r'^\s*(import|from)\s', l) and not OK_IMPORT.match(l): bad.append('不允许的 import：%s' % l.strip())
    if isinstance(fn, str) and isinstance(args, list) and code and not has_def(code, fn, args):
        bad.append('code 里要有 def %s(%s)' % (fn, ', '.join(args)))
    if not isinstance(tests, list) or not (2 <= len(tests) <= 5): bad.append('tests 要 2–5 组'); tests = []
    for i, t in enumerate(tests):
        if not isinstance(t, dict) or not ({'in', 'out'} <= set(t) <= {'in', 'out', 'anyOrder'}) or not isinstance(t.get('in'), list) or (isinstance(args, list) and len(t['in']) != len(args)):
            bad.append('tests[%d] 要像 {"in": [参数…], "out": 答案}，参数个数和 args 一样' % i)
    text = ' '.join(str(j.get(k, '')) for k in ('title', 'ask', 'hint', 'bridge'))
    if len(CJK.findall(text)) < 30: bad.append('要用中文写')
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
    if bad: print('✗ %s: %s' % (pid, '；'.join(dict.fromkeys(bad))))
    else: ok += 1
print('通过 %d / %d' % (ok, len(batch)))
sys.exit(0 if ok == len(batch) else 1)
