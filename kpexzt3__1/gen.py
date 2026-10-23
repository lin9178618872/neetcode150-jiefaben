import json, os, subprocess, sys
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'tiyi', 'kp_ex')
P = []
def add(key, what, code, why):
    P.append(dict(key=key, what=what, code=code, why=why))

add('new_pick_two_merge',
 '像玩「凑 24」：从一堆数里挑两个，算成一个新数放回去，数就少了一个；再对剩下的这堆做同样的事，一直做到只剩一个数。每种挑法都试一遍。',
 "def go(nums):\n    print(nums)\n    for i in range(len(nums)):\n        for j in range(i + 1, len(nums)):\n            rest = [x for k, x in enumerate(nums) if k not in (i, j)]\n            go(rest + [nums[i] + nums[j]])\ngo([1, 2, 3])",
 '数很少、要试遍所有「两个两个合起来」的算法时用；每次少一个数，递归自己就会停下来。')

add('new_float_eps',
 '电脑算小数会有一丁点误差，`0.1 + 0.2` 不正好是 `0.3`。所以不用 `==` 比，而是看两个数差得够不够小：差不到 `1e-6` 就当它们相等。',
 "a = 0.1 + 0.2\nprint(a == 0.3)\nprint(abs(a - 0.3) < 1e-6)",
 '题目里有除法、算出来是小数，又要判断「等不等于某个数」的时候用，免得被一点点误差骗了。')

add('new_reverse_order',
 '后序是「左、右、根」，不好直接用栈做。那就反过来先按「根、右、左」收集，这个很好做；最后用 `[::-1]` 把整个结果倒过来，正好就是「左、右、根」。',
 "root = (1, (2, (4, None, None), None), (3, None, None))\nres, stack = [], [root]\nwhile stack:\n    val, left, right = stack.pop()\n    res.append(val)\n    for child in (left, right):\n        if child: stack.append(child)\nprint(res, res[::-1])",
 '不想写递归、要用栈做后序遍历时用：改成简单的顺序收集，最后倒一下就行。')

add('new_fenwick',
 '树状数组把前缀切成几段，每个格子管一段的和。`i & -i` 是这个格子管多长：改的时候 `i += i & -i` 往上告诉管着它的格子，查的时候 `i - (i & -i)` 往下一段段加起来。',
 "tree = [0] * 9\ndef add(i, x):\n    while i < 9:\n        tree[i] += x\n        i += i & -i\ndef ask(i): return tree[i] + ask(i - (i & -i)) if i else 0\nfor i, x in enumerate([5, 1, 4, 2], 1): add(i, x)\nprint(ask(3), ask(4))",
 '数一边在改、一边要问「前面这些加起来是多少」时用，改和查都只要走几步，不用每次从头加。')

add('new_peel_leaves',
 '树上只连着一条线的点叫叶子。像剥洋葱一样，把这一圈叶子剪掉，它们的爸爸可能就只剩一条线，变成新的叶子，下一圈接着剪。',
 "nbr = {1: {2}, 2: {1, 3}, 3: {2, 4}, 4: {3, 5}, 5: {4}}\nwhile len(nbr) > 1:\n    leaves = [x for x in nbr if len(nbr[x]) <= 1]\n    print('剪掉', leaves)\n    for x in leaves:\n        for p in nbr.pop(x):\n            nbr[p].discard(x)\nprint('剩下', list(nbr))",
 '要找树的中心、或者把没用的枝条一层层去掉时用，从外往里剪，不用从每个点出发都搜一遍。')

add('new_build_number',
 '拼数字就像在后面写下一位：先把原来的数乘上进制（十进制乘 10，二进制乘 2），空出个位，再加上这一位。从最高位开始，一位一位拼。',
 "num = 0\nfor ch in '305':\n    num = num * 10 + int(ch)\n    print(num)\nb = 0\nfor ch in '101': b = b * 2 + int(ch)\nprint(b)",
 '把一串数字字符、或者一串 0 和 1 变成一个整数时用，一个循环就拼好，不用算第几位乘几。')

add('new_frozenset_key',
 '`frozenset(w)` 只记一个单词用了哪些字母，不管顺序、不管用了几次。它做好就不能改，所以能放进集合，也能当字典的钥匙，把「字母一样」的单词分到一组。',
 "groups = {}\nfor w in ['abc', 'cab', 'aabbc', 'ab']:\n    groups.setdefault(frozenset(w), []).append(w)\nprint(list(groups.values()))\nprint(frozenset('abc') == frozenset('cba'))",
 '只关心「用了哪些字母」、要按这个分组或者查重时用；普通的集合不能当钥匙，换成它就可以。')

