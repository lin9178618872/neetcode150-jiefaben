# 「▶ 运行我的代码」: runs the reader's answer on a card's tests inside the page (Pyodide, in a worker), the same way the
# reference answers were checked — 🍼/🧩 cards like tiyi/verify_mini.py (a plain function, arguments in order, the answer
# compared as JSON), 🔀/🏢 cards like tiyi/vary_run.py (LeetCode style: class Solution, inputs built into ListNode /
# TreeNode the way trace_runner.adapt builds them, or a design class driven by ops). run_json(job) → JSON text.
import json, copy, math, inspect, sys, io, re, traceback
import collections, heapq, bisect, itertools, functools, string
from collections import deque, defaultdict, Counter, OrderedDict
from typing import List, Dict, Set, Tuple, Optional, Any

FILE = '<你的代码>'


class ListNode:
    def __init__(self, val=0, next=None):
        self.val = val
        self.next = next


class TreeNode:
    def __init__(self, val=0, left=None, right=None):
        self.val = val
        self.left = left
        self.right = right


class Node:
    """Clone Graph (val, neighbors) and Copy List with Random Pointer (val, next, random)"""
    def __init__(self, val=0, neighbors=None, next=None, random=None):
        self.val = val
        self.neighbors = neighbors if neighbors is not None else []
        self.next = next
        self.random = random


class Interval:
    def __init__(self, start, end):
        self.start = start
        self.end = end


class NaryNode(Node):
    def __init__(self, val=0, children=None, left=None, right=None, next=None, neighbors=None, random=None):
        super().__init__(val, neighbors, next, random)
        self.left, self.right = left, right
        self.children = children if children is not None else []


def build_list(vals):
    head = None
    for v in reversed(vals or []):
        head = ListNode(v, head)
    return head


def build_tree(vals):
    if not vals:
        return None
    root = TreeNode(vals[0])
    q, i = deque([root]), 1
    while q and i < len(vals):
        node = q.popleft()
        if i < len(vals):
            v = vals[i]; i += 1
            if v is not None:
                node.left = TreeNode(v); q.append(node.left)
        if i < len(vals):
            v = vals[i]; i += 1
            if v is not None:
                node.right = TreeNode(v); q.append(node.right)
    return root


def find_node(root, val):
    q = deque([root] if root else [])
    while q:
        n = q.popleft()
        if n.val == val:
            return n
        if n.left: q.append(n.left)
        if n.right: q.append(n.right)
    return None


def build_graph(adj):
    if not adj:
        return None
    nodes = [Node(i + 1) for i in range(len(adj))]
    for i, nbrs in enumerate(adj):
        nodes[i].neighbors = [nodes[j - 1] for j in nbrs]
    return nodes[0]


def build_random_list(pairs):
    if not pairs:
        return None
    nodes = [Node(val=p[0]) for p in pairs]
    for i, n in enumerate(nodes):
        n.next = nodes[i + 1] if i + 1 < len(nodes) else None
        n.random = nodes[pairs[i][1]] if pairs[i][1] is not None else None
    return nodes[0]


def build_nary(vals):
    if not vals:
        return None
    root = NaryNode(vals[0]); q = deque([root]); i = 2
    while q and i <= len(vals):
        node = q.popleft()
        while i < len(vals) and vals[i] is not None:
            c = NaryNode(vals[i]); node.children.append(c); q.append(c); i += 1
        i += 1
    return root


def adapt(pid, name, ann, value, kwargs):
    """a test's JSON value made into what the solution expects (trace_runner.adapt + N-ary trees, as vary_run.py)"""
    a = ann or ''
    if 'n-ary' in pid and name == 'root' and isinstance(value, list):
        return build_nary(value)
    if pid == 'linked-list-cycle-detection' and name == 'head':
        head = build_list(value)
        idx = kwargs.get('index', -1)
        if idx is not None and idx >= 0 and head:
            tail = head
            while tail.next:
                tail = tail.next
            node, i = head, 0
            while i < idx and node:
                node = node.next; i += 1
            tail.next = node
        return head
    if pid == 'clone-graph':
        return build_graph(value)
    if pid == 'copy-linked-list-with-random-pointer':
        return build_random_list(value)
    if 'ListNode' in a and isinstance(value, list):
        if a.count('List[') and value and isinstance(value[0], list):
            return [build_list(v) for v in value]
        return build_list(value)
    if not a:
        ln = name.lower()
        if ln in ('root', 'subroot') and isinstance(value, list):
            return build_tree(value)
        if ln in ('p', 'q') and isinstance(value, list):
            return build_tree(value)
        if ln in ('head', 'list1', 'list2', 'l1', 'l2') and isinstance(value, list):
            return build_list(value)
        if pid.startswith('meeting-schedule') and ln == 'intervals' and isinstance(value, list):
            return [Interval(x[0], x[1]) for x in value]
    if 'Interval' in a and isinstance(value, list):
        return [Interval(x[0], x[1]) for x in value]
    if 'TreeNode' in a:
        return build_tree(value) if isinstance(value, list) else value
    return value


