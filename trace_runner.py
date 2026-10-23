"""Run each NeetCode Python solution on its Example 1 input and record a step-by-step trace.

Output (JSON on stdout): {id: {"args":…, "ret":…, "steps":[{"l":line,"d":{var:value}}], "trunc":bool} | {"err":"…"}}
Each step records only the variables that CHANGED, so the page can replay it cheaply.
"""
import ast, json, re, sys, signal, itertools, functools, math, heapq, bisect, string, collections
from collections import deque, defaultdict, Counter, OrderedDict
from typing import List, Dict, Set, Tuple, Optional, Any

MAX_STEPS = 260
MAX_SECONDS = 5
SOL_FILE = "<solution>"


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
    """Covers both Clone Graph (val, neighbors) and Copy List with Random Pointer (val, next, random)."""
    def __init__(self, val=0, neighbors=None, next=None, random=None):
        self.val = val
        self.neighbors = neighbors if neighbors is not None else []
        self.next = next
        self.random = random


class Interval:
    """NeetCode's Meeting Schedule problems take Interval objects."""
    def __init__(self, start, end):
        self.start = start
        self.end = end


class StepLimit(Exception):
    pass


class TimeLimit(Exception):
    pass


# ---------- building inputs ----------

def parse_value(raw):
    raw = raw.strip()
    if re.fullmatch(r"[01]{32}", raw):          # reverse-bits passes a 32-bit binary string
        return int(raw, 2)
    fixed = re.sub(r"\bnull\b", "None", raw)
    fixed = re.sub(r"\btrue\b", "True", fixed)
    fixed = re.sub(r"\bfalse\b", "False", fixed)
    try:
        return ast.literal_eval(fixed)
    except Exception:
        return raw.strip('"')


def parse_case(case):
    """'nums=[3,4]\ntarget=7' -> {'nums': [3,4], 'target': 7}"""
    out = {}
    for line in case.split("\n"):
        line = line.strip()
        if not line or "=" not in line:
            continue
        name, _, value = line.partition("=")
        name = name.strip()
        if not name.isidentifier():
            continue
        out[name] = parse_value(value)
    return out


def build_list(vals):
    head = None
    for v in reversed(vals or []):
        head = ListNode(v, head)
    return head


def build_tree(vals):
    if not vals:
        return None
    root = TreeNode(vals[0])
    q = deque([root])
    i = 1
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
    if not root:
        return None
    q = deque([root])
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
        idx = pairs[i][1]
        n.random = nodes[idx] if idx is not None else None
    return nodes[0]


def adapt(pid, name, ann, value, kwargs):
    """Turn a JSON-ish example value into the object the solution expects."""
    a = ann or ""
    if pid == "linked-list-cycle-detection" and name == "head":
        head = build_list(value)
        idx = kwargs.get("index", -1)
        if idx is not None and idx >= 0 and head:
            tail = head
            while tail.next:
                tail = tail.next
            node, i = head, 0
            while i < idx and node:
                node = node.next; i += 1
            tail.next = node
        return head
    if pid == "clone-graph":
        return build_graph(value)
    if pid == "copy-linked-list-with-random-pointer":
        return build_random_list(value)
    if "ListNode" in a and isinstance(value, list):
        if a.count("List[") and value and isinstance(value[0], list):   # merge k sorted lists
            return [build_list(v) for v in value]
        return build_list(value)
    if not a:                                   # no type hint: fall back to the parameter name
        ln = name.lower()
        if ln in ("root", "subroot") and isinstance(value, list):
            return build_tree(value)
        if ln in ("p", "q") and isinstance(value, list):
            return build_tree(value)
        if ln in ("head", "list1", "list2", "l1", "l2") and isinstance(value, list):
            return build_list(value)
        if pid.startswith("meeting-schedule") and ln == "intervals" and isinstance(value, list):
            return [Interval(x[0], x[1]) for x in value]
    if "Interval" in a and isinstance(value, list):
        return [Interval(x[0], x[1]) for x in value]
    if "TreeNode" in a:
        if isinstance(value, list):
            return build_tree(value)
        return value            # resolved against the tree after root is built
    return value


# ---------- serializing state ----------

