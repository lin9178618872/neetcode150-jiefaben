"""The Python things a piece of code uses — the 写法 half of 🆕 新知识点 — found by reading its syntax tree, so the same thing is
always found the same way. features(code) → {key: [line numbers]}; SYNTAX = {key: 中文名}."""
import ast

SYNTAX = {
    'def': '定义函数 def', 'return': 'return 交出答案', 'typehint': '类型说明 list[int]、-> int', 'if': 'if 如果', 'else': 'else 否则',
    'elif': 'elif 不然再看', 'for': 'for 一个一个拿', 'range': 'range 一串数', 'while': 'while 条件成立就一直做',
    'break': 'break 跳出循环', 'continue': 'continue 跳过这一轮', 'compare': '比较 == != < >', 'cmp_chain': '连着比 a < b < c',
    'andor': 'and、or 并且、或者', 'not': 'not 反过来', 'bool': 'True、False 对和错', 'none': 'None 什么都没有',
    'is_none': 'is None 是不是空的', 'augassign': '+= 在原来的数上加', 'floordiv': '// 整除', 'mod': '% 取余数', 'power': '** 乘方',
    'unpack': 'a, b = … 一次给几个变量', 'swap': 'a, b = b, a 交换', 'ternary': 'x if 条件 else y 一行的如果否则',
    'list': '列表 [ ] 一排格子', 'index': '[i] 拿第几个', 'neg_index': '[-1] 倒着数', 'slice': '[a:b] 切一段', 'slice_rev': '[::-1] 倒过来',
    'copy': '[:]、list() 复制一份', 'append': '.append 放到最后', 'pop': '.pop 拿走一个', 'insert': '.insert 插进中间',
    'list_sort': '.sort() 原地排好', 'list_mul': '[0] * n 一排同样的东西', 'grid': '[[…] for …] 一张表格',
    'listcomp': '[… for … in …] 列表推导式', 'dictcomp': '{…: … for …} 字典推导式', 'setcomp': '{… for …} 集合推导式',
    'genexp': 'sum(… for …) 边算边用', 'dict': '字典 { : } 记事本', 'dict_get': '.get 查不到给默认值',
    'dict_iter': '.items() .keys() .values() 一起拿', 'in': 'in 查在不在', 'set': 'set() 集合（袋子）', 'set_add': '.add 放进袋子',
    'set_remove': '.remove .discard 从袋子拿走', 'set_ops': '& | - 两个袋子比一比', 'tuple': '元组 (a, b) 打成一包',
    'tuple_key': '元组当字典的名字', 'len': 'len 有几个', 'enumerate': 'enumerate 同时拿位置和值', 'zip': 'zip 两排一起走',
    'sorted': 'sorted 排好序的新列表', 'sort_key': 'key=… 按规则排序', 'reversed': 'reversed 倒着走', 'minmax': 'min、max 最小、最大',
    'sum': 'sum 加起来', 'abs': 'abs 绝对值', 'any_all': 'any、all 有一个、全都', 'ord_chr': 'ord、chr 字母和编号互换',
    'int_str': 'int()、str() 数字和字符串互换', 'inf': "float('inf') 无穷大", 'str_methods': '字符串的本事 .split .join .lower …',
    'fstring': "f'…{x}…' 把值放进字符串", 'lambda': 'lambda 一行的小函数', 'recursion': '递归：函数自己叫自己',
    'nested_def': '函数里再写函数', 'nonlocal': 'nonlocal 改外面的变量', 'global': 'global 全局变量', 'class': 'class 自己造一种东西',
    'init': '__init__ 和 self', 'deque': 'deque 两头都能进出的队列', 'counter': 'Counter 数个数的本子',
    'defaultdict': 'defaultdict 自带默认值的本子', 'heapq': 'heapq 堆：每次拿最小的', 'bisect': 'bisect 二分找位置', 'math': 'math 数学工具',
    'itertools': 'itertools 排列组合工具', 'cache': '@cache 记住算过的答案', 'bitops': '位运算 & | ^ << >> ~',
    'listnode': '链表节点 .val .next', 'treenode': '树节点 .left .right', 'divmod': 'divmod 商和余数一起要', 'try': 'try / except 出错了怎么办',
    'star': '* 把一排东西展开', 'walrus': ':= 边赋值边判断', 'yield': 'yield 一个一个交出',
}
STR_METHODS = {'split', 'join', 'lower', 'upper', 'isalnum', 'isdigit', 'isalpha', 'strip', 'replace', 'startswith', 'endswith', 'find',
               'count', 'isspace', 'islower', 'isupper', 'lstrip', 'rstrip', 'zfill', 'center', 'ljust', 'rjust', 'swapcase', 'title'}
