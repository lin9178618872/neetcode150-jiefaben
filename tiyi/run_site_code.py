"""v142 「帮我测试是不是全部可以运行」: run EVERY piece of code on the site (all four lists) in CPython through pyrun/harness.py —
the same checker the page's ▶ 运行我的代码 uses (🍼/🧩/🧗 cards as plain functions, 🔀/🏢/🧭/⬆️ cards LeetCode style):
  · every card's reference answer on all of its own tests (must all pass);
  · every Python solution of every problem on the statement's examples (示例 / Example: 输入 → 输出), when they can be parsed.
Each card / solution runs in a worker process with a time limit. Writes tiyi/run_site_code.json and prints a summary.
usage: run_site_code.py [src …]   (default: nc carl ext zt)"""
import ast, json, os, re, signal, sys
from multiprocessing import Pool
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(ROOT, 'pyrun'))
from common import page_data, statement, official_examples
from make_plain_batches import LV, card

LEVEL = {lv: name for lv, name in LV}
# answers the examples cannot check as plain values: a copied random-pointer list / graph (a node comes back), encode→decode
# (the example shows the round trip), and problems the statement says accept more than one answer
SPECIAL = {'copy-linked-list-with-random-pointer', 'clone-graph', 'string-encode-and-decode', 'longest-palindromic-substring'}
SPECIAL |= {'zt-implement-rand10-using-rand7', 'zt-insert-delete-getrandom-o1', 'zt-insert-delete-getrandom-o1-duplicates-allowed', 'zt-shuffle-an-array', 'zt-random-pick-index', 'zt-random-pick-with-weight', 'zt-linked-list-random-node'}   # random answers
# inputs only LeetCode's judge can build (its NestedInteger / Iterator / Master classes, a multi-level list, a node with `next`):
# the code is compiled and its classes defined, not called
JUDGE_ONLY = {'zt-flatten-nested-list-iterator', 'zt-mini-parser', 'zt-peeking-iterator', 'zt-guess-the-word',
              'zt-flatten-a-multilevel-doubly-linked-list', 'ext-populating-next-right-pointers-in-each-node-ii'}

class Slow(Exception):
    pass

def _alarm(*a):
    raise Slow('跑太久了（超过 10 秒）')

def deep_sort(v):
    if isinstance(v, list):
        xs = [deep_sort(x) for x in v]
        try: return sorted(xs, key=lambda x: json.dumps(x, sort_keys=True))
        except Exception: return xs
    return v

def _inorder(t, out):
    if t: _inorder(t.left, out); out.append(t.val); _inorder(t.right, out)
    return out

def _height(t):
    return 0 if not t else 1 + max(_height(t.left), _height(t.right))

def _balanced(t):
    return not t or (abs(_height(t.left) - _height(t.right)) <= 1 and _balanced(t.left) and _balanced(t.right))

def _flips(arr, ks):
    a = list(arr)
    for k in ks: a[:k] = a[:k][::-1]
    return a

def _happy(s, a, b, c):
    from collections import Counter
    k = Counter(s)
    return all(x not in s for x in ('aaa', 'bbb', 'ccc')) and k['a'] <= a and k['b'] <= b and k['c'] <= c

# problems whose statement accepts any right answer: check the answer itself (args = the example's inputs, want = its output)
VALID = {
    'carl-convert-sorted-array-to-binary-search-tree': lambda ret, kw, want: _inorder(ret, []) == kw['nums'] and _balanced(ret),
    'ext-sort-characters-by-frequency': lambda ret, kw, want: sorted(ret) == sorted(kw['s']) and all(ret.count(ret[i]) >= ret.count(ret[i + 1]) for i in range(len(ret) - 1)) and ''.join(x for i, x in enumerate(ret) if i == 0 or ret[i - 1] != x).__len__() == len(set(ret)),
    'ext-find-unique-binary-string': lambda ret, kw, want: len(ret) == len(kw['nums']) and set(ret) <= {'0', '1'} and ret not in kw['nums'],
    'zt-longest-happy-string': lambda ret, kw, want: len(ret) == len(want) and _happy(ret, kw['a'], kw['b'], kw['c']),
    'zt-pancake-sorting': lambda ret, kw, want: len(ret) <= 10 * len(kw['arr']) and _flips(kw['arr'], ret) == sorted(kw['arr']),
    'zt-find-n-unique-integers-sum-up-to-zero': lambda ret, kw, want: len(ret) == kw['n'] and len(set(ret)) == kw['n'] and sum(ret) == 0,
    'zt-subarray-with-elements-greater-than-varying-threshold': lambda ret, kw, want: ret == -1 and want == -1 or ret > 0 and any(all(x > kw['threshold'] / ret for x in kw['nums'][i:i + ret]) for i in range(len(kw['nums']) - ret + 1)),
}