def conv(v, depth=0):
    if v is None or isinstance(v, bool) or isinstance(v, int):
        return v
    if isinstance(v, float):
        return v if math.isfinite(v) else str(v)
    if isinstance(v, str):
        return v if len(v) <= 120 else v[:120] + "…"
    if depth > 3:
        return "…"
    if isinstance(v, ListNode):
        vals, seen, n = [], set(), v
        while n is not None and len(vals) < 40 and id(n) not in seen:
            seen.add(id(n)); vals.append(conv(n.val, depth + 1)); n = n.next
        return {"__t": "llist", "v": vals, "cyc": n is not None}
    if isinstance(v, TreeNode):
        out, q, count = [], deque([v]), 0
        while q and count < 63:
            n = q.popleft(); count += 1
            if n is None:
                out.append(None); continue
            out.append(conv(n.val, depth + 1))
            q.append(n.left); q.append(n.right)
        while out and out[-1] is None:
            out.pop()
        return {"__t": "tree", "v": out}
    if isinstance(v, Interval):
        return {"__t": "interval", "v": [conv(v.start, depth + 1), conv(v.end, depth + 1)]}
    if isinstance(v, Node):
        return {"__t": "node", "v": conv(v.val, depth + 1)}
    if isinstance(v, (list, tuple)):
        items = [conv(x, depth + 1) for x in list(v)[:60]]
        return {"__t": "tuple", "v": items} if isinstance(v, tuple) else items
    if isinstance(v, deque):
        return {"__t": "deque", "v": [conv(x, depth + 1) for x in list(v)[:60]]}
    if isinstance(v, (set, frozenset)):
        try:
            items = sorted(v, key=lambda x: (str(type(x)), x))
        except Exception:
            items = list(v)
        return {"__t": "set", "v": [conv(x, depth + 1) for x in items[:60]]}
    if isinstance(v, dict):
        # a dict keyed by nodes (a parent map, old → copy): the key reads 「节点 5」, not Python's <… object at 0x…>, and a node
        # as its value is that node alone, not the whole tree or list hanging from it
        nodes = (ListNode, TreeNode, Node)
        by_node = any(isinstance(k, nodes) for k in list(v)[:40])
        out = {}
        for i, (k, val) in enumerate(v.items()):
            if i >= 40:
                break
            key = "节点 %s" % conv(k.val, depth + 1) if isinstance(k, nodes) else str(k)
            out[key] = {"__t": "node", "v": conv(val.val, depth + 1)} if by_node and isinstance(val, nodes) else conv(val, depth + 1)
        return {"__t": "dict", "v": out}
    if isinstance(v, (bytes, bytearray)):
        return str(v)[:120]
    return {"__t": "obj", "v": type(v).__name__}


def snapshot(frame):
    out = {}
    me = frame.f_locals.get("self")
    if me is not None and hasattr(me, "__dict__"):
        for i, (k, v) in enumerate(vars(me).items()):
            if i >= 12 or k.startswith("_"):
                continue
            try:
                out["self." + k] = conv(v)
            except Exception:
                pass
    for name, val in frame.f_locals.items():
        if name == "self" or name.startswith("__"):
            continue
        if callable(val) and not isinstance(val, (list, dict, set)):
            continue
        try:
            out[name] = conv(val)
        except Exception:
            out[name] = {"__t": "obj", "v": "?"}
    return out


# ---------- tracing one solution ----------