TYPING = {'list', 'dict', 'set', 'tuple', 'List', 'Dict', 'Set', 'Tuple', 'Optional', 'Deque', 'Union'}
CALLS = {'len': 'len', 'range': 'range', 'enumerate': 'enumerate', 'zip': 'zip', 'sorted': 'sorted', 'reversed': 'reversed', 'min': 'minmax',
         'max': 'minmax', 'sum': 'sum', 'abs': 'abs', 'any': 'any_all', 'all': 'any_all', 'ord': 'ord_chr', 'chr': 'ord_chr', 'int': 'int_str',
         'str': 'int_str', 'set': 'set', 'tuple': 'tuple', 'divmod': 'divmod', 'deque': 'deque', 'Counter': 'counter', 'defaultdict': 'defaultdict',
         'heappush': 'heapq', 'heappop': 'heapq', 'heapify': 'heapq', 'heappushpop': 'heapq', 'nlargest': 'heapq', 'nsmallest': 'heapq',
         'bisect_left': 'bisect', 'bisect_right': 'bisect', 'insort': 'bisect', 'gcd': 'math', 'sqrt': 'math', 'comb': 'math', 'isqrt': 'math',
         'permutations': 'itertools', 'combinations': 'itertools', 'product': 'itertools', 'accumulate': 'itertools', 'ListNode': 'listnode',
         'TreeNode': 'treenode'}
IMPORTS = {'deque': 'deque', 'Counter': 'counter', 'defaultdict': 'defaultdict', 'heapq': 'heapq', 'bisect': 'bisect', 'math': 'math',
           'itertools': 'itertools', 'cache': 'cache', 'lru_cache': 'cache'}

def _setish(x):
    return isinstance(x, (ast.Set, ast.SetComp)) or isinstance(x, ast.Call) and getattr(x.func, 'id', '') == 'set'