class QuadNode:
    def __init__(self, val=False, isLeaf=False, topLeft=None, topRight=None, bottomLeft=None, bottomRight=None):
        self.val, self.isLeaf, self.topLeft, self.topRight, self.bottomLeft, self.bottomRight = val, isLeaf, topLeft, topRight, bottomLeft, bottomRight

def quad_out(n):
    """LeetCode's serialisation of a quad tree: level order of [isLeaf, val], null for missing children"""
    from collections import deque
    out, q = [], deque([n])
    while q:
        x = q.popleft()
        if x is None: out.append(None); continue
        out.append([int(x.isLeaf), int(x.val)])
        q.extend([None] * 4 if x.isLeaf else [x.topLeft, x.topRight, x.bottomLeft, x.bottomRight])
    while out and out[-1] is None: out.pop()
    return out

class MountainArray:
    def __init__(self, a): self.a = a
    def get(self, i): return self.a[i]
    def length(self): return len(self.a)

class Employee:
    def __init__(self, id, importance, subordinates): self.id, self.importance, self.subordinates = id, importance, subordinates

def judge_helpers(pid, ns, raw):
    """what LeetCode's judge hands an interactive problem: the API it calls, built from the example; returns the inputs left"""
    raw = dict(raw)
    if pid == 'ext-first-bad-version':
        bad = raw.pop('bad'); ns['isBadVersion'] = lambda v: v >= bad
    elif pid == 'zt-implement-rand10-using-rand7':
        import random; ns['rand7'] = lambda: random.randint(1, 7); raw.pop('n', None)
    elif pid == 'zt-guess-number-higher-or-lower':
        pick = raw.pop('pick'); ns['guess'] = lambda x: 0 if x == pick else (-1 if x > pick else 1)
    elif pid == 'zt-find-in-mountain-array':
        ns['MountainArray'] = MountainArray; raw['mountainArr'] = MountainArray(raw['mountainArr'])
    elif pid == 'zt-employee-importance':
        ns['Employee'] = Employee; raw['employees'] = [Employee(*e) for e in raw['employees']]
    return raw

def close(a, b):
    """decimals: the statement rounds them (30.66667); lists: an empty part may come back as None"""
    if isinstance(a, float) or isinstance(b, float):
        try: return abs(float(a) - float(b)) <= 1e-5 * max(1, abs(float(b)))
        except Exception: return False
    if isinstance(a, list) and isinstance(b, list):
        return len(a) == len(b) and all(close(x, y) for x, y in zip(a, b))
    if a is None and b == []: return True
    return a == b

_ORIG_ADAPT = None