def run_one(pid, code, case, method_hint=None):
    ns = {
        "List": List, "Dict": Dict, "Set": Set, "Tuple": Tuple, "Optional": Optional, "Any": Any,
        "deque": deque, "defaultdict": defaultdict, "Counter": Counter, "OrderedDict": OrderedDict,
        "collections": collections, "heapq": heapq, "math": math, "bisect": bisect,
        "itertools": itertools, "functools": functools, "string": string,
        "ListNode": ListNode, "TreeNode": TreeNode, "Node": Node, "Interval": Interval,
    }
    compiled = compile(code, SOL_FILE, "exec")
    exec(compiled, ns)
    Solution = ns.get("Solution")
    if Solution is None:
        raise RuntimeError("no Solution class")
    methods = [n for n, f in vars(Solution).items() if callable(f) and not n.startswith("_")]
    kwargs_raw = parse_case(case)
    if method_hint and method_hint in methods:
        mname = method_hint
    elif len(methods) == 1:
        mname = methods[0]
    else:
        scored = sorted(methods, key=lambda m: -len(set(m_params(Solution, m)) & set(kwargs_raw)))
        mname = scored[0]
    params = m_params(Solution, mname)
    anns = m_anns(Solution, mname)

    values = list(kwargs_raw.values())
    call_kwargs = {}
    for i, p in enumerate(params):
        if p in kwargs_raw:
            raw = kwargs_raw[p]
        elif i < len(values):
            raw = values[i]
        else:
            continue
        call_kwargs[p] = adapt(pid, p, anns.get(p, ""), raw, kwargs_raw)
    # TreeNode params given as a plain value (p=3) name a node inside the tree
    root = call_kwargs.get("root")
    for p, v in list(call_kwargs.items()):
        want_node = "TreeNode" in (anns.get(p) or "") or (not anns.get(p) and p.lower() in ("p", "q"))
        if want_node and not isinstance(v, TreeNode) and root is not None:
            call_kwargs[p] = find_node(root, v)

    args_before = {k: conv(v) for k, v in call_kwargs.items()}
    steps, prev, extra = [], {}, {"trunc": False}

    def tracer(frame, event, arg):
        if frame.f_code.co_filename != SOL_FILE:
            return None
        if event == "line":
            if len(steps) >= MAX_STEPS:
                extra["trunc"] = True
                raise StepLimit()
            snap = snapshot(frame)
            diff = {k: v for k, v in snap.items() if k not in prev or prev[k] != v}
            for k in prev:
                if k not in snap:
                    diff[k] = {"__del": True}
            if diff or not steps:
                steps.append({"l": frame.f_lineno, "d": diff})
            else:
                steps.append({"l": frame.f_lineno, "d": {}})
            prev.clear(); prev.update(snap)
        return tracer

    def on_alarm(signum, frame):
        raise TimeLimit()

    sol = Solution()
    ret = None
    signal.signal(signal.SIGALRM, on_alarm)
    signal.setitimer(signal.ITIMER_REAL, MAX_SECONDS)
    sys.settrace(tracer)
    try:
        ret = getattr(sol, mname)(**call_kwargs)
    except StepLimit:
        pass
    except TimeLimit:
        extra["trunc"] = True
    finally:
        sys.settrace(None)
        signal.setitimer(signal.ITIMER_REAL, 0)
    return {
        "method": mname,
        "args": args_before,
        "ret": conv(ret),
        "steps": steps,
        "trunc": extra["trunc"],
    }


def parse_ops(case, methods):
    """['LRUCache', [2], 'put', [1, 10], ...] — or a names line plus an args line."""
    lines = [l for l in case.split("\n") if l.strip()]
    if len(lines) == 2 and lines[0].strip().startswith("[") and lines[1].strip().startswith("["):
        names, args = parse_value(lines[0]), parse_value(lines[1])
        return [(names[i], list(args[i]) if i < len(args) and isinstance(args[i], list) else [])
                for i in range(len(names))]
    arr = parse_value(case)
    if not isinstance(arr, list):
        return []
    ops, i = [], 0
    while i < len(arr):
        name = arr[i]
        i += 1
        if not isinstance(name, str):
            continue
        args = []
        while i < len(arr) and not (isinstance(arr[i], str) and arr[i] in methods):
            a = arr[i]
            i += 1
            if isinstance(a, list):
                args.extend(a)
            else:
                args.append(a)
        args = [int(x) if isinstance(x, str) and re.fullmatch(r"-?\d+", x) else x for x in args]
        ops.append((name, args))
    return ops


