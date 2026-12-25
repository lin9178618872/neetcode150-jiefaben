"""Build the study cards for the original Python solutions shipped with the site."""

import ast
import collections
import copy
import hashlib
import json
from pathlib import Path
import re
import subprocess
import textwrap

ROOT = Path(__file__).resolve().parents[1]
NOTES = {
    "conditional": ("把二选一写开", "先判断条件。成立时只算上面那支，否则只算下面那支。"),
    "short_circuit": ("一个条件一个条件看", "先检查第一个条件。遇到可以决定结果的值就停，后面的表达式不会执行。"),
    "combined_if": ("拆开多道门", "第一道门通过了才检查下一道门。判断顺序和原来一样。"),
    "comprehension": ("用循环一项项装进去", "先准备空容器。按原顺序找每一项，过了条件才加进去。"),
    "key": ("给排序规则起个名字", "排序还是按同一个值排。把小规则单独写出来，就能先读规则，再看排序。"),
    "unpack": ("先存好，再挨个写回", "先把右边所有值都取到手，再依次填给左边。交换时，这样不会提前盖掉旧值。"),
    "index": ("把位置和取值分两步", "先算要去哪个格子，再去拿那个格子的值。"),
    "operations": ("把一串运算拆成几步", "先给中间算出的值起个名字，再用它算下一步。这里沿用原来的取整和运算顺序。"),
    "nested_call": ("先做里面，再做外面", "先把里面的一步做完，把结果交给外层。原来写在一起的动作，现在可以一件件看。"),
    "walk": ("把走法拆成入口和脚步", "先把停止条件或走法写在单独一行，再做这一次的动作。"),
    "chain": ("顺着箭头一节节走", "先拿到中间那一节，再从它继续取值。"),
    "comparison": ("先算，再比较", "先准备左右两边的值，再检查条件。"),
    "set_short": ("把去重交给集合", "集合每个值只留一份。这个短写法会先读完整排。原来遇到重复就能提前停。"),
    "link_name": ("给改箭头之前存下的值起名字", "先保存原来指向的节点，再改箭头。这样继续往前走时，能拿到正确的下一节。"),
    "plain_value": ("写出原来藏在函数里的值", "这两种写法取的是同一个值。可以选自己更容易认出来的那种。"),
    "set_pick": ("用集合挑想留下的值", "这里直接用集合去重或找共同元素。答案按题意可以用任意顺序。"),
    "count_loop": ("用一行数满足条件的项", "条件通过就贡献 1。sum 会把贡献的这些 1 加起来。"),
    "reverse_words": ("先按反方向读，再拼回去", "空白位置交给 split 处理，再把反过来读的词用一个空格接起来。"),
    "new_branch": ("先处理特例，再看常见情况", "把单独处理的情况提到前面，用 continue 直接进入下一轮。"),
    "range_list": ("把一段编号装进列表", "range 包含起点，遇到结束值就停。list 把这一段编号一次收进列表。"),
    "split_out": ("按隔片拆开，再丢掉空条", "同一张纸条剪出的片段保持原来的顺序，空片段跳过。"),
    "separate": ("给两次计算各起个名字", "分别把左边和右边算完，最后只看它们的结果怎么比较。"),
    "steps": ("先数有几步", "先算这段需要走多少步，再循环那么多次。"),
    "membership": ("把创建空容器改成清空原容器", "这段代码只有自己在用这个容器。清空以后可以继续装下一段的内容。"),
    "max_pick": ("直接留下较大的记录", "这一轮如果更大就更新，否则原来较大的数不变。"),
    "numeric_split": ("同一次除法拿商和余数", "divmod 给出整除结果和余数。左边是下一轮的数，右边是刚拆下来的这一位。"),
    "bit": ("给按位运算起个名字", "每个二进制位置分别算。异或对同一位的两个值比较，一样是 0，不一样是 1。"),
}

AST = ast
def names(node):
    return {part.id for part in AST.walk(node) if isinstance(part, AST.Name)}