def run_sol(job):
    """a problem's own solution on the statement's examples: the example's names mapped onto the method's parameters (in order
    when the names differ), a design problem driven from the class its first op names, an in-place answer (returns None) read
    off its first argument; 'loose' = right when the order of the answer's items is ignored"""
    import harness, copy, inspect
    res = {'fail': None, 'tests': []}
    ns = harness.namespace()
    if job['pid'] == 'zt-construct-quad-tree': ns['Node'] = QuadNode
    for k in ('NestedInteger', 'Iterator', 'Master'): ns.setdefault(k, type(k, (), {}))   # the judge's classes, named in type hints
    global _ORIG_ADAPT
    if _ORIG_ADAPT is None: _ORIG_ADAPT = harness.adapt          # wrap the original once (run_sol may run many times in one process)
    _ad = _ORIG_ADAPT
    def adapt(pid, name, ann, value, kw):
        if 'TreeNode' in (ann or '') and 'List[' in (ann or '') and isinstance(value, list) and value and isinstance(value[0], list):
            return [harness.build_tree(v) for v in value]
        return _ad(pid, name, ann, value, kw)
    harness.adapt = adapt
    try: exec(compile(job['code'], harness.FILE, 'exec'), ns)
    except BaseException as e: res['fail'] = harness.err_info(e); return res
    for t in job['tests']:
        r = {}
        try:
            if isinstance(ns.get('Codec'), type) and not isinstance(ns.get('Solution'), type) and 'in' in t:
                root = harness.build_tree(list(t['in'].values())[0])          # 297 / 449: serialize, then deserialize — the tree must come back
                c = ns['Codec'](); r['got'] = harness.norm(c.deserialize(c.serialize(root)))
                r['ok'] = harness.same(r['got'], harness.norm(root)); res['tests'].append(r); continue
            if 'ops' in t:
                cls = ns.get(t['ops'][0])
                if not isinstance(cls, type):          # NeetCode names it differently (PrefixTree for Trie, CountSquares …): the class that has the ops
                    names = set(t['ops'][1:])
                    cs = [v for v in ns.values() if isinstance(v, type) and harness.mine(v) and names <= set(dir(v))]
                    if not cs: raise NameError('没有 class %s' % t['ops'][0])
                    cls = cs[-1]; t = dict(t, ops=[cls.__name__] + t['ops'][1:])
                args = [list(x) for x in (t.get('args') or [])]
                try:                                    # the constructor's ListNode / TreeNode arguments built the way a method's are
                    sig = inspect.signature(cls.__init__)
                    ps = [(n, '' if q.annotation is inspect._empty else str(q.annotation)) for n, q in sig.parameters.items() if n != 'self']
                    if args and t['ops'][0] == cls.__name__:
                        args[0] = [harness.adapt(job['pid'], n, a, v, {}) for (n, a), v in zip(ps, args[0])] + args[0][len(ps):]
                except (TypeError, ValueError): pass
                got = harness.run_ops(cls, t['ops'], args)
            else:
                cls = ns.get('Solution'); fn = job['fn']
                params = harness.m_params(cls, fn); raw = judge_helpers(job['pid'], ns, t['in'])
                if job['pid'] == 'ext-delete-node-in-a-linked-list':       # the judge hands over the node itself, then reads the list
                    head = harness.build_list(raw['head']); node = head
                    while node.val != raw['node']: node = node.next
                    getattr(cls(), fn)(node); r['got'] = harness.norm(head); r['ok'] = harness.same(r['got'], t['out']); res['tests'].append(r); continue
                if 'pos' in raw: raw.setdefault('index', raw['pos'])
                given = [k for k in raw if k != 'pos' or 'pos' in params]
                if set(params) <= set(raw): use = {k: raw[k] for k in params}
                elif len(given) == len(params): use = {params[i]: raw[given[i]] for i in range(len(params))}
                else: raise TypeError('例子给了 %s，方法要 %s' % (', '.join(t['in']), ', '.join(params)))
                if 'index' in raw: use['index'] = raw['index']
                kw = harness.build_kwargs(job['pid'], cls, fn, use)
                kw = {k: v for k, v in kw.items() if k in params}
                ret = getattr(cls(), fn)(**kw)
                if job['pid'] in VALID:
                    r['got'] = harness.norm(ret); r['ok'] = bool(VALID[job['pid']](ret, {p: (t['in'].get(p) if p in t['in'] else use.get(p)) for p in params}, t['out']))
                    r['valid'] = True; res['tests'].append(r); continue
                ann = str(inspect.signature(getattr(cls, fn)).return_annotation)
                got = quad_out(ret) if isinstance(ret, QuadNode) else harness.norm(kw[params[0]] if ret is None and 'None' in ann and params else ret)
            r['got'] = got
            special = job['pid'] in SPECIAL
            if t.get('noCheck') or special: r['ok'] = None; r['special'] = special
            else:
                r['ok'] = harness.same(got, t['out']) or close(got, t['out']) \
                    or (isinstance(got, list) and got and not isinstance(t['out'], list) and got[0] == t['out'])   # a node handed back: its value
                if not r['ok'] and deep_sort(got) == deep_sort(t['out']): r['ok'], r['loose'] = True, True
        except BaseException as e:
            r['err'] = harness.err_info(e)
        res['tests'].append(r)
    return res