def m_params(cls, name):
    try:
        return [p for p in inspect.signature(getattr(cls, name)).parameters if p != 'self']
    except Exception:
        return []


def m_anns(cls, name):
    out = {}
    try:
        for p, par in inspect.signature(getattr(cls, name)).parameters.items():
            if p != 'self':
                out[p] = '' if par.annotation is inspect._empty else str(par.annotation)
    except Exception:
        pass
    return out


def namespace():
    """what LeetCode has ready without imports (as vary_run.py)"""
    return {
        '__name__': '__main__',
        'List': List, 'Dict': Dict, 'Set': Set, 'Tuple': Tuple, 'Optional': Optional, 'Any': Any,
        'deque': deque, 'defaultdict': defaultdict, 'Counter': Counter, 'OrderedDict': OrderedDict,
        'collections': collections, 'heapq': heapq, 'math': math, 'bisect': bisect,
        'itertools': itertools, 'functools': functools, 'string': string,
        'ListNode': ListNode, 'TreeNode': TreeNode, 'Node': Node, 'Interval': Interval,
    }


def norm(v, depth=0):
    """an answer as plain JSON: linked list → values, tree → level order, set → sorted list (as vary_run.py); a node the
    reader made with their own ListNode / TreeNode class counts too"""
    if depth > 60: return '…'
    if v is None or isinstance(v, (bool, int, str)): return v
    if isinstance(v, float): return v if math.isfinite(v) else str(v)
    if hasattr(v, 'val') and hasattr(v, 'left') and hasattr(v, 'right') and not hasattr(v, 'children'):
        out, q = [], deque([v])
        while q and len(out) < 10000:
            n = q.popleft()
            if n is None: out.append(None); continue
            out.append(norm(n.val, depth + 1)); q.append(n.left); q.append(n.right)
        while out and out[-1] is None: out.pop()
        return out
    if hasattr(v, 'val') and hasattr(v, 'next') and not hasattr(v, 'neighbors'):
        out, seen, n = [], set(), v
        while n is not None and id(n) not in seen and len(out) < 10000:
            seen.add(id(n)); out.append(norm(n.val, depth + 1)); n = n.next
        return out
    if isinstance(v, Interval): return [norm(v.start), norm(v.end)]
    if isinstance(v, Node): return norm(v.val, depth + 1)
    if isinstance(v, (list, tuple, deque)): return [norm(x, depth + 1) for x in v]
    if isinstance(v, (set, frozenset)):
        xs = [norm(x, depth + 1) for x in v]
        try: return sorted(xs)
        except TypeError: return sorted(xs, key=lambda x: json.dumps(x, sort_keys=True))
    if isinstance(v, dict): return {str(k): norm(x, depth + 1) for k, x in v.items()}
    return repr(v)


def same(a, b, any_order=False):
    if isinstance(a, float) or isinstance(b, float):
        try: return abs(float(a) - float(b)) < 1e-6
        except Exception: return False
    if any_order and isinstance(a, list) and isinstance(b, list):
        key = lambda x: json.dumps(sorted(x) if isinstance(x, list) and all(not isinstance(y, list) for y in x) else x, sort_keys=True)
        return sorted(map(key, a)) == sorted(map(key, b))
    return a == b


def build_kwargs(pid, cls, fn, raw):
    params, anns = m_params(cls, fn), m_anns(cls, fn)
    missing = [p for p in params if p not in raw]
    if missing:
        raise TypeError('方法 %s 的参数要叫 %s（题目给的名字），你写成了 %s' % (fn, ', '.join(raw), ', '.join(params)))
    kw = {p: adapt(pid, p, anns.get(p, ''), copy.deepcopy(raw[p]), raw) for p in params}
    root = kw.get('root')
    for p, v in list(kw.items()):
        want_node = 'TreeNode' in (anns.get(p) or '') or (not anns.get(p) and p.lower() in ('p', 'q'))
        if want_node and not isinstance(v, TreeNode) and root is not None:
            kw[p] = find_node(root, v)
    return kw


def run_ops(cls, ops, args):
    out, obj = [], None
    for k, name in enumerate(ops):
        a = list(args[k]) if k < len(args) and isinstance(args[k], list) else []
        if k == 0 and name == cls.__name__:
            obj = cls(*copy.deepcopy(a)); out.append(None); continue
        if obj is None: obj = cls()
        out.append(norm(getattr(obj, name)(*copy.deepcopy(a))))
    return out