add('new_lowlink',
 '一边往下走，一边记每个点有多深。`low[u]` 是从 `u` 和它下面的点出发，最高能绕回到多浅。如果孩子 `v` 怎么绕都回不到 `u` 这么浅，剪掉这条线图就断开了，它就是桥。',
 "g, low = {0: [1, 2], 1: [0, 2], 2: [0, 1, 3], 3: [2]}, {}\ndef dfs(u, parent, d):\n    low[u] = d\n    for v in set(g[u]) - {parent}:\n        if v not in low: dfs(v, u, d + 1)\n        if low[v] > d: print('桥', u, v)\n        low[u] = min(low[u], low[v])\ndfs(0, -1, 0)",
 '要找「断了就不连通」的关键线路时用，走一遍就全找出来，不用每条线都拆下来试一次。')

add('new_lazy_tag',
 '要给所有数一起加 5、乘 2，不去一个个改，只在一本共用的账上记下「一共乘了几、又加了几」。要用某个数时，拿它原来的值按账算一下就行。',
 "nums = [1, 2, 3]\nmul, add = 1, 0\nadd += 5\nmul, add = mul * 2, add * 2\nprint(mul, add)\nprint(nums[1] * mul + add)",
 '对全体的改动很多、真正要看的数很少时用，每次改动只记一笔，不用把所有数都改一遍。')

add('new_check_neighbors',
 '把出现过的数放进集合，想知道 `x` 有没有挨着别的数，就问一下 `x - 1` 和 `x + 1` 在不在集合里，左右邻居看一眼就知道。',
 "have = {3, 4, 8}\nfor x in [5, 10, 2]:\n    print(x, x - 1 in have or x + 1 in have)",
 '判断一个数是不是连着别的数、能不能连成一段时用，查集合一下子就好，不用整个翻一遍。')

add('new_batch',
 '先排好序，同一时刻的就挨在一起。用 `start` 指着这一段的开头，`end` 往后走到时刻变了为止，`start` 到 `end` 这一段就是一批，一起处理完再跳到下一段。',
 "events = sorted([(2, 'b'), (1, 'a'), (2, 'c'), (3, 'd')])\nstart = 0\nwhile start < len(events):\n    end = start\n    while end < len(events) and events[end][0] == events[start][0]:\n        end += 1\n    print(events[start][0], [e[1] for e in events[start:end]])\n    start = end",
 '同一时刻的事要一起算、不能一件件分开算时用，一段一段处理，不会把不同时刻的混在一起。')

add('new_union_undo',
 '这一批会面先都合并起来，然后检查这批里的人：谁没跟目标（这里是 0）连上，就让他的 `leader` 变回自己，像把没用上的线拆掉，下一批就从干净的样子开始。',
 "leader = list(range(5))\ndef find(x):\n    while leader[x] != x: x = leader[x]\n    return x\nfor a, b in [(1, 2), (3, 0)]: leader[find(a)] = find(b)\nfor p in (1, 2, 3):\n    if find(p) != find(0): leader[p] = p\nprint(leader)",
 '一批一批合并、只有连到目标才算数时用，这一批没用上的连接不会偷偷影响后面的批次。')

add('new_double_range',
 '不知道答案最大多大，就让 `hi` 按 1、2、4、8 翻倍往上试，直到够了为止；这时答案一定夹在 `lo` 和 `hi` 中间，再在这一小段里二分找准。',
 "lo, hi = 0, 1\nwhile hi * hi < 30: lo, hi = hi, hi * 2\nprint('范围', lo, hi)\nwhile lo < hi:\n    mid = (lo + hi) // 2\n    if mid * mid >= 30: hi = mid\n    else: lo = mid + 1\nprint('答案', lo)",
 '二分要先知道上限，可上限不知道时用；翻倍几下就找到范围，比一个个往上试快得多。')

for p in P:
    r = subprocess.run([sys.executable, '-c', p['code']], capture_output=True, text=True)
    if r.returncode: print(p['key'], r.stderr); continue
    j = dict(key=p['key'], what=p['what'], code=p['code'], out=r.stdout.rstrip(), why=p['why'])
    with open(os.path.join(D, p['key'] + '.json'), 'w', encoding='utf-8') as f:
        json.dump(j, f, ensure_ascii=False, indent=1)
    print('==', p['key']); print(j['out'])