def dump(node):
    return AST.unparse(node)

class Names:
    def __init__(self, source):
        self.used = set(re.findall(r"\b\w+\b", source))
    def fresh(self, name):
        candidate = name
        while candidate in self.used:
            candidate += "_"
        self.used.add(candidate)
        return candidate

def output(node):
    if isinstance(node, AST.Return) and node.value is not None:
        return node.value, "return "
    if isinstance(node, AST.Assign) and len(node.targets) == 1:
        return node.value, dump(node.targets[0]) + " = "
    return None, None

def indent(code):
    return textwrap.indent(code, "    ")

def conditionals(node, value, target, words):
    if isinstance(value, AST.IfExp):
        return "conditional", f"if {dump(value.test)}:\n{indent(target + dump(value.body))}\nelse:\n{indent(target + dump(value.orelse))}"
    if isinstance(value, AST.BoolOp):
        temp = words.fresh("step_value")
        tail = ""
        guard = temp if isinstance(value.op, AST.And) else f"not {temp}"
        for part in reversed(value.values[1:]):
            tail = f"if {guard}:\n    {temp} = {dump(part)}" + ("\n" + indent(tail) if tail else "")
        return "short_circuit", f"{temp} = {dump(value.values[0])}\n{tail}\n{target}{temp}"
    if isinstance(node, AST.If) and not node.orelse and isinstance(node.test, AST.BoolOp) and isinstance(node.test.op, AST.And):
        body = "\n".join(map(dump, node.body))
        if len(body.splitlines()) > 8:
            return None
        for test in reversed(node.test.values):
            body = f"if {dump(test)}:\n{indent(body)}"
        return "combined_if", body
    return None

class RenameLoads(ast.NodeTransformer):
    def __init__(self, bindings):
        self.bindings = bindings
    def visit_Name(self, node):
        return AST.copy_location(AST.Name(self.bindings.get(node.id, node.id), node.ctx), node)

def comprehension(value, target, words):
    if not isinstance(value, (AST.ListComp, AST.SetComp, AST.DictComp)):
        return None
    if any(isinstance(part, (AST.NamedExpr, AST.Lambda, AST.Await, AST.Yield, AST.GeneratorExp)) for part in ast.walk(value)):
        return None
    generators = value.generators
    if len(generators) != 1 or generators[0].is_async:
        return None
    loop = generators[0]
    if not isinstance(loop.target, (AST.Name, AST.Tuple, AST.List)) or any(
        not isinstance(part, (AST.Name, AST.Tuple, AST.List, AST.Store)) for part in AST.walk(loop.target)
    ):
        return None
    if any(isinstance(part, (AST.ListComp, AST.SetComp, AST.DictComp)) and part is not value for part in AST.walk(value)):
        return None
    temp = words.fresh("items_so_far")
    bindings = {name: words.fresh("item_" + name) for name in sorted(names(loop.target))}
    transform = RenameLoads(bindings)
    render = lambda node: dump(transform.visit(copy.deepcopy(node)))
    if isinstance(value, AST.DictComp):
        init = "{}"
        key = words.fresh("item_key")
        add = f"{key} = {render(value.key)}\n{temp}[{key}] = {render(value.value)}"
    else:
        init, method = ("[]", "append") if isinstance(value, AST.ListComp) else ("set()", "add")
        if init == "set()" and "set" in words.used:
            return None
        add = f"{temp}.{method}({render(value.elt)})"
    for test in reversed(loop.ifs):
        add = f"if {render(test)}:\n{indent(add)}"
    return "comprehension", f"{temp} = {init}\nfor {render(loop.target)} in {dump(loop.iter)}:\n{indent(add)}\n{target}{temp}"