def run_job(job):
    import harness
    signal.signal(signal.SIGALRM, _alarm)
    signal.alarm(10)
    try:
        res = run_sol(job['job']) if job['meta']['what'] in ('sol', 'best') else harness.run(job['job'])
    except Slow as e:
        res = {'fail': {'type': 'Slow', 'msg': str(e)}, 'tests': []}
    except BaseException as e:
        res = {'fail': {'type': type(e).__name__, 'msg': str(e)[:200]}, 'tests': []}
    finally:
        signal.alarm(0)
    return dict(job['meta'], fail=res.get('fail'), tests=[{k: t.get(k) for k in ('ok', 'err', 'got', 'loose', 'special')} for t in res.get('tests', [])])

# ---------- the statement's examples, parsed into a test ----------
def lit(s):
    s = s.strip().rstrip('，,。.')
    try: return json.loads(s)
    except Exception: pass
    try: return ast.literal_eval(re.sub(r'\btrue\b', 'True', re.sub(r'\bfalse\b', 'False', re.sub(r'\bnull\b', 'None', s))))
    except Exception: raise ValueError(s[:60])

def split_top(s):
    parts, depth, cur, q = [], 0, '', None
    for ch in s:
        if q:
            cur += ch
            if ch == q: q = None
            continue
        if ch in '"\'': q = ch
        depth += ch in '[({'; depth -= ch in '])}'
        if ch == ',' and depth == 0: parts.append(cur); cur = ''
        else: cur += ch
    parts.append(cur)
    return [x.strip() for x in parts if x.strip()]

def example_test(inp, out, design):
    if design:
        m = re.match(r'\s*(\[.*?\])\s*(\[.*\])\s*$', inp.replace('\n', ' '))
        if not m: raise ValueError('design input')
        return {'ops': lit(m.group(1)), 'args': lit(m.group(2)), 'out': lit(out)}
    kw = {}
    for i, part in enumerate(split_top(inp)):
        m = re.match(r'\s*([A-Za-z_]\w*)\s*=(?!=)\s*(.*)$', part, re.S)
        if m: kw[m.group(1)] = lit(m.group(2))
        else: kw['_%d' % i] = lit(part)          # 「输入: [3,2,1,5,6,4], k = 2」: an unnamed value, matched to the method by order
    return {'in': kw, 'out': lit(out)}