def features(code):
    """{key: [line numbers]} of the SYNTAX things this code uses"""
    out = {}
    def add(k, node):
        out.setdefault(k, set()).add(getattr(node, 'lineno', 1))
    try:
        tree = ast.parse(code)
    except SyntaxError:
        return {}
    lines = code.split('\n')
    skip = set()                                                  # the type hints are one thing of their own
    for n in ast.walk(tree):
        anns = []
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)):
            anns = [a.annotation for a in n.args.args + n.args.kwonlyargs if a.annotation is not None] + ([n.returns] if n.returns is not None else [])
            if anns: add('typehint', n)
        elif isinstance(n, ast.AnnAssign): anns = [n.annotation]
        for a in anns: skip.update(id(x) for x in ast.walk(a))
    for f in [n for n in ast.walk(tree) if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))]:
        for c in ast.walk(f):
            if isinstance(c, ast.Call) and ((isinstance(c.func, ast.Name) and c.func.id == f.name) or
                                            (isinstance(c.func, ast.Attribute) and c.func.attr == f.name and isinstance(c.func.value, ast.Name) and c.func.value.id == 'self')):
                add('recursion', c)
            if c is not f and isinstance(c, (ast.FunctionDef, ast.AsyncFunctionDef)): add('nested_def', c)
    for n in ast.walk(tree):
        if id(n) in skip: continue
        if isinstance(n, ast.FunctionDef):
            add('def', n)
            if n.name == '__init__': add('init', n)
            for d in n.decorator_list:
                dn = d.func if isinstance(d, ast.Call) else d
                if getattr(dn, 'id', getattr(dn, 'attr', '')) in ('cache', 'lru_cache'): add('cache', n)
        elif isinstance(n, ast.ClassDef):
            if n.name != 'Solution': add('class', n)
        elif isinstance(n, ast.Return): add('return', n)
        elif isinstance(n, ast.If):
            add('if', n)
            if n.orelse:
                o = n.orelse[0]
                if len(n.orelse) == 1 and isinstance(o, ast.If) and lines[o.lineno - 1].lstrip().startswith('elif'): add('elif', o)
                else: add('else', o)
        elif isinstance(n, ast.For): add('for', n)
        elif isinstance(n, ast.While): add('while', n)
        elif isinstance(n, ast.Break): add('break', n)
        elif isinstance(n, ast.Continue): add('continue', n)
        elif isinstance(n, ast.Compare):
            if any(isinstance(o, (ast.Eq, ast.NotEq, ast.Lt, ast.LtE, ast.Gt, ast.GtE)) for o in n.ops): add('compare', n)
            if len(n.ops) > 1: add('cmp_chain', n)
            if any(isinstance(o, (ast.In, ast.NotIn)) for o in n.ops): add('in', n)
            if any(isinstance(o, (ast.Is, ast.IsNot)) for o in n.ops) and any(isinstance(c, ast.Constant) and c.value is None for c in n.comparators): add('is_none', n)
        elif isinstance(n, ast.BoolOp): add('andor', n)
        elif isinstance(n, ast.UnaryOp):
            if isinstance(n.op, ast.Not): add('not', n)
            elif isinstance(n.op, ast.Invert): add('bitops', n)
        elif isinstance(n, ast.Constant):
            if isinstance(n.value, bool): add('bool', n)
            elif n.value is None: add('none', n)
        elif isinstance(n, ast.AugAssign):
            add('augassign', n)
            if isinstance(n.op, (ast.BitAnd, ast.BitOr, ast.BitXor, ast.LShift, ast.RShift)): add('bitops', n)
        elif isinstance(n, ast.BinOp):
            op = n.op
            if isinstance(op, ast.FloorDiv): add('floordiv', n)
            elif isinstance(op, ast.Mod) and not (isinstance(n.left, ast.Constant) and isinstance(n.left.value, str)): add('mod', n)
            elif isinstance(op, ast.Pow): add('power', n)
            elif isinstance(op, (ast.BitAnd, ast.BitOr, ast.BitXor, ast.Sub)) and (_setish(n.left) or _setish(n.right)): add('set_ops', n)
            elif isinstance(op, (ast.BitAnd, ast.BitOr, ast.BitXor, ast.LShift, ast.RShift)): add('bitops', n)
            if isinstance(op, ast.Mult) and isinstance(n.left, ast.List): add('list_mul', n)
        elif isinstance(n, ast.Assign):
            tg = next((t for t in n.targets if isinstance(t, ast.Tuple)), None)
            if tg is not None:
                add('unpack', n)
                if isinstance(n.value, ast.Tuple) and len(tg.elts) == 2 and [ast.dump(e) for e in tg.elts] == [ast.dump(e) for e in reversed(n.value.elts)]: add('swap', n)
        elif isinstance(n, ast.IfExp): add('ternary', n)
        elif isinstance(n, ast.List): add('list', n)
        elif isinstance(n, ast.Tuple) and isinstance(n.ctx, ast.Load): add('tuple', n)
        elif isinstance(n, ast.Subscript):
            s = n.slice
            if isinstance(n.value, ast.Name) and n.value.id in TYPING: continue
            if isinstance(s, ast.Slice):
                if s.lower is None and s.upper is None and s.step is None: add('copy', n)
                elif s.lower is None and s.upper is None and isinstance(s.step, ast.UnaryOp) and isinstance(s.step.op, ast.USub): add('slice_rev', n)
                else: add('slice', n)
            else:
                add('index', n)
                if isinstance(s, ast.UnaryOp) and isinstance(s.op, ast.USub): add('neg_index', n)
                elif isinstance(s, ast.Tuple): add('tuple_key', n)
        elif isinstance(n, ast.ListComp):
            add('listcomp', n)
            e = n.elt
            if isinstance(e, ast.List) or isinstance(e, ast.ListComp) or isinstance(e, ast.BinOp) and isinstance(e.left, ast.List): add('grid', n)
        elif isinstance(n, ast.DictComp): add('dictcomp', n)
        elif isinstance(n, ast.SetComp): add('setcomp', n)
        elif isinstance(n, ast.GeneratorExp): add('genexp', n)
        elif isinstance(n, ast.Dict): add('dict', n)
        elif isinstance(n, ast.Set): add('set', n)
        elif isinstance(n, ast.JoinedStr): add('fstring', n)
        elif isinstance(n, ast.Lambda): add('lambda', n)
        elif isinstance(n, ast.Nonlocal): add('nonlocal', n)
        elif isinstance(n, ast.Global): add('global', n)
        elif isinstance(n, ast.Try): add('try', n)
        elif isinstance(n, ast.Starred): add('star', n)
        elif isinstance(n, ast.NamedExpr): add('walrus', n)
        elif isinstance(n, (ast.Yield, ast.YieldFrom)): add('yield', n)
        elif isinstance(n, (ast.Import, ast.ImportFrom)):
            for nm in [a.name for a in n.names] + ([n.module] if isinstance(n, ast.ImportFrom) and n.module else []):
                if nm in IMPORTS: add(IMPORTS[nm], n)
        elif isinstance(n, ast.Attribute):
            own = isinstance(n.value, ast.Name) and n.value.id == 'self'
            if n.attr == 'next' and not own: add('listnode', n)
            if n.attr in ('left', 'right') and not own: add('treenode', n)
        if isinstance(n, ast.Call):
            f = n.func
            if isinstance(f, ast.Name):
                nm = f.id
                if nm in CALLS: add(CALLS[nm], n)
                if nm == 'list': add('copy' if n.args else 'list', n)
                if nm == 'dict': add('dict', n)
                if nm == 'float' and n.args and isinstance(n.args[0], ast.Constant) and str(n.args[0].value).strip('+-').lower() in ('inf', 'infinity'): add('inf', n)
                if nm in ('sorted', 'min', 'max') and any(k.arg == 'key' for k in n.keywords): add('sort_key', n)
            elif isinstance(f, ast.Attribute):
                nm, base = f.attr, (f.value.id if isinstance(f.value, ast.Name) else '')
                if nm in ('append', 'appendleft'): add('append', n)
                elif nm in ('pop', 'popleft'): add('pop', n)
                elif nm == 'insert': add('insert', n)
                elif nm == 'sort':
                    add('list_sort', n)
                    if any(k.arg == 'key' for k in n.keywords): add('sort_key', n)
                elif nm == 'get': add('dict_get', n)
                elif nm in ('items', 'keys', 'values'): add('dict_iter', n)
                elif nm == 'add': add('set_add', n)
                elif nm in ('remove', 'discard'): add('set_remove', n)
                elif nm in STR_METHODS: add('str_methods', n)
                elif nm in ('union', 'intersection', 'difference', 'issubset', 'issuperset', 'symmetric_difference'): add('set_ops', n)
                if base in ('heapq', 'bisect', 'math', 'itertools'): add(base, n)
                if base == 'collections' and nm in IMPORTS: add(IMPORTS[nm], n)
                if base == 'functools' and nm in ('cache', 'lru_cache'): add('cache', n)
                if nm in CALLS and CALLS[nm] in ('heapq', 'bisect', 'deque', 'counter', 'defaultdict', 'math', 'itertools'): add(CALLS[nm], n)
                if base == 'math' and False: pass
    return {k: sorted(v) for k, v in out.items() if k in SYNTAX}