def lambda_key(statement, value, words):
    if not isinstance(value, AST.Call):
        return None
    for keyword in value.keywords:
        if keyword.arg != "key" or not isinstance(keyword.value, AST.Lambda):
            continue
        rule = keyword.value
        args = rule.args
        if args.defaults or args.kw_defaults or args.vararg or args.kwarg:
            continue
        name = words.fresh("sort_key")
        call = copy.deepcopy(statement)
        actual = call.value
        next(kw for kw in actual.keywords if kw.arg == "key").value = AST.Name(name, AST.Load())
        return "key", f"def {name}({dump(args)}):\n    return {dump(rule.body)}\n{dump(call)}"
    return None

def unpack(node, words):
    if not isinstance(node, AST.Assign) or len(node.targets) != 1:
        return None
    target, value = node.targets[0], node.value
    if not isinstance(target, (AST.Tuple, AST.List)) or not isinstance(value, (AST.Tuple, AST.List)):
        return None
    if len(target.elts) != len(value.elts) or len(value.elts) < 2 or any(
        isinstance(part, AST.Starred) for part in [*target.elts, *value.elts]
    ):
        return None
    if not all(isinstance(part, (AST.Name, AST.Subscript, AST.Attribute)) for part in target.elts):
        return None
    labels = [words.fresh("next_" + part.id if isinstance(part, AST.Name) else "next_value") for part in target.elts]
    return "unpack", "\n".join([*(f"{label} = {dump(part)}" for label, part in zip(labels, value.elts)),
                                 *(f"{dump(part)} = {label}" for label, part in zip(labels, target.elts))])

def has_steps(node):
    return isinstance(node, (AST.BinOp, AST.UnaryOp, AST.Call, AST.Subscript, AST.Attribute, AST.Compare, AST.IfExp))

def staged(value, target, words):
    if isinstance(value, AST.Attribute) and isinstance(value.value, (AST.Attribute, AST.Subscript)):
        name = words.fresh("current_item")
        return "chain", f"{name} = {dump(value.value)}\n{target}{name}.{value.attr}"
    if isinstance(value, AST.BinOp) and isinstance(value.op, AST.BitXor) and not any(has_steps(p) for p in (value.left, value.right)):
        name = words.fresh("combined_bits")
        return "bit", f"{name} = {dump(value)}\n{target}{name}"
    if isinstance(value, AST.Subscript) and not isinstance(value.slice, AST.Slice) and has_steps(value.slice):
        base, at = words.fresh("source_items"), words.fresh("position")
        return "index", f"{base} = {dump(value.value)}\n{at} = {dump(value.slice)}\n{target}{base}[{at}]"
    if isinstance(value, AST.BinOp) and any(has_steps(part) for part in (value.left, value.right)):
        left, right = words.fresh("left_value"), words.fresh("right_value")
        expression = AST.BinOp(AST.Name(left, AST.Load()), value.op, AST.Name(right, AST.Load()))
        return "operations", f"{left} = {dump(value.left)}\n{right} = {dump(value.right)}\n{target}{dump(expression)}"
    if isinstance(value, AST.UnaryOp) and isinstance(value.operand, AST.Call):
        name = words.fresh("taken_value")
        expr = AST.UnaryOp(value.op, AST.Name(name, AST.Load()))
        return "nested_call", f"{name} = {dump(value.operand)}\n{target}{dump(expr)}"
    if isinstance(value, AST.Call) and isinstance(value.func, AST.Attribute) and isinstance(value.func.value, (AST.Call, AST.Subscript)):
        receiver = words.fresh("current_item")
        actual = copy.deepcopy(value)
        actual.func.value = AST.Name(receiver, AST.Load())
        return "nested_call", f"{receiver} = {dump(value.func.value)}\n{target}{dump(actual)}"
    if isinstance(value, AST.Call) and not value.keywords and value.args and not any(isinstance(n, AST.Starred) for n in value.args):
        if len(value.args) <= 3 and any(has_steps(n) for n in value.args):
            fn = words.fresh("action")
            args = [(words.fresh("input_value"), node) for node in value.args]
            # Save the callable first so method lookup stays in its original place.
            return "nested_call", "\n".join([f"{fn} = {dump(value.func)}", *(f"{key} = {dump(node)}" for key, node in args),
                target + fn + "(" + ", ".join(key for key, _ in args) + ")"])
    return None

