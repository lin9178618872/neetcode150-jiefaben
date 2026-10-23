"""Run one 🔀 一题多变 variant (a changed copy of the problem's own solution, LeetCode style) — used by verify_vary.py.
As a script: reads a job {pid, code, fn, tests, brute, gen, n} as JSON on stdin and prints {tests: [...], random: {...}}.
  · function style: code has `class Solution` with the method `fn`; a test is {"in": {param: value}, "out": value}
  · design style:   code has the class `fn`; a test is {"ops": ["MinStack", "push", …], "args": [[], [3], …], "out": [null, …]}
Inputs are built the way the page's 运行动画 builds them (trace_runner.adapt: lists become ListNode / TreeNode by the type
hints or the parameter names); answers are compared as plain JSON (a linked list → its values, a tree → its level order).
`brute` is a simple, surely-right answer (a function with the method's parameter names, or a class named `fn`) and `gen(rng)`
makes random inputs; the variant must agree with it on every one."""
import copy, json, math, os, random, resource, signal, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import trace_runner as T                                  # noqa: E402

class NaryNode(T.Node):
    """an N-ary tree's node (LeetCode's Node(val, children)), as trace_ext.py builds them for the page's 运行动画"""
    def __init__(self, val=0, children=None, left=None, right=None, next=None, neighbors=None, random=None):
        super().__init__(val, neighbors, next, random)
        self.left, self.right = left, right
        self.children = children if children is not None else []

def build_nary(vals):
    """LeetCode's level order with null separators, e.g. [1,null,3,2,4,null,5,6]"""
    if not vals:
        return None
    root = NaryNode(vals[0]); q = T.deque([root]); i = 2
    while q and i <= len(vals):
        node = q.popleft()
        while i < len(vals) and vals[i] is not None:
            c = NaryNode(vals[i]); node.children.append(c); q.append(c); i += 1
        i += 1
    return root

_adapt = T.adapt
def adapt(pid, name, ann, value, kwargs):
    """trace_runner.adapt, plus N-ary trees (the n-ary problems' root given as a level-order list)"""
    if 'n-ary' in pid and name == 'root' and isinstance(value, list):
        return build_nary(value)
    return _adapt(pid, name, ann, value, kwargs)
T.adapt = adapt                                           # trace_vary.py records with the same inputs (it imports this file)

def namespace():
    return {
        'List': T.List, 'Dict': T.Dict, 'Set': T.Set, 'Tuple': T.Tuple, 'Optional': T.Optional, 'Any': T.Any,
        'deque': T.deque, 'defaultdict': T.defaultdict, 'Counter': T.Counter, 'OrderedDict': T.OrderedDict,
        'collections': T.collections, 'heapq': T.heapq, 'math': T.math, 'bisect': T.bisect,
        'itertools': T.itertools, 'functools': T.functools, 'string': T.string,
        'ListNode': T.ListNode, 'TreeNode': T.TreeNode, 'Node': T.Node, 'Interval': T.Interval,
    }

def norm(v, depth=0):
    """an answer as plain JSON: linked list → values, tree → level order (trailing None dropped), set → sorted list"""
    if depth > 60: return '…'
    if v is None or isinstance(v, (bool, int, str)): return v
    if isinstance(v, float): return v if math.isfinite(v) else str(v)
    if isinstance(v, T.ListNode):
        out, seen, n = [], set(), v
        while n is not None and id(n) not in seen and len(out) < 10000:
            seen.add(id(n)); out.append(norm(n.val, depth + 1)); n = n.next
        return out
    if isinstance(v, T.TreeNode):
        out, q = [], T.deque([v])
        while q and len(out) < 10000:
            n = q.popleft()
            if n is None: out.append(None); continue
            out.append(norm(n.val, depth + 1)); q.append(n.left); q.append(n.right)
        while out and out[-1] is None: out.pop()
        return out
    if isinstance(v, T.Interval): return [norm(v.start), norm(v.end)]
    if isinstance(v, T.Node): return norm(v.val, depth + 1)
    if isinstance(v, (list, tuple, T.deque)): return [norm(x, depth + 1) for x in v]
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

class Slow(Exception):
    pass

def _alarm(signum, frame):
    raise Slow()

def timed(f, sec=2.0):
    signal.signal(signal.SIGALRM, _alarm)
    signal.setitimer(signal.ITIMER_REAL, sec)
    try: return f()
    finally: signal.setitimer(signal.ITIMER_REAL, 0)

def build_kwargs(pid, cls, fn, raw):
    """the method's arguments built from a test's JSON inputs (as the page's 运行动画 does)"""
    params, anns = T.m_params(cls, fn), T.m_anns(cls, fn)
    missing = [p for p in params if p not in raw]
    if missing: raise ValueError('测试的 in 少了参数 %s（方法 %s 的参数是 %s）' % (missing, fn, params))
    kw = {p: T.adapt(pid, p, anns.get(p, ''), copy.deepcopy(raw[p]), raw) for p in params}
    root = kw.get('root')
    for p, v in list(kw.items()):
        want_node = 'TreeNode' in (anns.get(p) or '') or (not anns.get(p) and p.lower() in ('p', 'q'))
        if want_node and not isinstance(v, T.TreeNode) and root is not None:
            kw[p] = T.find_node(root, v)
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

