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
    try:
        tr = trace_special(p, q) or T.trace_one(p, q)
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