def control(node, words):
    if isinstance(node, AST.If):
        test = node.test
        body = "\n".join(map(dump, node.body))
        rest = "\n".join(map(dump, node.orelse))
        if len((body + rest).splitlines()) > 11:
            return None
        tail = ("\nelse:\n" + indent(rest)) if rest else ""
        if isinstance(test, AST.BoolOp):
            temp = words.fresh("condition")
            # Store actual truth values, so each operand is tested at most once.
            steps = [f"if {dump(test.values[0])}:\n    {temp} = True\nelse:\n    {temp} = False"]
            for part in test.values[1:]:
                keep = temp if isinstance(test.op, AST.And) else "not " + temp
                steps.append(f"if {keep}:\n    if {dump(part)}:\n        {temp} = True\n    else:\n        {temp} = False")
            return "short_circuit", "\n".join(steps) + f"\nif {temp}:\n{indent(body)}" + tail
        if isinstance(test, AST.Compare) and len(test.ops) == 1 and any(has_steps(n) for n in (test.left, test.comparators[0])):
            lhs, rhs = words.fresh("left_value"), words.fresh("right_value")
            compare = AST.Compare(AST.Name(lhs, AST.Load()), test.ops, [AST.Name(rhs, AST.Load())])
            return "comparison", f"{lhs} = {dump(test.left)}\n{rhs} = {dump(test.comparators[0])}\nif {dump(compare)}:\n{indent(body)}" + tail
    if isinstance(node, AST.While) and not node.orelse and isinstance(node.test, AST.BoolOp):
        body = "\n".join(map(dump, node.body))
        if len(body.splitlines()) > 12:
            return None
        if isinstance(node.test.op, AST.And):
            guards = "\n".join(f"if not ({dump(test)}):\n    break" for test in node.test.values)
            return "walk", "while True:\n" + indent(guards + "\n" + body)
    if isinstance(node, AST.While) and not node.orelse and isinstance(node.test, AST.Compare) and len(node.test.ops) == 1:
        test = node.test
        body = "\n".join(map(dump, node.body))
        if len(body.splitlines()) <= 10 and any(has_steps(n) for n in (test.left, test.comparators[0])):
            lhs, rhs = words.fresh("left_value"), words.fresh("right_value")
            compare = AST.Compare(AST.Name(lhs, AST.Load()), test.ops, [AST.Name(rhs, AST.Load())])
            guard = f"{lhs} = {dump(test.left)}\n{rhs} = {dump(test.comparators[0])}\nif not ({dump(compare)}):\n    break"
            return "walk", "while True:\n" + indent(guard + "\n" + body)
    if isinstance(node, AST.For) and not node.orelse and len(node.body) == 1:
        check = node.body[0]
        if isinstance(check, AST.If) and not check.orelse:
            body = "\n".join(map(dump, check.body))
            if 2 <= len(body.splitlines()) <= 9:
                guard = f"if not ({dump(check.test)}):\n    continue"
                return "walk", f"for {dump(node.target)} in {dump(node.iter)}:\n{indent(guard + chr(10) + body)}"
    if isinstance(node, AST.For) and not node.orelse and isinstance(node.iter, AST.Call):
        call = node.iter
        body = "\n".join(map(dump, node.body))
        if len(body.splitlines()) > 10 or call.keywords:
            return None
        if isinstance(call.func, AST.Name) and call.func.id == "enumerate" and isinstance(node.target, AST.Tuple) and len(node.target.elts) == 2:
            if not all(isinstance(value, AST.Name) for value in node.target.elts):
                return None
            pair = words.fresh("indexed_item")
            index, item = map(dump, node.target.elts)
            return "walk", f"for {pair} in {dump(call)}:\n    {index} = {pair}[0]\n    {item} = {pair}[1]\n" + indent(body)
        if dump(call.func) == "range" and len(call.args) == 1 and isinstance(call.args[0], AST.Call) and dump(call.args[0].func) == "len":
            limit = words.fresh("stop_at")
            return "walk", f"{limit} = {dump(call.args[0])}\nfor {dump(node.target)} in range({limit}):\n" + indent(body)
    if isinstance(node, AST.AugAssign) and isinstance(node.target, AST.Name) and has_steps(node.value) and not any(
        isinstance(part, (AST.Call, AST.NamedExpr, AST.Yield, AST.Await)) for part in AST.walk(node.value)
    ):
        change = words.fresh("change")
        update = AST.AugAssign(node.target, node.op, AST.Name(change, AST.Load()))
        return "operations", f"{change} = {dump(node.value)}\n{dump(update)}"
    return None

