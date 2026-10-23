# One-off patch: trace design problems (operation sequences) and the Interval-based ones too
t = File.read("trace_runner.py", encoding: "utf-8")
def rep!(t, a, b)
  raise "not found: #{a[0, 60]}" unless t.include?(a)
  t.sub!(a) { b }
end

INTERVAL_CLS = <<~'PY'
class Interval:
    """NeetCode's Meeting Schedule problems take Interval objects."""
    def __init__(self, start, end):
        self.start = start
        self.end = end


PY
rep!(t, "class StepLimit(Exception):", INTERVAL_CLS + "class StepLimit(Exception):")

rep!(t, '        "ListNode": ListNode, "TreeNode": TreeNode, "Node": Node,' + "\n    }\n    compiled",
        '        "ListNode": ListNode, "TreeNode": TreeNode, "Node": Node, "Interval": Interval,' + "\n    }\n    compiled")

rep!(t, "    if \"TreeNode\" in a:",
        "    if \"Interval\" in a and isinstance(value, list):\n" \
        "        return [Interval(x[0], x[1]) for x in value]\n" \
        "    if \"TreeNode\" in a:")

rep!(t, "    if isinstance(v, Node):",
        "    if isinstance(v, Interval):\n" \
        "        return {\"__t\": \"interval\", \"v\": [conv(v.start, depth + 1), conv(v.end, depth + 1)]}\n" \
        "    if isinstance(v, Node):")

# self's attributes matter for the design problems
rep!(t, "def snapshot(frame):\n    out = {}\n    for name, val in frame.f_locals.items():",
        "def snapshot(frame):\n" \
        "    out = {}\n" \
        "    me = frame.f_locals.get(\"self\")\n" \
        "    if me is not None and hasattr(me, \"__dict__\"):\n" \
        "        for i, (k, v) in enumerate(vars(me).items()):\n" \
        "            if i >= 12 or k.startswith(\"_\"):\n" \
        "                continue\n" \
        "            try:\n" \
        "                out[\"self.\" + k] = conv(v)\n" \
        "            except Exception:\n" \
        "                pass\n" \
        "    for name, val in frame.f_locals.items():")

OPS_RUNNER = <<~'PY'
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
            if ops and isinstance(a, list):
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
                    diff[k] = None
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


PY
rep!(t, "def m_params(cls, name):", OPS_RUNNER + "def m_params(cls, name):")

rep!(t, "        if info.get(\"t\") != \"function\":\n" \
        "            out[pid] = {\"err\": \"class-type problem (operation sequence)\"}\n" \
        "            continue\n",
        "        is_class = info.get(\"t\") != \"function\"\n")
rep!(t, "            out[pid] = run_one(pid, py[\"c\"], case_list[0])        # Example 1",
        "            runner = run_class if is_class else run_one\n" \
        "            out[pid] = runner(pid, py[\"c\"], case_list[0])        # Example 1")

File.write("trace_runner.py", t)
puts "patched"
