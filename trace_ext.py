"""Record the run animation for every 「接着刷」 solution on LeetCode's own Example 1.
Output: ext3/traces.json  {"ext-<slug>": {"method", "args", "ret", "steps", "trunc"[, "ops"]}}"""
import json, sys, signal, os, collections, heapq, math, bisect, itertools, functools, string, re, random
from collections import deque, defaultdict, Counter, OrderedDict
from typing import List, Dict, Set, Tuple, Optional, Any
import trace_runner as TR


class Node(TR.Node):
    """One node class for N-ary trees, next-pointer trees, graphs and random-pointer lists."""
    def __init__(self, val=0, left=None, right=None, next=None, children=None, neighbors=None, random=None):
        super().__init__(val, neighbors, next, random)
        self.left, self.right = left, right
        self.children = children if children is not None else []


def build_nary(vals):
    """LeetCode's level order with null separators, e.g. [1,null,3,2,4,null,5,6]."""
    if not vals:
        return None
    root = Node(vals[0]); q = deque([root]); i = 2
    while q and i <= len(vals):
        node = q.popleft()
        while i < len(vals) and vals[i] is not None:
            c = Node(vals[i]); node.children.append(c); q.append(c); i += 1
        i += 1
    return root


def build_next_tree(vals):
    if not vals:
        return None
    root = Node(vals[0]); q = deque([root]); i = 1
    while q and i < len(vals):
        node = q.popleft()
        for side in ('left', 'right'):
            if i < len(vals):
                v = vals[i]; i += 1
                if v is not None:
                    c = Node(v); setattr(node, side, c); q.append(c)
    return root


def fresh_ns():
    return {"List": List, "Dict": Dict, "Set": Set, "Tuple": Tuple, "Optional": Optional, "Any": Any,
            "deque": deque, "defaultdict": defaultdict, "Counter": Counter, "OrderedDict": OrderedDict,
            "collections": collections, "heapq": heapq, "math": math, "bisect": bisect, "random": random,
            "itertools": itertools, "functools": functools, "string": string, "re": re,
            "ListNode": TR.ListNode, "TreeNode": TR.TreeNode, "Node": Node, "Interval": TR.Interval,
            "inf": float("inf")}


def convert(ptype, v):
    if ptype == 'ListNode':
        return TR.build_list(v)
    if ptype == 'TreeNode':
        return TR.build_tree(v)
    if ptype == 'ListNode[]':
        return [TR.build_list(x) for x in v]
    return v


def record(code, ns, run):
    """Run `run()` with line tracing inside the solution file."""
    exec(compile(code, TR.SOL_FILE, "exec"), ns)
    steps, prev, extra = [], {}, {"trunc": False}

    def tracer(frame, event, arg):
        if frame.f_code.co_filename != TR.SOL_FILE:
            return None
        if event == "line":
            if len(steps) >= TR.MAX_STEPS:
                extra["trunc"] = True
                raise TR.StepLimit()
            snap = TR.snapshot(frame)
            diff = {k: v for k, v in snap.items() if k not in prev or prev[k] != v}
            for k in prev:
                if k not in snap:
                    diff[k] = {"__del": True}
            steps.append({"l": frame.f_lineno, "d": diff})
            prev.clear(); prev.update(snap)
        return tracer

    def on_alarm(signum, frame):
        raise TR.TimeLimit()

    out = {}
    signal.signal(signal.SIGALRM, on_alarm)
    signal.setitimer(signal.ITIMER_REAL, TR.MAX_SECONDS)
    sys.settrace(tracer)
    try:
        run(ns, steps, out)
    except TR.StepLimit:
        pass
    except TR.TimeLimit:
        extra["trunc"] = True
    finally:
        sys.settrace(None)
        signal.setitimer(signal.ITIMER_REAL, 0)
    return steps, extra["trunc"], out


