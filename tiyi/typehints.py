"""Type hints for the 🍼 宝宝题 and 🧩 热身小题 function headers, read off their tests (the real inputs, and what the reference
answer really returns on them):
def came_before(seen, people):  →  def came_before(seen: list[str], people: list[str]) -> list[bool]:
plus a short sentence for that line's explanation saying, in 小学生 words, what each type means. Used by add_typehints.py."""
import ast, copy, re, signal

DEEP = 2          # a type nested deeper than this (a tree written as lists inside lists, a trie) is written plain: list / dict

def depth(t):
    d = m = 0
    for ch in t:
        if ch == '[': d += 1; m = max(m, d)
        elif ch == ']': d -= 1
    return m

def parts(t, sep):
    """split a type at sep (' | ' or ', ') outside brackets"""
    out, d, i, start = [], 0, 0, 0
    while i < len(t):
        ch = t[i]
        if ch == '[': d += 1
        elif ch == ']': d -= 1
        elif d == 0 and t.startswith(sep, i):
            out.append(t[start:i]); i += len(sep); start = i; continue
        i += 1
    out.append(t[start:])
    return out

BARE = re.compile(r'\b(list|dict|set|tuple)\b(?!\[)')
def tidy(t):
    """a container whose own inside is already plain (dict[str, dict]) is written plain itself (dict) when it sits inside another"""
    out = []
    for a in parts(t, ' | '):
        if '[' in a and BARE.search(a[a.index('[') + 1:-1]): a = a[:a.index('[')]
        out.append(a)
    return ' | '.join(out)

def contain(name, items):
    """name[...] of the item values, or the plain name when that would be long or mixed"""
    if not items: return name
    it = tidy(infer(items))
    alts = [a for a in parts(it, ' | ') if a != 'None']
    boxes = [a for a in alts if '[' in a or a in ('list', 'dict', 'set', 'tuple')]
    if boxes and len(alts) > 1: return name                       # numbers mixed with lists: a tree as nested lists
    t = '%s[%s]' % (name, it)
    return name if depth(t) > DEEP else t

def infer(values):
    """the Python type of some values (one argument across all tests): int, list[str], dict[str, int], int | None …"""
    names, none = [], False
    def add(t):
        if t not in names: names.append(t)
    vals = []
    for v in values:
        if v is None: none = True
        else: vals.append(v)
    if any(isinstance(v, bool) for v in vals): add('bool')
    nums = [v for v in vals if isinstance(v, (int, float)) and not isinstance(v, bool)]
    if nums: add('float' if any(isinstance(v, float) for v in nums) else 'int')
    if any(isinstance(v, str) for v in vals): add('str')
    lists = [v for v in vals if isinstance(v, list)]
    if lists: add(contain('list', [x for v in lists for x in v]))
    tups = [v for v in vals if isinstance(v, tuple)]
    if tups:
        n = {len(v) for v in tups}
        if len(n) == 1 and 2 <= min(n) <= 3:
            t = 'tuple[%s]' % ', '.join(infer([v[k] for v in tups]) for k in range(min(n)))
            add(t if depth(t) <= DEEP and '|' not in t else 'tuple')
        else:
            items = [x for v in tups for x in v]
            it = infer(items) if items else ''
            add('tuple[%s, ...]' % it if it and '|' not in it and depth(it) < DEEP else 'tuple')
    sets = [v for v in vals if isinstance(v, (set, frozenset))]
    if sets: add(contain('set', [x for v in sets for x in v]))
    dicts = [v for v in vals if isinstance(v, dict)]
    if dicts:
        ks = [k for d in dicts for k in d]
        vs = [x for d in dicts for x in d.values()]
        t = 'dict[%s, %s]' % (tidy(infer(ks)), tidy(infer(vs))) if ks else 'dict'
        add('dict' if depth(t) > DEEP or ('|' in t and '[' in t[5:]) else t)
    if any(not isinstance(v, (bool, int, float, str, list, tuple, set, frozenset, dict)) for v in vals): return None   # something else: leave it alone
    if not names: return 'None'
    if none: names.append('None')
    return ' | '.join(names)

NOUN = {'int': '整数', 'float': '小数', 'str': '字符串', 'bool': 'True/False', 'None': 'None',
        'list': '小列表', 'dict': '小字典', 'set': '集合', 'tuple': '元组'}
ONE = {'int': '一个整数', 'float': '一个小数', 'str': '一个字符串', 'bool': 'True 或 False', 'None': '什么都不交出（None）',
       'list': '一个列表，里面还套着小列表', 'dict': '一本字典，里面还套着小字典', 'set': '一个集合', 'tuple': '一个元组'}
COUNT = {2: '两', 3: '三'}

def inner(t):
    """a type inside a container, said without 一个: int → 整数, list[int] → 一排整数"""
    alts = parts(t, ' | ')
    if len(alts) > 1:
        rest = [a for a in alts if a != 'None']
        return '或'.join(inner(a) for a in rest) + ('，有的是 None' if 'None' in alts else '')
    return NOUN[t] if t in NOUN else say(t)