class Variant:
    def __init__(self, pid, code, fn):
        self.pid, self.fn = pid, fn
        self.ns = namespace()
        exec(compile(code, T.SOL_FILE, 'exec'), self.ns)
        if fn in self.ns and isinstance(self.ns[fn], type):
            self.kind, self.cls = 'design', self.ns[fn]
        else:
            self.kind, self.cls = 'func', self.ns.get('Solution')
            if self.cls is None: raise ValueError('code 里要有 class Solution（或者 fn 写设计题的类名）')
            if not callable(getattr(self.cls, fn, None)): raise ValueError('class Solution 里没有方法 %s' % fn)
    def params(self):
        return T.m_params(self.cls, self.fn) if self.kind == 'func' else []
    def run(self, t):
        if self.kind == 'design':
            return run_ops(self.cls, t['ops'], t.get('args') or [])
        return norm(getattr(self.cls(), self.fn)(**build_kwargs(self.pid, self.cls, self.fn, t['in'])))

def brute_runner(var, brute_code):
    ns = namespace()
    exec(compile(brute_code, '<brute>', 'exec'), ns)
    if var.kind == 'design':
        bcls = ns.get(var.fn)
        if not isinstance(bcls, type): raise ValueError('brute 要写一个同名的类 %s' % var.fn)
        return lambda t: run_ops(bcls, t['ops'], t.get('args') or [])
    bf = ns.get('brute')
    if not callable(bf): raise ValueError('brute 里要有函数 brute(…)')
    return lambda t: norm(bf(**build_kwargs(var.pid, var.cls, var.fn, t['in'])))

def main():
    resource.setrlimit(resource.RLIMIT_CPU, (40, 40))
    try: resource.setrlimit(resource.RLIMIT_AS, (1024 * 1024 * 1024, 1024 * 1024 * 1024))
    except Exception: pass
    sys.setrecursionlimit(5000)
    job = json.loads(sys.stdin.read())
    res = {'tests': [], 'random': None, 'err': None, 'kind': None, 'params': None}
    try:
        var = Variant(job['pid'], job['code'], job['fn'])
        res['kind'], res['params'] = var.kind, var.params()
    except Exception as e:
        res['err'] = 'code 跑不起来：%s: %s' % (type(e).__name__, str(e)[:160]); print(json.dumps(res, ensure_ascii=False)); return
    any_order = any(isinstance(t, dict) and t.get('anyOrder') for t in job['tests'])
    bf = None
    if job.get('brute'):
        try: bf = brute_runner(var, job['brute'])
        except Exception as e: res['err'] = 'brute 跑不起来：%s: %s' % (type(e).__name__, str(e)[:160])
    for t in job['tests']:
        r = {}
        try: r['got'] = timed(lambda: var.run(t))
        except Slow: r['err'] = '跑太久（超过 2 秒）'
        except Exception as e: r['err'] = '%s: %s' % (type(e).__name__, str(e)[:160])
        if bf and 'err' not in r:
            try: r['brute'] = timed(lambda: bf(t))
            except Exception as e: r['brute_err'] = '%s: %s' % (type(e).__name__, str(e)[:120])
        res['tests'].append(r)
    if bf and job.get('gen') and not res['err']:
        ns = namespace()
        try:
            exec(compile(job['gen'], '<gen>', 'exec'), ns)
            gen = ns['gen']
        except Exception as e:
            res['err'] = 'gen 跑不起来：%s: %s' % (type(e).__name__, str(e)[:160]); gen = None
        if gen:
            seen, bad, n = set(), None, 0
            for seed in range(1, job.get('n', 100) + 1):
                try:
                    t = gen(random.Random(seed))
                    if var.kind == 'func': t = {'in': t}
                    seen.add(json.dumps(t, sort_keys=True, default=str))
                    a = timed(lambda: var.run(t)); b = timed(lambda: bf(t))
                except Slow:
                    bad = {'seed': seed, 'input': t, 'err': '跑太久（超过 2 秒），gen 造的数据小一点'}; break
                except Exception as e:
                    bad = {'seed': seed, 'input': locals().get('t'), 'err': '%s: %s' % (type(e).__name__, str(e)[:160])}; break
                n += 1
                if not same(a, b, any_order):
                    bad = {'seed': seed, 'input': t, 'code': a, 'brute': b}; break
            res['random'] = {'ran': n, 'distinct': len(seen), 'bad': bad}
    print(json.dumps(res, ensure_ascii=False, default=str))

if __name__ == '__main__':
    main()