def run_class(pid, code, case):
    ns = {
        "List": List, "Dict": Dict, "Set": Set, "Tuple": Tuple, "Optional": Optional, "Any": Any,
        "deque": deque, "defaultdict": defaultdict, "Counter": Counter, "OrderedDict": OrderedDict,
        "collections": collections, "heapq": heapq, "math": math, "bisect": bisect,
        "itertools": itertools, "functools": functools, "string": string,
        "ListNode": ListNode, "TreeNode": TreeNode, "Node": Node, "Interval": Interval,
    }
    exec(compile(code, SOL_FILE, "exec"), ns)
    steps, prev, extra = [], {}, {"trunc": False}

    def tracer(frame, event, arg):
        if frame.f_code.co_filename != SOL_FILE:
            return None
        if event == "line":
            if len(steps) >= MAX_STEPS:
                extra["trunc"] = True
                raise StepLimit()
            snap = snapshot(frame)
            diff = {k: v for k, v in snap.items() if k not in prev or prev[k] != v}
            for k in prev:
                if k not in snap:
                    diff[k] = {"__del": True}
            steps.append({"l": frame.f_lineno, "d": diff})
            prev.clear()
            prev.update(snap)
        return tracer

    def on_alarm(signum, frame):
        raise TimeLimit()

    first = case.strip().split("\n")[0]
    ops_ret = []
    signal.signal(signal.SIGALRM, on_alarm)
    signal.setitimer(signal.ITIMER_REAL, MAX_SECONDS)
    sys.settrace(tracer)
    try:
        if not first.startswith("["):
            # Codec / encode-decode style: build the input, then run the round trip.
            kwargs = parse_case(case)
            cls = None
            for n, c in ns.items():
                if isinstance(c, type) and (hasattr(c, "serialize") or hasattr(c, "encode")):
                    cls = c
                    break
            cls = cls or ns.get("Solution")
            obj = cls()
            if hasattr(obj, "serialize"):
                root = build_tree(kwargs.get("root") or [])
                steps.append({"l": -1, "op": "serialize(root)"})
                s = obj.serialize(root)
                ops_ret.append(["serialize", conv(s)])
                steps.append({"l": -1, "op": "deserialize(...)"})
                ops_ret.append(["deserialize", conv(obj.deserialize(s))])
            else:
                strs = kwargs.get("strs") or []
                steps.append({"l": -1, "op": "encode(strs)"})
                enc = obj.encode(strs)
                ops_ret.append(["encode", conv(enc)])
                steps.append({"l": -1, "op": "decode(...)"})
                ops_ret.append(["decode", conv(obj.decode(enc))])
        else:
            head = parse_value(first)
            cname = head[0] if isinstance(head, list) and head and isinstance(head[0], str) else "Solution"
            cls = ns.get(cname) or ns.get("Solution")
            methods = set(n for n in dir(cls) if not n.startswith("_"))
            obj = None
            for name, args in parse_ops(case, methods):
                label = name + "(" + ", ".join(repr(a) for a in args) + ")"
                if obj is None and name == cname:
                    steps.append({"l": -1, "op": label})
                    obj = cls(*args)
                    continue
                if obj is None:
                    obj = cls()
                if not hasattr(obj, name):
                    continue
                steps.append({"l": -1, "op": label})
                ops_ret.append([name, conv(getattr(obj, name)(*args))])
    except StepLimit:
        pass
    except TimeLimit:
        extra["trunc"] = True
    finally:
        sys.settrace(None)
        signal.setitimer(signal.ITIMER_REAL, 0)
    return {"method": "operations", "args": {}, "ret": {"__t": "ops", "v": ops_ret},
            "steps": steps, "trunc": extra["trunc"], "ops": True}


def m_params(cls, name):
    import inspect
    try:
        return [p for p in inspect.signature(getattr(cls, name)).parameters if p != "self"]
    except Exception:
        return []


def m_anns(cls, name):
    import inspect
    out = {}
    try:
        sig = inspect.signature(getattr(cls, name))
        for p, par in sig.parameters.items():
            if p == "self":
                continue
            out[p] = "" if par.annotation is inspect._empty else str(par.annotation)
    except Exception:
        pass
    return out


def main():
    data = json.load(open("data_sorted.json", encoding="utf-8"))
    cases = json.load(open("cases.json", encoding="utf-8"))
    only = sys.argv[1:] or None
    out = {}
    for p in data:
        pid = p["id"]
        if only and pid not in only:
            continue
        pys = [s for s in p["sols"] if s["l"] == "py"]
        py = max(pys, key=lambda s: (s["d2"], s["d"])) if pys else None   # the most recent Python solution
        info = cases.get(pid) or {}
        if not py:
            out[pid] = {"err": "no python solution"}
            continue
        is_class = info.get("t") != "function"
        case_list = info.get("c") or []
        if not case_list:
            out[pid] = {"err": "no example input"}
            continue
        try:
            runner = run_class if is_class else run_one
            out[pid] = runner(pid, py["c"], case_list[0])        # Example 1
        except Exception as e:
            out[pid] = {"err": "%s: %s" % (type(e).__name__, str(e)[:200])}
    json.dump(out, open("traces.json", "w", encoding="utf-8"), ensure_ascii=False)
    ok = [k for k, v in out.items() if "steps" in v]
    bad = {k: v["err"] for k, v in out.items() if "err" in v}
    print("traced %d, failed %d" % (len(ok), len(bad)))
    for k, v in bad.items():
        print("  FAIL %s: %s" % (k, v))


if __name__ == "__main__":
    main()