def jobs_for(srcs):
    out = []
    for p in page_data():
        if p['src'] not in srcs: continue
        for lv, _ in LV:                       # every card
            m = card(p, lv)
            if not m or m.get('skip') or not m.get('code'): continue
            kind = 'leet' if lv[0] in 'vu' else 'func'
            out.append({'job': {'code': m['code'], 'fn': m['fn'], 'tests': m.get('tests') or [], 'kind': kind, 'pid': p['id']},
                        'meta': {'what': 'card', 'src': p['src'], 'id': p['id'], 'lv': lv, 'n': len(m.get('tests') or [])}})
        try: exs = official_examples(statement(p)[1], p['id'])
        except Exception: exs = []
        pys = [s for s in p['sols'] if s.get('l') == 'py']
        for i, s in enumerate(pys):           # every Python solution
            tr = next((x.get('tr') for x in pys if x.get('tr')), None)
            body = re.split(r'(?m)^class\s+Solution\b', s['c'])
            defs = re.findall(r'(?m)^\s+def\s+(\w+)\s*\(\s*self', body[1]) if len(body) > 1 else []
            mm = re.match(r'(\w+)', (tr or {}).get('method') if (tr or {}).get('method') in defs else defs[0]) if defs else None
            cls = re.search(r'(?m)^class\s+(\w+)', s['c'])
            design = not mm and cls
            fn = (cls.group(1) if design else (mm.group(1) if mm else (tr or {}).get('method')))
            tests, bad = [], 0
            for lab, inp, o in exs:
                try: tests.append(example_test(inp, o, design or inp.lstrip().startswith('["')))
                except Exception: bad += 1
            if p['id'] in JUDGE_ONLY: tests = []
            meta = {'what': 'sol', 'src': p['src'], 'id': p['id'], 'sol': i, 'n': len(tests), 'unparsed': bad}
            if not fn:
                out.append({'job': {'code': s['c'], 'fn': '__none__', 'tests': [], 'kind': 'leet', 'pid': p['id']}, 'meta': dict(meta, nofn=True)}); continue
            if not tests and tr and tr.get('args') is not None and not design and '"__t"' not in json.dumps(tr['args']) and p['id'] not in JUDGE_ONLY:
                tests = [{'in': tr['args'], 'out': None, 'noCheck': True}]           # at least run it on the animation's example
                meta['traceOnly'] = True
            out.append({'job': {'code': s['c'], 'fn': fn, 'tests': tests, 'kind': 'leet', 'pid': p['id']}, 'meta': meta})
        # v149: the 🏆 answers — the problem's (tiyi/best, on the statement's examples like its solutions) and each card's
        # (tiyi/cbest, on the card's own tests through the page's checker, like the card's answer)
        bf = os.path.join(HERE, 'best', p['id'] + '.json')
        if os.path.exists(bf) and p['id'] in BEST_ITEMS:
            b, it = json.load(open(bf, encoding='utf-8')), BEST_ITEMS[p['id']]
            tests = []
            for _, i, o in ([] if p['id'] in JUDGE_ONLY else exs):
                try: tests.append(example_test(i, o, it['design'] or i.lstrip().startswith('["')))
                except Exception: pass
            out.append({'job': {'code': b['code'], 'fn': it['fn'], 'tests': tests, 'kind': 'leet', 'pid': p['id']},
                        'meta': {'what': 'best', 'src': p['src'], 'id': p['id'], 'sol': 'best', 'n': len(tests), 'unparsed': 0}})
        cf = os.path.join(HERE, 'cbest', p['id'] + '.json')
        if os.path.exists(cf):
            for lv, b in (json.load(open(cf, encoding='utf-8')).get('cards') or {}).items():
                m = card(p, lv)
                if not m: continue
                out.append({'job': {'code': b['code'], 'fn': m['fn'], 'tests': m.get('tests') or [], 'kind': 'leet', 'pid': p['id']},
                            'meta': {'what': 'card', 'src': p['src'] + ' 🏆', 'id': p['id'], 'lv': lv, 'n': len(m.get('tests') or [])}})
    return out

BEST_ITEMS = {}
for _f in __import__('glob').glob(os.path.join(HERE, 'in_best', '*.json')):
    for _it in json.load(open(_f, encoding='utf-8')): BEST_ITEMS[_it['id']] = _it

if __name__ == '__main__':
    srcs = sys.argv[1:] or ['nc', 'carl', 'ext', 'zt']
    jobs = jobs_for(srcs)
    print('jobs', len(jobs), flush=True)
    with Pool(8) as pool:
        res = pool.map(run_job, jobs, chunksize=20)
    json.dump(res, open(os.path.join(HERE, 'run_site_code.json'), 'w', encoding='utf-8'), ensure_ascii=False)
    # summary
    from collections import Counter
    c = Counter(); probs = []
    for r in res:
        k = r['what'] + ':' + r['src']
        c[k + ' total'] += 1
        ts = r['tests']
        if r['what'] == 'card':
            c['card tests'] += len(ts)
            ok = not r['fail'] and len(ts) == r['n'] and all(t.get('ok') for t in ts)
            if ok: c[k + ' ok'] += 1
            else: probs.append(r)
        else:
            if r['fail']: probs.append(r); continue
            errs = [t for t in ts if t.get('err')]
            if errs: probs.append(r); continue
            c[k + ' ran'] += 1
            checked = [t for t in ts if t.get('ok') is not None]
            if r.get('traceOnly'): c[k + ' ran on animation example only'] += 1
            elif ts and all(t.get('special') for t in ts): c[k + ' ran (answer not checkable as a plain value)'] += 1
            elif not ts and r['id'] in JUDGE_ONLY: c[k + ' compiled only (needs LeetCode judge objects)'] += 1
            elif not ts: c[k + ' no parsable example'] += 1
            elif all(t.get('ok') for t in ts): c[k + ' examples match'] += 1; c[k + '   (of them: answer in another order)'] += any(t.get('loose') for t in ts)
            else: c[k + ' example differs'] += 1; probs.append(dict(r, differs=True))
    for k in sorted(c): print(k, c[k])
    print('problems to look at:', len(probs))
    json.dump(probs, open(os.path.join(HERE, 'run_site_code_problems.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
