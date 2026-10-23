"""The run animation of every 🏢 大厂真题 solution on LeetCode's Example 1 (trace_ext.trace_one) → zt/traces.json."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
os.chdir(ROOT)
import trace_ext as T
import trace_runner as TR



class NestedInteger:
    """LeetCode's NestedInteger, for flatten-nested-list-iterator: an int or a list of them"""
    def __init__(self, v):
        self.v = v if isinstance(v, int) else [NestedInteger(x) for x in v]
    def isInteger(self): return isinstance(self.v, int)
    def getInteger(self): return self.v if isinstance(self.v, int) else None
    def getList(self): return self.v if isinstance(self.v, list) else None


def find_node(root, val):
    stack = [root]
    while stack:
        n = stack.pop()
        if n is None: continue
        if n.val == val: return n
        stack += [n.left, n.right]
    return None


def as_nodes(v):
    """every tree inside a recorded value → 「节点 <its value>」 (the node alone, not the subtree hanging from it)"""
    if isinstance(v, dict):
        if v.get('__t') == 'tree': return {"__t": "node", "v": v['v'][0] if v['v'] else None}
        return {k: as_nodes(x) for k, x in v.items()}
    if isinstance(v, list): return [as_nodes(x) for x in v]
    return v


def label_nodes(tr, keep):
    """only the variable `keep` (the tree itself) stays drawn as a tree; the others are pointers into it"""
    for st in tr['steps']:
        if st.get('d'): st['d'] = {k: (x if k == keep else as_nodes(x)) for k, x in st['d'].items()}
    return tr


# problems whose run animation draws several trees at once (each pointer variable as its whole subtree) and so cannot fit
# its window: there only the tree parameter is drawn, the pointers are 「节点 5」 (testkit wincov ?play=1 finds them)
LABEL_NODES = {'flatten-binary-tree-to-linked-list'}

# problems whose examples make the run animation's table too tall for its window (wincov animInner): the animation runs on
# this smaller input instead (same lines as q['examples']). min-cost-in-time: maxTime 30 → a 31 × 6 table; here 4 × 4, and
# the cheap road 0→1→3 takes 4 > 3 minutes, so the time limit shows (answer 18 via 0→2→3)
SMALL_EXAMPLE = {'minimum-cost-to-reach-destination-in-time': '3\n[[0,1,2],[1,3,2],[0,2,1],[2,3,1]]\n[5,1,10,3]',
                 # the fetched first example is a 59 × 1 grid (59 rows on the stage); LeetCode's own example 1 instead
                 'check-if-there-is-a-valid-path-in-a-grid': '[[2,4,3],[6,5,2]]'}


# ---- LeetCode's helper classes / judge APIs for the interactive problems (batch 3 on) ----
class NestedIntegerP:
    """LeetCode's NestedInteger as a parser builds it (mini-parser): NestedInteger(), NestedInteger(5), add, setInteger"""
    def __init__(self, value=None):
        self._int, self._list = value, (None if value is not None else [])
    def isInteger(self): return self._int is not None
    def add(self, elem):
        if self._list is None: self._list, self._int = [], None
        self._list.append(elem)
    def setInteger(self, value): self._int, self._list = value, None
    def getInteger(self): return self._int
    def getList(self): return self._list


class QuadNode:
    """LeetCode's Node of construct-quad-tree"""
    def __init__(self, val=False, isLeaf=False, topLeft=None, topRight=None, bottomLeft=None, bottomRight=None):
        self.val, self.isLeaf = val, isLeaf
        self.topLeft, self.topRight, self.bottomLeft, self.bottomRight = topLeft, topRight, bottomLeft, bottomRight


def quad_ser(root):
    """LeetCode's output for a quad tree: level order, each node [isLeaf, val], null where nothing hangs"""
    out, todo = [], [root]
    while todo:
        n = todo.pop(0)
        if n is None: out.append(None); continue
        out.append([int(n.isLeaf), int(n.val)])
        todo += [n.topLeft, n.topRight, n.bottomLeft, n.bottomRight]
    while out and out[-1] is None: out.pop()
    return out