def err_info(e):
    """the error, and the line of the reader's code where it happened (the last one of theirs in the traceback)"""
    line = None
    if isinstance(e, SyntaxError) and e.filename == FILE:
        line = e.lineno
    for fr in traceback.extract_tb(e.__traceback__):
        if fr.filename == FILE:
            line = fr.lineno
    msg = e.msg if isinstance(e, SyntaxError) else str(e)
    return {'type': type(e).__name__, 'msg': str(msg)[:300], 'line': line}


def mine(obj):
    """made by the reader's code (not one of the helpers above)"""
    if isinstance(obj, type):
        return any(getattr(v, '__code__', None) is not None and v.__code__.co_filename == FILE for v in vars(obj).values())
    return getattr(obj, '__code__', None) is not None and obj.__code__.co_filename == FILE


def sig(name, f):
    try:
        ps = [p for p in inspect.signature(f).parameters if p != 'self']
    except Exception:
        ps = []
    return {'name': name, 'params': ps, 'line': getattr(getattr(f, '__code__', None), 'co_firstlineno', None)}


def have(ns, cls, code):
    """what the reader's code does define, to say what is there instead: the methods of cls, else its classes and functions"""
    if cls is not None:
        return [sig(k, v) for k, v in vars(cls).items() if callable(v) and getattr(v, '__code__', None) is not None and (not k.startswith('__') or k == '__init__')]
    out = []
    for k, v in ns.items():
        if k.startswith('__') or not mine(v):
            continue
        if isinstance(v, type):
            init = vars(v).get('__init__')
            at = [i + 1 for i, l in enumerate(code.split('\n')) if re.match(r'\s*class\s+%s\b' % re.escape(k), l)]
            out.append({'name': k, 'cls': True, 'params': sig(k, init)['params'] if init else [], 'line': at[0] if at else None})
        elif callable(v):
            out.append(sig(k, v))
    return out


def run(job):
    code, fn, tests, kind, pid = job['code'], job['fn'], job['tests'], job['kind'], job.get('pid', '')
    want = job.get('params')                    # the parameters the card's own answer takes (names; func cards: how many count)
    res = {'fail': None, 'tests': [], 'out': ''}
    buf, old = io.StringIO(), sys.stdout
    sys.stdout = buf
    sys.setrecursionlimit(1000)
    try:
        try:
            compiled = compile(code, FILE, 'exec')
        except SyntaxError as e:
            res['fail'] = err_info(e)
            return res
        ns = namespace() if kind == 'leet' else {'__name__': '__main__'}
        try:
            exec(compiled, ns)
        except BaseException as e:
            res['fail'] = err_info(e)
            return res
        design, cls, f = False, None, None
        if kind == 'leet':
            design = isinstance(ns.get(fn), type) or bool(tests and 'ops' in tests[0])     # a design problem: the class is fn
            cls = ns.get(fn) if design else ns.get('Solution')
            if not isinstance(cls, type):
                res['fail'] = {'type': 'Missing', 'msg': '没找到 class %s' % (fn if design else 'Solution'), 'line': None, 'have': have(ns, None, code)}; return res
            if not design and not callable(getattr(cls, fn, None)):
                res['fail'] = {'type': 'Missing', 'msg': 'class Solution 里没有方法 %s' % fn, 'line': None, 'have': have(ns, cls, code)}; return res
            if not design and want is not None:
                s = sig(fn, getattr(cls, fn))
                if sorted(s['params']) != sorted(want):
                    res['fail'] = {'type': 'Params', 'msg': '方法 %s 要接的参数是 %s，你写的是 %s' % (fn, ', '.join(want), ', '.join(s['params']) or '（没有）'),
                                   'line': s['line'], 'want': want, 'got': s['params']}; return res
        else:
            f = ns.get(fn)
            if not callable(f):
                res['fail'] = {'type': 'Missing', 'msg': '没找到函数 %s' % fn, 'line': None, 'have': have(ns, None, code)}; return res
            if want is not None:
                s = sig(fn, f)
                if len(s['params']) != len(want):
                    res['fail'] = {'type': 'Params', 'msg': '函数 %s 要接 %d 个参数（%s），你写了 %d 个' % (fn, len(want), ', '.join(want), len(s['params'])),
                                   'line': s['line'], 'want': want, 'got': s['params']}; return res
        for t in tests:
            r = {}
            try:
                if kind == 'leet':
                    got = run_ops(cls, t['ops'], t.get('args') or []) if design else norm(getattr(cls(), fn)(**build_kwargs(pid, cls, fn, t['in'])))
                else:
                    got = json.loads(json.dumps(f(*copy.deepcopy(t['in'])), default=list))
                r['got'] = got
                r['ok'] = same(got, t['out'], t.get('anyOrder'))
            except BaseException as e:
                r['err'] = err_info(e)
            res['tests'].append(r)
        return res
    finally:
        sys.stdout = old
        res['out'] = buf.getvalue()[:4000]


def run_json(job_json):
    return json.dumps(run(json.loads(job_json)), ensure_ascii=False, default=str)