def snippet(node, words):
    value, target = output(node)
    converted = conditionals(node, value, target, words) or unpack(node, words) or control(node, words)
    if converted:
        return converted
    if isinstance(node, AST.Expr):
        return lambda_key(node, node.value, words) or staged(node.value, "", words)
    if value is None:
        return None
    return comprehension(value, target, words) or lambda_key(node, value, words) or staged(value, target, words)

# Each entry is matched against the exact original block before offering the alternative.
MANUAL = {
    "duplicate-integer": ("set_short", "seen=set()\nfor num in nums:\n    if num in seen:\n        return True\n\n    seen.add(num)\n\nreturn False", "return len(set(nums)) < len(nums)"),
    "string-encode-and-decode": ("plain_value", "separator = chr(1)", "separator = '\\x01'"),
    "reverse-a-linked-list": ("link_name", "temp = curr.next\ncurr.next = prev\nprev = curr\ncurr = temp", "next_node = curr.next\ncurr.next = prev\nprev = curr\ncurr = next_node"),
    "carl-intersection-of-two-arrays": ("set_pick", "seen = set(nums1)\nres = set()\nfor n in nums2:\n    if n in seen:\n        res.add(n)\nreturn list(res)", "common = set(nums1).intersection(nums2)\nreturn list(common)"),
    "carl-reverse-words-in-a-string": ("reverse_words", "words = s.split()\nwords.reverse()\nreturn ' '.join(words)", "words = s.split()\nreturn ' '.join(reversed(words))"),
    "carl-split-a-string-in-balanced-strings": ("conditional", "if ch == 'R':\n    balance += 1\nelse:\n    balance -= 1", "change = 1 if ch == 'R' else -1\nbalance += change"),
    "ext-make-array-zero-by-subtracting-equal-amounts": ("set_pick", "different = set()\nfor num in nums:\n    if num > 0:\n        different.add(num)\nreturn len(different)", "positive_numbers = {num for num in nums if num > 0}\nreturn len(positive_numbers)"),
    "ext-find-the-difference-of-two-arrays": ("set_pick", "only1 = []\nfor x in set1:\n    if x not in set2:\n        only1.append(x)", "only1 = list(set1 - set2)"),
    "ext-faulty-keyboard": ("new_branch", "if ch == 'i':\n    screen.reverse()\nelse:\n    screen.append(ch)", "if ch == 'i':\n    screen.reverse()\n    continue\nscreen.append(ch)"),
    "ext-removing-stars-from-a-string": ("new_branch", "if ch == '*':\n    stack.pop()\nelse:\n    stack.append(ch)", "if ch == '*':\n    stack.pop()\n    continue\nstack.append(ch)"),
    "ext-minimize-string-length": ("set_pick", "different = set(s)\nreturn len(different)", "return len(set(s))"),
    "ext-find-target-indices-after-sorting-array": ("range_list", "answer = []\nfor i in range(smaller, smaller + same):\n    answer.append(i)\nreturn answer", "return list(range(smaller, smaller + same))"),
    "ext-minimum-operations-to-exceed-threshold-value-i": ("count_loop", "count = 0\nfor num in nums:\n    if num < k:\n        count += 1\nreturn count", "return sum(1 for num in nums if num < k)"),
    "ext-maximum-value-of-a-string-in-an-array": ("conditional", "if word.isdigit():\n    value = int(word)\nelse:\n    value = len(word)", "value = int(word) if word.isdigit() else len(word)"),
    "ext-split-strings-by-separator": ("split_out", "pieces = word.split(separator)\nfor piece in pieces:\n    if piece != '':\n        answer.append(piece)", "pieces = word.split(separator)\nanswer.extend(piece for piece in pieces if piece != '')"),
    "ext-binary-number-with-alternating-bits": ("numeric_split", "digit = n % 2\nif digit == last:\n    return False\nlast = digit\nn = n // 2", "remaining, digit = divmod(n, 2)\nif digit == last:\n    return False\nlast = digit\nn = remaining"),
    'carl-backspace-string-compare': ('separate', 'return build(s) == build(t)', 'left_text = build(s)\nright_text = build(t)\nreturn left_text == right_text'),
    'ext-longest-subsequence-with-limited-sum': ('comprehension', 'answer = []\nfor q in queries:\n    count = bisect.bisect_right(prefix, q)\n    answer.append(count)\nreturn answer', 'return [bisect.bisect_right(prefix, q) for q in queries]'),
    'ext-optimal-partition-of-string': ('membership', 'if ch in seen:\n    pieces += 1\n    seen = set()\nseen.add(ch)', 'if ch in seen:\n    pieces += 1\n    seen.clear()\nseen.add(ch)'),
    'ext-crawler-log-folder': ('new_branch', "if log == '../':\n    if depth > 0:\n        depth -= 1\nelif log == './':\n    pass\nelse:\n    depth += 1", "if log == './':\n    continue\nif log == '../':\n    depth = max(0, depth - 1)\nelse:\n    depth += 1"),
    'ext-reverse-linked-list-ii': ('steps', 'for _ in range(right - left + 1):\n    next_node = current.next\n    current.next = prev\n    prev = current\n    current = next_node', 'steps_to_flip = right - left + 1\nfor _ in range(steps_to_flip):\n    next_node = current.next\n    current.next = prev\n    prev = current\n    current = next_node'),
    'ext-maximum-depth-of-n-ary-tree': ('separate', 'for child in node.children:\n    queue.append((child, depth + 1))', 'child_depth = depth + 1\nfor child in node.children:\n    queue.append((child, child_depth))'),
    'ext-increasing-triplet-subsequence': ('new_branch', 'if num <= first:\n    first = num\nelif num <= second:\n    second = num\nelse:\n    return True', 'if num <= first:\n    first = num\n    continue\nif num <= second:\n    second = num\n    continue\nreturn True'),
    'ext-maximum-absolute-sum-of-any-subarray': ('max_pick', 'highest = max(highest, total)\nlowest = min(lowest, total)', 'if total > highest:\n    highest = total\nif total < lowest:\n    lowest = total'),
    'ext-points-that-intersect-with-cars': ('set_pick', 'for point in range(start, end + 1):\n    covered.add(point)', 'covered.update(range(start, end + 1))'),
    'ext-find-the-difference': ('separate', 'total = 0\nfor ch in t:\n    total += ord(ch)\nfor ch in s:\n    total -= ord(ch)\nreturn chr(total)', 't_total = sum(ord(ch) for ch in t)\ns_total = sum(ord(ch) for ch in s)\nreturn chr(t_total - s_total)'),
}