class Employee:
    def __init__(self, id, importance, subordinates):
        self.id, self.importance, self.subordinates = id, importance, subordinates


class MountainArray(list):
    """LeetCode's MountainArray (get / length); a list, so the animation shows the numbers"""
    def get(self, index): return self[index]
    def length(self): return len(self)


class Master:
    """LeetCode's judge for guess-the-word: guess(word) says how many letters are right in the right place"""
    def __init__(self, secret, allowed):
        self.secret, self.allowed, self.tries, self.found = secret, allowed, 0, False
    def guess(self, word):
        self.tries += 1
        hits = sum(a == b for a, b in zip(word, self.secret))
        if hits == len(self.secret): self.found = True
        return hits


def shown_extra(v, depth, conv):
    """how the animation shows the helper objects (NotImplemented: trace_runner.conv as usual)"""
    if isinstance(v, NestedIntegerP):
        return v._int if v.isInteger() else [conv(x, depth + 1) for x in (v._list or [])][:60]
    if isinstance(v, QuadNode):
        return ('叶子 %d' % int(v.val)) if v.isLeaf else '分成 4 块'
    if isinstance(v, Employee):
        return {"__t": "dict", "v": {"id": v.id, "importance": v.importance, "subordinates": conv(v.subordinates, depth + 1)}}
    if isinstance(v, Master):
        return '裁判（已经猜了 %d 次）' % v.tries
    return NotImplemented


def record_with(code, ns, run):
    """T.record, with trace_runner.conv also knowing the helper classes above"""
    orig = TR.conv
    def conv2(v, depth=0):
        r = shown_extra(v, depth, conv2)
        return orig(v, depth) if r is NotImplemented else r
    TR.conv = conv2
    try:
        steps, trunc, out = T.record(code, ns, run)
        return steps, trunc, out, conv2
    finally:
        TR.conv = orig


def trace_interactive(p, q):
    """problems whose method talks to a LeetCode object or API instead of plain values"""
    code, slug = p['sols'][0]['c'], p['slug']
    meta = json.loads(q['meta']) if q['meta'] else {}
    vals = [json.loads(l) for l in q['examples'].split('\n') if l.strip()]
    ns = T.fresh_ns()
    name = meta.get('name')
    if slug == 'mini-parser':
        ns['NestedInteger'] = NestedIntegerP
        def run(ns, steps, out): out["ret"] = ns["Solution"]().deserialize(vals[0])
        args = {"s": vals[0]}
    elif slug == 'guess-number-higher-or-lower':
        n, pick = vals[0], vals[1]
        ns['guess'] = lambda num: 0 if num == pick else (-1 if num > pick else 1)
        def run(ns, steps, out): out['ret'] = ns['Solution']().guessNumber(n)
        args = {"n": n, "pick": pick}
    elif slug == 'find-in-mountain-array':
        arr, target = vals[0], vals[1]
        def run(ns, steps, out): out['ret'] = ns['Solution']().findInMountainArray(target, MountainArray(arr))
        args = {"mountainArr": arr, "target": target}
    elif slug == 'construct-quad-tree':
        ns['Node'] = QuadNode
        grid = vals[0]
        def run(ns, steps, out): out['ret'] = ns['Solution']().construct(grid)
        args = {"grid": grid}
    elif slug == 'merge-bsts-to-create-single-bst':
        trees = vals[0]
        def run(ns, steps, out): out['ret'] = ns['Solution']().canMerge([TR.build_tree(t) for t in trees])
        args = {"trees": [{"__t": "tree", "v": t} for t in trees]}
    elif slug == 'employee-importance':
        ns['Employee'] = Employee
        rows, eid = vals[0], vals[1]
        def run(ns, steps, out): out['ret'] = ns['Solution']().getImportance([Employee(*r) for r in rows], eid)
        args = {"employees": rows, "id": eid}
    elif slug == 'guess-the-word':
        secret, words, allowed = vals[0], vals[1], vals[2]
        master = Master(secret, allowed)
        def run(ns, steps, out):
            ns['Solution']().findSecretWord(words, master)
            out['ret'] = ('猜中了 %s，用了 %d 次' % (secret, master.tries)) if master.found else '没猜中'
        args = {"secret": secret, "words": words, "allowedGuesses": allowed}
    elif slug == 'peeking-iterator':
        t0 = json.load(open('zt/sol/peeking-iterator.json', encoding='utf-8'))['tests'][0]   # its prelude is LeetCode's Iterator
        exec(t0['prelude'], ns)
        nums, ops = t0['args']['nums'], t0['args']['operations']
        def run(ns, steps, out): out['ret'] = ns['Solution']().PeekingIterator(nums, ops)
        args = {"nums": nums, "operations": ops}
    else:
        return None
    steps, trunc, out, conv2 = record_with(code, ns, run)
    ret = out.get('ret')
    shown = quad_ser(ret) if isinstance(ret, QuadNode) else conv2(ret)
    return {"method": name, "args": args, "ret": shown, "steps": steps, "trunc": trunc}


