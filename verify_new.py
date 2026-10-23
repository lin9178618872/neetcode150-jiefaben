"""Run the newly written solutions against their own test cases.

usage: python3.12 verify_new.py newsol_in/batch_3.json      # one batch
       python3.12 verify_new.py                             # everything in newsol/
"""
import json, sys, glob, os, signal, math, re
import itertools, functools, heapq, bisect, string, collections
from collections import deque, defaultdict, Counter, OrderedDict
from typing import List, Dict, Set, Tuple, Optional, Any

SOL_FILE = "<solution>"
MAX_SECONDS = 5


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
    def __init__(self, val=0, left=None, right=None, next=None, neighbors=None, children=None, random=None):
        self.val = val
        self.left = left
        self.right = right
        self.next = next
        self.neighbors = neighbors if neighbors is not None else []
        self.children = children if children is not None else []
        self.random = random


class TimeLimit(Exception):
    pass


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


def dump_list(node):
    out, seen = [], set()
    while node is not None and id(node) not in seen and len(out) < 200:
        seen.add(id(node)); out.append(node.val); node = node.next
    return out


def dump_tree(root):
    if root is None:
        return []
    out, q = [], deque([root])
    while q:
        n = q.popleft()
        if n is None:
            out.append(None); continue
        out.append(n.val); q.append(n.left); q.append(n.right)
    while out and out[-1] is None:
        out.pop()
    return out


def build(v):
    """JSON -> real objects. {"__list": [...]} / {"__tree": [...]} are special."""
    if isinstance(v, dict):
        if "__list" in v:
            return build_list(v["__list"])
        if "__tree" in v:
            return build_tree(v["__tree"])
        return {k: build(x) for k, x in v.items()}
    if isinstance(v, list):
        return [build(x) for x in v]
    return v


def plain(v):
    """Real objects -> JSON-comparable."""
    if isinstance(v, ListNode):
        return dump_list(v)
    if isinstance(v, TreeNode):
        return dump_tree(v)
    if isinstance(v, (list, tuple)):
        return [plain(x) for x in v]
    if isinstance(v, dict):
        return {k: plain(x) for k, x in v.items()}
    if isinstance(v, float) and v == int(v):
        return int(v)
    return v


def want(v):
    if isinstance(v, dict):
        if "__list" in v:
            return v["__list"]
        if "__tree" in v:
            return v["__tree"]
    return v


def norm(v, cmp):
    v = plain(v)
    if cmp == "set":
        try:
            return sorted((json.dumps(sorted(x) if isinstance(x, list) else x, sort_keys=True) for x in v))
        except Exception:
            return sorted(json.dumps(x, sort_keys=True) for x in v)
    return v


NS = {
    "List": List, "Dict": Dict, "Set": Set, "Tuple": Tuple, "Optional": Optional, "Any": Any,
    "deque": deque, "defaultdict": defaultdict, "Counter": Counter, "OrderedDict": OrderedDict,
    "collections": collections, "heapq": heapq, "math": math, "bisect": bisect,
    "itertools": itertools, "functools": functools, "string": string, "re": re,
    "ListNode": ListNode, "TreeNode": TreeNode, "Node": Node,
}


def run_case(sol_json, case):
    ns = dict(NS)
    exec(compile(sol_json["code"], SOL_FILE, "exec"), ns)
    Solution = ns["Solution"]
    obj = Solution()
    mname = sol_json.get("method")
    if not mname or not hasattr(obj, mname):
        cands = [n for n in dir(obj) if not n.startswith("_") and callable(getattr(obj, n))]
        mname = cands[0] if cands else None
    args = {k: build(v) for k, v in (case.get("args") or {}).items()}

    def on_alarm(signum, frame):
        raise TimeLimit()

    signal.signal(signal.SIGALRM, on_alarm)
    signal.setitimer(signal.ITIMER_REAL, MAX_SECONDS)
    try:
        ret = getattr(obj, mname)(**args)
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)

    cmp = case.get("cmp", "exact")
    problems = []
    if "expect" in case:
        got, exp = norm(ret, cmp), norm(want(case["expect"]), cmp)
        if got != exp:
            problems.append("返回值 got=%r want=%r" % (got, exp))
    for k, exp_v in (case.get("expect_args") or {}).items():
        got, exp = norm(args.get(k), cmp), norm(want(exp_v), cmp)
        if got != exp:
            problems.append("参数 %s got=%r want=%r" % (k, got, exp))
    for k, exp_v in (case.get("expect_args_prefix") or {}).items():
        n = ret if isinstance(ret, int) else len(want(exp_v))
        got = sorted(plain(args.get(k))[:n])
        exp = sorted(want(exp_v))
        if got != exp:
            problems.append("参数前缀 %s[:%s] got=%r want=%r" % (k, n, got, exp))
    return problems


def main():
    if len(sys.argv) > 1:
        rows = json.load(open(sys.argv[1], encoding="utf-8"))
        slugs = [r["slug"] for r in rows]
    else:
        slugs = sorted(os.path.basename(f)[:-5] for f in glob.glob("newsol/*.json"))
    ok, bad, missing = 0, [], []
    for slug in slugs:
        f = "newsol/%s.json" % slug
        if not os.path.exists(f):
            missing.append(slug); continue
        try:
            sj = json.load(open(f, encoding="utf-8"))
        except Exception as e:
            bad.append("%s: JSON 有问题 %s" % (slug, e)); continue
        if not sj.get("tests"):
            bad.append("%s: 没有测试用例" % slug); continue
        # every non-blank line needs an explanation
        lines = sj.get("lines") or {}
        need = [str(i + 1) for i, l in enumerate(sj.get("code", "").split("\n")) if l.strip()]
        miss = [n for n in need if not str(lines.get(n, "")).strip()]
        if miss:
            bad.append("%s: 第 %s 行缺解释" % (slug, ",".join(miss[:6])))
            continue
        fails = []
        for i, case in enumerate(sj["tests"]):
            try:
                fails += ["用例%d %s" % (i + 1, p) for p in run_case(sj, case)]
            except TimeLimit:
                fails.append("用例%d 超时" % (i + 1))
            except Exception as e:
                fails.append("用例%d 报错 %s: %s" % (i + 1, type(e).__name__, str(e)[:160]))
        if fails:
            bad.append("%s: %s" % (slug, "; ".join(fails[:4])))
        else:
            ok += 1
    print("通过 %d / %d" % (ok, len(slugs)))
    for m in missing:
        print("  缺文件 %s" % m)
    for b in bad:
        print("  失败 %s" % b)
    return 1 if (bad or missing) else 0


if __name__ == "__main__":
    sys.exit(main())