def add_manual(cards, code, question):
    if question not in MANUAL:
        return
    kind, before, after = MANUAL[question]
    lines = code.split("\n")
    expected = ast.dump(ast.parse(before))
    first_line = re.sub(r"\s+", "", before.splitlines()[0])
    for i, line in enumerate(lines):
        if not re.sub(r"\s+", "", line).startswith(first_line):
            continue
        padding = line[:len(line) - len(line.lstrip())]
        for end in range(i+1, min(i+len(before.splitlines())+9, len(lines)+1)):
            segment = textwrap.dedent("\n".join(lines[i:end])).rstrip()
            if not segment:
                continue
            try:
                # Some lesson blocks contain a return or continue, so compare ASTs before compiling in context.
                if ast.dump(ast.parse(segment)) != expected:
                    continue
                patched = "\n".join([*lines[:i], textwrap.indent(after, padding), *lines[end:]])
                compile(patched, "<study comparison>", "exec")
            except SyntaxError:
                continue
            cards.append([i+1, end, kind, after])
            return

def line_cards(code):
    try:
        tree = AST.parse(code)
    except SyntaxError:
        return None
    if names(tree) & {"locals", "globals", "vars", "eval", "exec"}:
        return []
    lines = code.split("\n")
    cards = []
    class_items = {id(child) for cls in AST.walk(tree) if isinstance(cls, AST.ClassDef) for child in cls.body}
    candidates = sorted((node for node in AST.walk(tree) if isinstance(node, AST.stmt)), key=lambda n: n.lineno)
    for node in candidates:
        start, end = node.lineno, node.end_lineno
        if id(node) in class_items or end is None or end-start > 11 or ";" in lines[start-1] or lines[start-1].lstrip().startswith("elif "):
            continue
        original = textwrap.dedent("\n".join(lines[start-1:end])).rstrip()
        if not original or original.lstrip().startswith("#"):
            continue
        converted = snippet(node, Names(code))
        if not converted:
            continue
        kind, replacement = converted
        if replacement == original or len(replacement) > 1000:
            continue
        prefix = re.match(r"^\s*", lines[start-1])[0]
        patched = "\n".join([*lines[:start-1], textwrap.indent(replacement, prefix), *lines[end:]])
        try:
            compile(patched, "<study comparison>", "exec")
        except (SyntaxError, ValueError):
            continue
        cards.append([start, end, kind, replacement])
    return cards