def trace_special(p, q):
    """what trace_ext.trace_one cannot do: a design class whose constructor / methods take a tree or a list (types from
    LeetCode's metaData), a tree node passed by its value (distanceK's target), LeetCode's NestedInteger"""
    code, meta, slug = p['sols'][0]['c'], json.loads(q['meta']) if q['meta'] else {}, p['slug']
    vals = [json.loads(l) for l in q['examples'].split('\n') if l.strip()]
    ns = T.fresh_ns()
    if slug == 'flatten-nested-list-iterator':
        ns['NestedInteger'] = NestedInteger
        nested = [NestedInteger(x) for x in vals[0]]
        def run(ns, steps, out):
            it = ns['NestedIterator'](nested); res = []
            while it.hasNext():
                res.append(it.next())
            out['ret'] = res
        steps, trunc, out = T.record(code, ns, run)
        return {"method": "NestedIterator", "args": {"nestedList": vals[0]}, "ret": TR.conv(out.get('ret')), "steps": steps, "trunc": trunc}
    if slug == 'flatten-a-multilevel-doubly-linked-list':
        class MNode(TR.ListNode):
            """LeetCode's Node of a multilevel doubly linked list (shown as the list its next pointers make)"""
            def __init__(self, val, prev=None, next=None, child=None):
                TR.ListNode.__init__(self, val, next)
                self.prev, self.child = prev, child
        ns['Node'] = MNode
        def build(vals):                      # LeetCode's levels: a null ends a level, more nulls = where the child hangs
            head, prev_level, attach, i = None, [], 0, 0
            while i < len(vals):
                level = []
                while i < len(vals) and vals[i] is not None:
                    node = MNode(vals[i], level[-1] if level else None)
                    if level: level[-1].next = node
                    level.append(node); i += 1
                if not level: break
                if head is None: head = level[0]
                else: prev_level[attach].child = level[0]
                i += 1; attach = 0
                while i < len(vals) and vals[i] is None: attach += 1; i += 1
                prev_level = level
            return head
        head = build(vals[0])
        def run(ns, steps, out):
            out['ret'] = ns['Solution']().flatten(head)
        steps, trunc, out = T.record(code, ns, run)
        return {"method": "flatten", "args": {"head": vals[0]}, "ret": TR.conv(out.get('ret')), "steps": steps, "trunc": trunc}
    if meta.get('classname') and (meta.get('constructor') or {}).get('params'):
        cps = [x['type'] for x in meta['constructor']['params']]
        mps = {m['name']: [x['type'] for x in m['params']] for m in meta.get('methods', [])}
        if not any(t in ('TreeNode', 'ListNode', 'ListNode[]') for t in cps + sum(mps.values(), [])):
            return None
        names, args = vals[0], vals[1]
        def run(ns, steps, out):
            ops = out.setdefault('ops', [])
            steps.append({"l": -1, "op": names[0] + "(" + ", ".join(repr(a) for a in args[0]) + ")"})
            obj = ns[meta['classname']](*[T.convert(t, a) for t, a in zip(cps, args[0])])
            for name, a in zip(names[1:], args[1:]):
                steps.append({"l": -1, "op": name + "(" + ", ".join(repr(x) for x in a) + ")"})
                ops.append([name, TR.conv(getattr(obj, name)(*[T.convert(t, x) for t, x in zip(mps.get(name, []), a)]))])
        steps, trunc, out = T.record(code, ns, run)
        return {"method": "operations", "args": {}, "ret": {"__t": "ops", "v": out.get('ops', [])}, "steps": steps, "trunc": trunc, "ops": True}
    params = meta.get('params') or []
    import re as _re
    head = next((l for l in code.split('\n') if _re.match(r'\s*def %s\(' % _re.escape(meta.get('name') or '~'), l)), '')
    node_params = {m for m in _re.findall(r'(\w+)\s*:\s*(?:Optional\[)?TreeNode', head)}
    if params and params[0]['type'] == 'TreeNode' and any(pr['name'] in node_params and pr['type'] != 'TreeNode' for pr in params):
        root = TR.build_tree(vals[0])
        call = [root] + [find_node(root, v) if pr['name'] in node_params else v for pr, v in zip(params[1:], vals[1:len(params)])]
        shown = {params[0]['name']: vals[0]}
        shown.update({pr['name']: v for pr, v in zip(params[1:], vals[1:len(params)])})
        def run(ns, steps, out):
            out['ret'] = getattr(ns['Solution'](), meta['name'])(*call)
        steps, trunc, out = T.record(code, ns, run)
        # only the tree itself is drawn as a tree; every other node (target, node, the stack, visited, …) is shown as 「节点 5」,
        # or each of them would draw its whole subtree and the window could not fit (all-nodes-distance-k: 8 trees at once)
        return label_nodes({"method": meta['name'], "args": shown, "ret": TR.conv(out.get('ret')), "steps": steps, "trunc": trunc},
                           params[0]['name'])
    return None