def trace_one(p, q):
    code = p['sols'][0]['c']
    meta = json.loads(q['meta']) if q['meta'] else {}
    lines = [l for l in q['examples'].split('\n') if l.strip() != '']
    vals = [json.loads(l) for l in lines]
    slug = p['slug']
    ns = fresh_ns()
    if meta.get('classname') or slug == 'serialize-and-deserialize-bst':
        if slug == 'serialize-and-deserialize-bst':
            def run(ns, steps, out):
                root = TR.build_tree(vals[0]); ops = out.setdefault('ops', [])
                steps.append({"l": -1, "op": "serialize(root)"})
                s = ns['Codec']().serialize(root); ops.append(["serialize", TR.conv(s)])
                steps.append({"l": -1, "op": "deserialize(" + repr(s) + ")"})
                ops.append(["deserialize", TR.conv(ns['Codec']().deserialize(s))])
        else:
            names, args = vals[0], vals[1]
            def run(ns, steps, out):
                ops = out.setdefault('ops', [])
                steps.append({"l": -1, "op": names[0] + "(" + ", ".join(repr(a) for a in args[0]) + ")"})
                obj = ns[meta['classname']](*args[0])
                for name, a in zip(names[1:], args[1:]):
                    steps.append({"l": -1, "op": name + "(" + ", ".join(repr(x) for x in a) + ")"})
                    ops.append([name, TR.conv(getattr(obj, name)(*a))])
        steps, trunc, out = record(code, ns, run)
        return {"method": "operations", "args": {}, "ret": {"__t": "ops", "v": out.get('ops', [])},
                "steps": steps, "trunc": trunc, "ops": True}
    params = meta.get('params') or []
    name = meta.get('name')
    if slug == 'first-bad-version':
        n, bad = vals[0], vals[1]
        ns['isBadVersion'] = lambda v: v >= bad
        call_args = [n]; shown = {"n": n, "bad": bad}
    elif slug == 'delete-node-in-a-linked-list':
        head = TR.build_list(vals[0]); node = head
        while node is not None and node.val != vals[1]:
            node = node.next
        call_args = [node]; shown = {"head": TR.conv(head), "node": vals[1]}
        keep = head
    elif slug in ('maximum-depth-of-n-ary-tree', 'n-ary-tree-level-order-traversal'):
        call_args = [build_nary(vals[0])]; shown = {"root": vals[0]}
    elif slug == 'populating-next-right-pointers-in-each-node-ii':
        call_args = [build_next_tree(vals[0])]; shown = {"root": vals[0]}
    else:
        if len(vals) < len(params):
            raise ValueError('example has %d lines, needs %d' % (len(vals), len(params)))
        call_args = [convert(pr['type'], v) for pr, v in zip(params, vals)]
        shown = {pr['name']: TR.conv(convert(pr['type'], v)) for pr, v in zip(params, vals)}

    def run(ns, steps, out):
        out['ret'] = getattr(ns['Solution'](), name)(*call_args)
    steps, trunc, out = record(code, ns, run)
    ret = out.get('ret')
    if slug == 'delete-node-in-a-linked-list':
        ret = keep
    return {"method": name, "args": shown, "ret": TR.conv(ret), "steps": steps, "trunc": trunc}


def main():
    data = json.load(open('ext3/newset.json', encoding='utf-8'))
    out, bad = {}, []
    for p in data:
        q = json.load(open('ext3/q/%s.json' % p['slug'], encoding='utf-8'))
        try:
            tr = trace_one(p, q)
            n = len(p['sols'][0]['c'].split('\n'))
            real = [s for s in tr['steps'] if s.get('l', -1) > 0]
            if not real:
                bad.append('%s: 没有记录到任何一行' % p['id']); continue
            if any(s['l'] > n for s in real):
                bad.append('%s: 行号超出代码' % p['id']); continue
            out[p['id']] = tr
        except Exception as e:
            bad.append('%s: %s %s' % (p['id'], type(e).__name__, str(e)[:100]))
    json.dump(out, open('ext3/traces.json', 'w', encoding='utf-8'), ensure_ascii=False)
    trunc = sum(1 for v in out.values() if v['trunc'])
    print('录好 %d / %d 题；步数太多只录前 %d 步的：%d 题；失败 %d' % (len(out), len(data), TR.MAX_STEPS, trunc, len(bad)))
    for b in bad:
        print('  ', b)


if __name__ == '__main__':
    main()