def tup(t):
    """tuple[int, int] → 小括号括起来的两个整数"""
    xs = parts(t[6:-1], ', ')
    if xs[-1] == '...': return '小括号括起来的一串' + inner(xs[0])
    if len(set(xs)) == 1: return '小括号括起来的%s个%s' % (COUNT[len(xs)], inner(xs[0]))
    return '小括号括起来的' + '、'.join(inner(a) for a in xs)

def say(t):
    """a type in 小学生 words, with no brackets inside: list[int] → 一排整数, dict[str, int] → 一本字典，用字符串查到整数"""
    alts = parts(t, ' | ')
    if len(alts) > 1:
        rest = [a for a in alts if a != 'None']
        return '或'.join(say(a) for a in rest) + ('，也可能是 None' if 'None' in alts else '')
    if t in ONE: return ONE[t]
    if t.startswith('list['):
        x = t[5:-1]
        xs = parts(x, ' | ')
        if x == 'list': return '一排列表，每个里面还套着小列表'
        if x.startswith('list['): return '一张表格，每一行是一排' + inner(x[5:-1])
        if x.startswith('tuple['): return '一排元组，每个是' + tup(x)
        if x.startswith('dict['):
            k, v = parts(x[5:-1], ', ')
            return '一排字典，每本都用%s查到%s' % (inner(k), inner(v))
        if x.startswith('set['): return '一排集合，每个装着' + inner(x[4:-1])
        if 'None' in xs and len(xs) == 2: return '一排%s，有的位置是 None' % inner([a for a in xs if a != 'None'][0])
        return '一排' + inner(x)
    if t.startswith('set['): return '一个集合，装着不重复的' + inner(t[4:-1])
    if t.startswith('tuple['): return '一个元组：' + tup(t)
    if t.startswith('dict['):
        k, v = parts(t[5:-1], ', ')
        return '一本字典，用%s查到%s' % (inner(k), inner(v))
    return t

def spaced(s):
    """a space between Chinese and English words (outside the `code`)"""
    segs = s.split('`')
    for k in range(0, len(segs), 2):
        segs[k] = re.sub(r'([一-鿿])([A-Za-z])', r'\1 \2', segs[k])
        segs[k] = re.sub(r'([A-Za-z])([一-鿿])', r'\1 \2', segs[k])
    return '`'.join(segs)

class Slow(Exception):
    pass

def returns(code, fn, tests):
    """what the reference answer really returns on each test (a tuple stays a tuple, a set stays a set)"""
    ns = {}
    exec(compile(code, '<answer>', 'exec'), ns)
    f = ns[fn]
    def alarm(signum, frame): raise Slow()
    out = []
    for t in tests:
        signal.signal(signal.SIGALRM, alarm)
        signal.setitimer(signal.ITIMER_REAL, 3)
        try: out.append(f(*copy.deepcopy(t['in'])))
        finally: signal.setitimer(signal.ITIMER_REAL, 0)
    return out

def header(code, fn, args, tests):
    """(line index, the def line with its types, a sentence explaining them); None when there is nothing to do"""
    tree = ast.parse(code)
    node = next((n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == fn), None)
    if node is None or node.returns is not None or any(a.annotation is not None for a in node.args.args): return None
    if node.args.vararg or node.args.kwarg or node.args.kwonlyargs: return None
    names = [a.arg for a in node.args.args]
    if names != list(args): return None
    ins = [t['in'] for t in tests]
    types = [infer([row[k] for row in ins]) for k in range(len(names))]
    ret = infer(returns(code, fn, tests))
    if ret is None or None in types: return None
    lines = code.split('\n')
    i = node.lineno - 1
    if node.lineno != node.body[0].lineno - 1 or not lines[i].startswith('def ' + fn) or not lines[i].rstrip().endswith(':'): return None
    defaults = node.args.defaults
    pad = [None] * (len(names) - len(defaults)) + list(defaults)
    params = ', '.join('%s: %s' % (n, ty) + (' = ' + ast.unparse(d) if d is not None else '') for n, ty, d in zip(names, types, pad))
    new = 'def %s(%s) -> %s:' % (fn, params, ret)
    groups = []                                   # parameters of the same type said together
    for n, ty in zip(names, types):
        g = next((g for g in groups if g[1] == ty), None)
        if g: g[0].append(n)
        else: groups.append([[n], ty])
    bits = ['%s %s `%s`，%s' % ('、'.join('`%s`' % n for n in ns_), '都是' if len(ns_) > 1 else '是', ty, ('各是' if len(ns_) > 1 else '') + say(ty)) for ns_, ty in groups]
    out = '`-> %s` 是说%s。' % (ret, '什么都不交出' if ret == 'None' else '交出' + say(ret))
    if bits: s = '名字后面的冒号写的是它的类型（只是说明，不影响运行）：' + '；'.join(bits) + '。' + out
    else: s = '（类型只是说明，不影响运行）' + out
    return i, new, spaced(s)
