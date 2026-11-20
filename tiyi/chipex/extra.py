"""v196 extra explanations for grey chips that tiyi/kp_ex has no knowledge point for (written by hand; examples are run by check())."""
X = {
 'x_setdefault': {'name': '.setdefault 没有就先放一个', 'what': '`d.setdefault(k, v)`：本子里还没有 `k`，就先放进 `k: v`；已经有了就不动。不管哪种，最后都把 `k` 对应的东西交出来，所以后面可以直接接 `.append` 或 `.add`。',
   'code': "d = {}\nd.setdefault('a', []).append(1)\nd.setdefault('a', []).append(2)\nprint(d)", 'why': '想「这个名字还没有袋子就先给它一个空袋子，再往里放」时，一行就写完。'},
 'x_count': {'name': '.count 数一数有几个', 'what': '`s.count(x)` 数 `x` 在里面出现了几次。字符串和列表都能用。',
   'code': "print('banana'.count('a'))\nprint([1, 2, 1].count(1))", 'why': '只想知道某个东西出现几次时用，不用自己写循环去数。'},
 'x_index': {'name': '.index 找在第几个', 'what': '`a.index(x)` 从左往右找，交出第一个等于 `x` 的位置（从 0 数）。找不到会报错。',
   'code': "print([5, 7, 9].index(7))\nprint('hello'.index('l'))", 'why': '知道东西在里面，想知道它在第几个时用。'},
 'x_reverse': {'name': '.reverse() 原地倒过来', 'what': '`a.reverse()` 把列表自己倒过来，不会做出新的列表，也不交出东西。',
   'code': "a = [1, 2, 3]\na.reverse()\nprint(a)", 'why': '最后要把收集好的顺序反过来时用。'},
 'x_extend': {'name': '.extend 一次放进好几个', 'what': '`a.extend(b)` 把 `b` 里的东西一个一个接到 `a` 的最后面。`append` 是放进一个，`extend` 是放进一排。',
   'code': "a = [1, 2]\na.extend([3, 4])\nprint(a)", 'why': '要把另一排东西整个接到后面时用。'},
 'x_update': {'name': '.update 一次放进好几个', 'what': '集合的 `s.update(b)` 把 `b` 里的东西都放进袋子；字典的 `d.update(e)` 把另一本记事本的内容都抄进来。',
   'code': "s = {1}\ns.update([2, 3])\nprint(s)", 'why': '要把一堆东西一次放进袋子或本子时用。'},
 'x_clear': {'name': '.clear() 全部清空', 'what': '`a.clear()` 把里面的东西全部拿掉，变成空的，但还是原来那个列表（或字典、集合）。',
   'code': "a = [1, 2]\na.clear()\nprint(a)", 'why': '要重新开始收集时用。'},
 'x_bit_length': {'name': '.bit_length() 二进制有几位', 'what': '`n.bit_length()` 交出 `n` 写成二进制要几位。5 是 `101`，所以是 3。',
   'code': "n = 5\nprint(n.bit_length())", 'why': '要知道一个数大概有多大（是 2 的几次方附近）时用。'},
 'x_popitem': {'name': '.popitem() 拿走一对', 'what': '`d.popitem()` 从字典里拿走最后放进去的那一对，交出 `(名字, 值)`。',
   'code': "d = {'a': 1, 'b': 2}\nprint(d.popitem())\nprint(d)", 'why': '要从本子里拿走一对，又不在乎是哪个名字时用。'},
 'x_move_to_end': {'name': '.move_to_end 挪到最后', 'what': '`OrderedDict` 记得放进去的先后。`d.move_to_end(k)` 把 `k` 挪到最后，当成「最新用过的」。',
   'code': "from collections import OrderedDict\nd = OrderedDict(a=1, b=2)\nd.move_to_end('a')\nprint(list(d))", 'why': '要记住「最近用过谁」时用，比如 LRU 缓存。'},
 'x_random': {'name': 'random 随机', 'what': '`random` 是 Python 自带的「掷骰子」工具：`random.randint(a, b)` 随便给一个 `a` 到 `b` 的整数，`random.choice(a)` 随便挑一个，`random.random()` 给一个 0 到 1 的小数。',
   'code': "import random\nx = random.randint(1, 6)\nprint(1 <= x <= 6)", 'why': '要随机挑一个东西时用。'},
 'x_del': {'name': 'del 删掉', 'what': '`del` 把东西删掉：`del a[i]` 删掉列表第 `i` 个，`del d[k]` 删掉字典里的名字 `k`。',
   'code': "a = [1, 2, 3]\ndel a[0]\nprint(a)\nd = {'x': 1}\ndel d['x']\nprint(d)", 'why': '要从列表或本子里去掉某一个时用。'},
 'x_pass': {'name': 'pass 什么都不做', 'what': '`pass` 什么都不做，只是占个位置：Python 规定冒号后面要写点东西，没东西写就写 `pass`。',
   'code': "for i in range(3):\n    pass\nprint('done')", 'why': '某个地方暂时不用做事，又不能空着时用。'},
 'x_import': {'name': 'import 拿工具箱', 'what': '`import` 把 Python 自带的工具箱拿过来用，比如 `import math` 之后就能写 `math.sqrt`。`from 箱子 import 工具` 是只拿其中一样。',
   'code': "import math\nprint(math.sqrt(16))", 'why': '要用 Python 自带、但不是一打开就有的工具时用。'},
 'x_print': {'name': 'print 打出来', 'what': '`print(x)` 把 `x` 显示出来给人看。它不会交出答案，只是打出来。',
   'code': "print(1 + 2)\nprint('hi', 3)", 'why': '想看看某个值是多少时用。'},
 'x_pow': {'name': 'pow 乘方', 'what': '`pow(a, b)` 就是 `a ** b`。`pow(a, b, m)` 是先乘方再除以 `m` 取余数，但算得很快，数再大也不怕。',
   'code': "print(pow(2, 3))\nprint(pow(2, 10, 1000))", 'why': '要算很大的乘方再取余数时用。'},
 'x_bin': {'name': 'bin 写成二进制', 'what': '`bin(n)` 把 `n` 写成二进制的字符串，前面带 `0b`。',
   'code': "print(bin(5))\nprint(bin(5).count('1'))", 'why': '要看一个数的二进制，或者数里面有几个 1 时用。'},
 'x_iter': {'name': 'iter / next 一个一个拿', 'what': '`iter(a)` 做出一个「拿东西的手」，每次 `next(手)` 就拿出下一个。',
   'code': "it = iter([1, 2])\nprint(next(it))\nprint(next(it))", 'why': '要自己控制什么时候拿下一个时用。'},
 'x_frozenset': {'name': 'frozenset 不能改的袋子', 'what': '`frozenset` 是放好就不能再改的集合（袋子）。因为不会变，所以能当字典的名字。',
   'code': "k = frozenset([1, 2])\nd = {k: 'ok'}\nprint(d[frozenset([2, 1])])", 'why': '要用「一袋东西」当字典的名字时用。'},
 'x_str': {'name': "引号 ' ' 是字符串", 'what': "引号里的是字符串（一串字）。`'a'` 是一个字，`''` 是空字符串，一个字都没有。单引号、双引号都一样。",
   'code': "s = ''\ns += 'ab'\nprint(s, len(s))", 'why': '要写一个字、一串字，或者一个空的开头时用。'},
 'x_arith': {'name': '+ - * / 加减乘除', 'what': '`+` 加、`-` 减、`*` 乘、`/` 除。`/` 的结果总是小数；只要整数部分用 `//`。',
   'code': "print(7 + 2, 7 - 2, 7 * 2)\nprint(7 / 2, 7 // 2)", 'why': '平时算数都用它们。'},
 'x_solution': {'name': 'class Solution 装答案的盒子', 'what': 'LeetCode 规定：答案要写在名叫 `Solution` 的 `class` 里面，再把方法写在它下面。网站和 LeetCode 会自己去叫它，你照着写就行。',
   'code': "class Solution:\n    def add(self, a: int, b: int) -> int:\n        return a + b\n\nprint(Solution().add(2, 3))", 'why': '每道 LeetCode 题都这样开头。'},
}

def check():
    import io, contextlib
    for k, x in X.items():
        f = io.StringIO()
        with contextlib.redirect_stdout(f): exec(x['code'], {})
        x['out'] = f.getvalue().rstrip('\n')
    return X

if __name__ == '__main__':
    import json
    for k, x in check().items(): print(k, '→', x['out'].replace('\n', ' | '))