data = json.load(open('zt/newset.json', encoding='utf-8'))
old = json.load(open('zt/traces.json', encoding='utf-8')) if os.path.exists('zt/traces.json') else {}
out, bad = {}, []
for p in data:
    q = json.load(open('zt/q/%s.json' % p['slug'], encoding='utf-8'))
    if p['slug'] in SMALL_EXAMPLE: q = dict(q, examples=SMALL_EXAMPLE[p['slug']])
    try:
        tr = trace_interactive(p, q) or trace_special(p, q) or T.trace_one(p, q)
        if p['slug'] in LABEL_NODES:
            label_nodes(tr, next(iter(tr['args']), None))
        n = len(p['sols'][0]['c'].split('\n'))
        real = [s for s in tr['steps'] if s.get('l', -1) > 0]
        if not real:
            bad.append('%s: 没有记录到任何一行' % p['id']); continue
        if any(s['l'] > n for s in real):
            bad.append('%s: 行号超出代码' % p['id']); continue
        out[p['id']] = tr
    except Exception as e:
        bad.append('%s: %s %s' % (p['id'], type(e).__name__, str(e)[:100]))
json.dump(out, open('zt/traces.json', 'w', encoding='utf-8'), ensure_ascii=False)
print('录好 %d / %d 题；只录前 %d 步的 %d 题；失败 %d' % (len(out), len(data), TR.MAX_STEPS, sum(1 for v in out.values() if v['trunc']), len(bad)))
for b in bad:
    print('  ', b)