def code_key(code):
    result = 2166136261
    units = code.encode("utf-16-le")
    for i in range(0, len(units), 2):
        result = ((result ^ (units[i] + units[i+1]*256)) * 16777619) & 0xffffffff
    return f"{len(units)//2}:{result:08x}"

def main():
    corpus = json.loads(subprocess.check_output(["node", str(ROOT / "scripts/read-solutions.mjs")]))
    seen, rows = {}, {}
    manual_done = set()
    parse_failures = []
    counts = collections.Counter()
    for record in corpus:
        code = record["code"]
        key = code_key(code)
        if key in seen and seen[key] != code:
            raise ValueError(f"Code fingerprint collision for {record['id']}")
        seen[key] = code
        if key not in rows:
            cards = line_cards(code)
            if cards is None:
                parse_failures.append(record["id"])
            rows[key] = cards or []
        manual_key = (key, record["id"])
        if record["id"] in MANUAL and manual_key not in manual_done:
            add_manual(rows[key], code, record["id"])
            manual_done.add(manual_key)
        rows[key].sort(key=lambda card: (card[0], card[1], card[2]))
        counts[(record["tag"], bool(rows[key]))] += 1
    payload = json.dumps({"notes": NOTES, "solutions": rows}, ensure_ascii=False, separators=(",", ":")).encode()
    name = "simple-code-" + hashlib.sha256(payload).hexdigest()[:12] + ".json"
    (ROOT / "dist" / name).write_bytes(payload)
    print(name)
    print(json.dumps({"solutions": len(corpus), "questions": len({r["id"] for r in corpus}),
                      "questionCards": len({r["id"] for r in corpus if rows[code_key(r["code"])]}),
                      "matches": sum(len(rows[code_key(r["code"])]) for r in corpus),
                      "syntaxErrors": parse_failures, "counts": {f"{tag}:{found}": n for (tag, found), n in counts.items()}}, ensure_ascii=False))

if __name__ == "__main__":
    main()
