"""Check tiyi/ladderfix/<id>.json (🪜 NeetCode 150 台阶修改): every card it writes is merged onto the card the page has now, then
RUN on its tests and checked like the other cards: explanations line by line, 例子讲解, English, nicknames, the comparisons
with the levels around it (every line in a row, in order) and the 🪜 steps to the next level (every line in one step).
usage: python verify_ladderfix.py tiyi/in_ladderfix/batch_N.json   (or ids)"""
import ast, json, os, re, sys, subprocess
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from common import page_data
from evo_common import need_lines
from make_ladderfix import PLAN

CJK = re.compile(r'[一-鿿]')
NICK = re.compile(r'^[一-鿿][一-鿿0-9]{0,5}$')
OK_IMPORT = re.compile(r'^\s*(from\s+(collections|heapq|math|bisect|itertools|functools|string)\s+import\s+[\w, *]+|import\s+(collections|heapq|math|bisect|itertools|functools|string)(\s*,\s*\w+)*)\s*$')
CARD = ['title', 'ask', 'fn', 'args', 'tests', 'hint', 'code', 'bridge', 'idea', 'ex', 'why', 'en', 'nick']
RUNNER = r'''
import json, sys, copy, resource
resource.setrlimit(resource.RLIMIT_CPU, (4, 4))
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

def text(name, s, bad, lo=4, hi=400, zh=3):
    if not isinstance(s, str) or not s.strip(): bad.append('%s 要写（中文）' % name); return
    if not (lo <= len(s) <= hi): bad.append('%s 要 %d–%d 字（现在 %d）' % (name, lo, hi, len(s)))
    if s.count('`') % 2: bad.append('%s 的反引号没有成对' % name)
    if len(CJK.findall(re.sub(r'`[^`]*`', '', s))) < zh: bad.append('%s 要用中文写' % name)

def names_of(code, args):
    """the names the animation will show: arguments and everything assigned or looped over"""
    out = list(args)
    try: tree = ast.parse(code)
    except SyntaxError: return out
    for n in ast.walk(tree):
        if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store) and n.id not in out and n.id != '_': out.append(n.id)
        if isinstance(n, ast.arg) and n.arg not in out and n.arg != 'self': out.append(n.arg)
    return out

def check_card(lv, m, bad):
    tag = {'baby': '宝宝题', 'mini': '热身小题', 'mid': '进阶小题'}[lv]
    miss = [k for k in CARD if k not in m]
    if miss: bad.append('%s 少了 %s' % (tag, '、'.join(miss))); return
    for k in ('title', 'ask', 'hint', 'bridge', 'idea'): text('%s 的 %s' % (tag, k), m[k], bad, 2 if k == 'title' else 10, 20 if k == 'title' else 420, 2)
    code, fn, args, tests = m['code'], m['fn'], m['args'], m['tests']
    lines = code.split('\n')
    head = next((l for l in lines if l.strip() and not re.match(r'(import|from)\s', l)), '')   # imports may come first, as on the other cards
    if not head.startswith('def %s(' % fn): bad.append('%s 的代码要以 def %s(…) 开头（前面只能有 import），带类型' % (tag, fn))
    elif '->' not in head or (args and ':' not in head.split('(', 1)[1]): bad.append('%s 的 def 行要写类型，比如 (nums: list[int]) -> int' % tag)
    for l in lines:
        if re.match(r'\s*(import|from)\s', l) and not OK_IMPORT.match(l): bad.append('%s 不能 %s' % (tag, l.strip()))
        if '#' in l and not re.search(r'["\'][^"\']*#', l): bad.append('%s 的代码里不要写注释（讲解写在 ex 里）' % tag); break
    if not isinstance(tests, list) or not (3 <= len(tests) <= 6): bad.append('%s 要 3–6 个测试' % tag); return
    for t in tests:
        if not isinstance(t, dict) or 'in' not in t or 'out' not in t or len(t['in']) != len(args): bad.append('%s 的测试要 {"in": [和 args 一样多的值], "out": …}' % tag); return
    try:
        r = subprocess.run([sys.executable, '-I', '-c', RUNNER], input=json.dumps({'code': code, 'fn': fn, 'tests': tests}), capture_output=True, text=True, timeout=20)
        res = json.loads(r.stdout) if r.stdout.strip() else None
    except Exception as e:
        res = None; bad.append('%s 跑不起来：%s' % (tag, e))
    if res is None: bad.append('%s 的代码跑不起来：%s' % (tag, (r.stderr or '').strip().splitlines()[-1:] if 'r' in dir() else '')); return
    for i, (t, x) in enumerate(zip(tests, res)):
        if not x['ok']: bad.append('%s 第 %d 个测试出错：%s' % (tag, i + 1, x['err']))
        elif not same(x['got'], t['out'], t.get('anyOrder')): bad.append('%s 第 %d 个测试答案不对：得到 %s，测试写的是 %s' % (tag, i + 1, json.dumps(x['got'])[:80], json.dumps(t['out'])[:80]))
    ex = m['ex']
    if not isinstance(ex, list) or len(ex) != len(lines): bad.append('%s 的 ex 要和代码一样多行（%d 行，空行写 ""）' % (tag, len(lines)))
    else:
        for i, (l, x) in enumerate(zip(lines, ex)):
            if l.strip() and not (isinstance(x, str) and len(CJK.findall(x)) >= 4): bad.append('%s 第 %d 行要有中文讲解' % (tag, i + 1))
            if not l.strip() and x: bad.append('%s 第 %d 行是空行，ex 写 ""' % (tag, i + 1))
    why = m['why']
    if not isinstance(why, list) or len(why) != min(2, len(tests)): bad.append('%s 的 why 要是前 %d 个测试各一段例子讲解' % (tag, min(2, len(tests))))
    else:
        for i, w in enumerate(why): text('%s 第 %d 个例子讲解' % (tag, i + 1), w, bad, 20, 600, 8)
    en = m['en']
    if not isinstance(en, dict) or set(en) != {'title', 'ask', 'hint'} or not all(isinstance(v, str) and v.strip() for v in en.values()): bad.append('%s 的 en 要是 {title, ask, hint}（英文）' % tag)
    nk = m['nick']
    want = names_of(code, args)
    if not isinstance(nk, dict): bad.append('%s 的 nick 要是 {名字: 小名}' % tag)
    else:
        lack = [n for n in want if n not in nk]
        if lack: bad.append('%s 的 nick 少了 %s' % (tag, '、'.join(lack)))
        badn = [n for n, v in nk.items() if not (isinstance(v, str) and NICK.match(v))]
        if badn: bad.append('%s 的小名要 1～6 个汉字：%s' % (tag, '、'.join(badn)))
        vals = [v for v in nk.values()]
        if len(set(vals)) != len(vals): bad.append('%s 里有两个名字用了同一个小名' % tag)

def check_rows(name, rows, a, b, acode, bcode, bad):
    if not isinstance(rows, dict) or not isinstance(rows.get('rows'), list) or not rows['rows']: bad.append('%s 要是 {"rows": [...]}' % name); return
    al, bl = acode.split('\n'), bcode.split('\n')
    seen_a, seen_b, last = set(), [], 0
    for r in rows['rows']:
        if not isinstance(r, dict) or not set(r) <= {a, b, 'why'} or a not in r or b not in r: bad.append('%s 每一行要是 {"%s": [...], "%s": [...], "why": "..."}' % (name, a, b)); return
        if any(not (1 <= x <= len(al)) for x in r[a]) or any(not (1 <= x <= len(bl)) for x in r[b]): bad.append('%s 里有超出范围的行号' % name); return
        seen_a.update(r[a]); seen_b += r[b]
        if r[b] and min(r[b]) < last: bad.append('%s 的行要按 %s 的顺序排' % (name, b))
        if r[b]: last = max(r[b])
        same_line = len(r[a]) == 1 and len(r[b]) == 1 and al[r[a][0] - 1].strip() == bl[r[b][0] - 1].strip()
        if not same_line and not r.get('why'): bad.append('%s 里改了 / 新加 / 拿掉的行要写 why' % name)
        if r.get('why'): text(name + ' 的 why', r['why'], bad, 6, 200, 3)
    twice = sorted(x for x in set(seen_b) if seen_b.count(x) > 1)
    if twice: bad.append('%s 里 %s 的第 %s 行出现了不止一次' % (name, b, twice[:5]))
    miss_b = [x for x in need_lines(bcode) if x not in seen_b]
    if miss_b: bad.append('%s 里 %s 的第 %s 行没放进任何一行' % (name, b, miss_b[:8]))
    miss_a = [x for x in need_lines(acode) if x not in seen_a]
    if miss_a: bad.append('%s 里 %s 的第 %s 行没放进任何一行' % (name, a, miss_a[:8]))

def check_evo(name, e, code, bad):
    if not isinstance(e, dict) or set(e) != {'start', 'base', 'steps', 'end'}: bad.append('%s 要是 {start, base, steps, end}' % name); return
    lines = code.split('\n'); used = {}
    text(name + ' 的 start', e['start'], bad, 20, 200, 10); text(name + ' 的 end', e['end'], bad, 20, 200, 10)
    for x in e['base'] if isinstance(e['base'], list) else []: used.setdefault(x, []).append('base')
    if not isinstance(e['steps'], list) or not (1 <= len(e['steps']) <= 6): bad.append('%s 的 steps 要 1–6 步' % name); return
    for k, st in enumerate(e['steps']):
        if not isinstance(st, dict) or set(st) != {'title', 'why', 'how', 'lines'}: bad.append('%s 第 %d 步要是 {title, why, how, lines}' % (name, k + 1)); continue
        text('%s 第 %d 步的 title' % (name, k + 1), st['title'], bad, 3, 24, 2)
        text('%s 第 %d 步的 why' % (name, k + 1), st['why'], bad, 12, 160, 6)
        text('%s 第 %d 步的 how' % (name, k + 1), st['how'], bad, 12, 200, 6)
        for x in st['lines']: used.setdefault(x, []).append('第 %d 步' % (k + 1))
    out = [x for x in used if not (isinstance(x, int) and 1 <= x <= len(lines))]
    if out: bad.append('%s 里有超出 1–%d 的行号' % (name, len(lines))); return
    twice = sorted(x for x, w in used.items() if len(w) > 1)
    if twice: bad.append('%s 里这些行分了不止一次：%s' % (name, twice[:6]))
    miss = [x for x in need_lines(code) if x not in used]
    if miss: bad.append('%s 里这些行还没分：%s' % (name, miss[:10]))

def merged(p, fx):
    """the cards as the page will have them"""
    out = {}
    for lv in ('baby', 'mini'):
        c = {k: v for k, v in (p.get(lv) or {}).items() if k != 'tr'}
        c.update(fx.get(lv) or {})
        out[lv] = c
    if fx.get('mid'): out['mid'] = dict(fx['mid'])
    return out

def check(pid, p):
    f = os.path.join(HERE, 'ladderfix', pid + '.json')
    if not os.path.exists(f): return ['没有文件 tiyi/ladderfix/%s.json' % pid]
    try: fx = json.load(open(f, encoding='utf-8'))
    except Exception as e: return ['不是合法 JSON：%s' % e]
    bad = []
    if fx.get('id') != pid: bad.append('"id" 要是 %s' % pid)
    plan = PLAN[pid]
    for c, lv in (('b', 'baby'), ('m', 'mini'), ('d', 'mid')):
        if c in plan and not fx.get(lv): bad.append('要写 %s' % lv)
    C = merged(p, fx)
    sol = next((s for s in p['sols'] if s.get('m')), None) or next(s for s in p['sols'] if s.get('tr'))
    for lv in ('baby', 'mini', 'mid'):
        if lv in C and (lv in fx): check_card(lv, C[lv], bad)
    if 'b' in plan or 'm' in plan:
        text('baby 的 s2（宝宝题怎么变成热身小题）', C['baby'].get('s2'), bad, 40, 320, 20)
        if 'b2m' not in (fx.get('mini') or {}): bad.append('宝宝题或热身小题改了，mini 里要重写 b2m（宝宝题 → 热身小题的对照）')
        check_rows('mini.b2m', C['mini'].get('b2m'), 'b', 'm', C['baby']['code'], C['mini']['code'], bad)
    if 'd' in plan:
        if 'evo' not in (fx.get('mini') or {}): bad.append('加了进阶小题，mini 里要重写 evo（热身小题 → 进阶小题的步骤，行号按进阶小题）')
        check_evo('mini.evo', C['mini'].get('evo'), C['mid']['code'], bad)
        check_rows('mid.m2d', C['mid'].get('m2d'), 'm', 'd', C['mini']['code'], C['mid']['code'], bad)
        check_rows('mid.m2s', C['mid'].get('m2s'), 'd', 's', C['mid']['code'], sol['c'], bad)
        check_evo('mid.evo', C['mid'].get('evo'), sol['c'], bad)
    elif 'm' in plan:
        check_rows('mini.m2s', C['mini'].get('m2s'), 'm', 's', C['mini']['code'], sol['c'], bad)
        check_evo('mini.evo', C['mini'].get('evo'), sol['c'], bad)
    return bad

if __name__ == '__main__':
    ids = []
    for a in sys.argv[1:]: ids += json.load(open(a)) if a.endswith('.json') else [a]
    D = {p['id']: p for p in page_data()}
    ok = 0
    for pid in ids:
        e = check(pid, D[pid])
        if e: print('✗', pid); [print('   ', x) for x in list(dict.fromkeys(e))[:20]]
        else: ok += 1
    print('通过 %d / %d' % (ok, len(ids)))
