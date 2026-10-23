import json, os
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'evo')

def S(title, why, how, lines):
    return {'title': title, 'why': why, 'how': how, 'lines': lines}

D = {}

D['zt-maximum-value-at-a-given-index-in-a-bounded-array'] = dict(
    start="热身小题的 `side_sum` 原样搬进了原题，当一个小帮手：山顶高 `peak`、一边有 `count` 个数时，这一边最少加起来多少，分两种情况用等差数列求和，一模一样。",
    base=[3, 4, 5, 6, 7],
    steps=[
        S("二分猜山顶多高", "小题直接告诉你山顶 `peak` 多高；原题反过来，要你找出山顶最高能是多少。山顶越高，用的数越多，所以可以猜。",
          "山顶在 1 到 `maxSum` 之间：`low, high = 1, maxSum`，`while low < high:` 一直猜，每次猜中间 `middle = (low + high + 1) // 2`。", [9, 10, 11]),
        S("左右两边各算一次", "小题只算山顶的一边；原题的山顶站在 `index` 这个位置，左边右边都有数。",
          "左边有 `index` 个数：`left_part = side_sum(middle, index)`；右边有 `n - index - 1` 个：`right_part = side_sum(middle, n - index - 1)`。", [12, 13]),
        S("够用就往高猜", "算出了最少要用多少，还要和上限 `maxSum` 比一比，才知道这个高度行不行。",
          "`middle + left_part + right_part <= maxSum` 就是行，`low = middle` 去试更高的；不行就 `high = middle - 1`。两头碰到一起，`return low`。", [14, 15, 16, 17, 18]),
        S("装进 LeetCode 的盒子", "LeetCode 规定答案要写在 `Solution` 这个盒子里，方法名叫 `maxValue`。",
          "把代码放进 `class Solution:` 里的 `maxValue`，小帮手 `side_sum` 写在方法里面，照着写就行。", [1, 2]),
    ],
    end="合起来：二分猜山顶高度，每猜一个就用小题的办法算左右两边最少要多少，山顶加两边不超过 `maxSum` 就往高猜，否则往低猜，最后的 `low` 就是答案。")

D['zt-longest-duplicate-substring'] = dict(
    start="热身小题的 `repeat` 就是原题的小帮手 `find_repeat`：都让起点 `start` 从头挪到尾，看每段长 `length` 的片段有没有见过。不同的是原题找到交出起点 `start`，没找到交 -1，而不是空字符串。",
    base=[12, 14, 17, 19],
    steps=[
        S("先算好前缀指纹", "小题每次切出一段字母放进袋子比，片段很长时又慢又占地方；原题的字符串很长，要快一点的办法。",
          "给每段字母算一个数字「指纹」：先定好 `mod` 和 `base`，用 `prefix` 记前面几个字母的指纹，`power` 记 `base` 乘了几次，一个循环全算好。", [3, 4, 5, 6, 7, 8, 9, 10]),
        S("用指纹代替片段", "有了前缀指纹，不用切片，一减就能算出每一段的指纹，记数字比记一长串字母快多了。",
          "用 `code = (prefix[start + length] - prefix[start] * power[length]) % mod` 算出这段的指纹；袋子换成字典 `seen = {}`，用 `seen.setdefault(code, start)` 记下指纹第一次出现的起点。", [13, 15, 18]),
        S("指纹一样再比字母", "两段不一样的字母，偶尔也会算出一样的指纹（碰巧撞上），只看指纹会认错。",
          "指纹见过时，再把两段字母切出来比一比：`s[seen[code]:seen[code] + length] == s[start:start + length]`，真的一样才交出 `start`。", [16]),
        S("二分猜长度", "小题告诉你长度 `length`；原题要找最长的。长 5 的片段有重复，长 4 的也一定有，所以可以二分猜。",
          "范围是 `low, high = 1, n - 1`，用 `best_start, best_length = 0, 0` 记最好的；猜 `middle`，`find_repeat(middle)` 有重复就记下、往长猜，没有就往短猜。", [21, 22, 23, 24, 25, 26, 27, 28, 29, 30]),
        S("切出答案、装盒子", "原题要交出那段字母本身，还要写在 LeetCode 的盒子里。",
          "最后 `return s[best_start:best_start + best_length]` 切出最好的那段；整段放进 `class Solution:` 的 `longestDupSubstring` 里。", [1, 2, 31]),
    ],
    end="合起来：先算好前缀指纹，再二分猜长度，每猜一个就用小题的办法一段段看有没有重复（看指纹、再比字母），能重复就猜更长，最后切出最长的那段。")

D['zt-maximize-the-distance-between-points-on-a-square'] = dict(
    start="热身小题的 `can_pick` 就是原题的小帮手 `can_pick(gap)`：都要再跳 `k - 1` 次，每次跳到第一个离得够远的点；跳出队伍（原题写 `current == count`，`count` 就是点的个数）就交出 `False`。",
    base=[1, 19, 23, 25, 26],
    steps=[
        S("把正方形拉成绳子", "小题的点本来就在一根绳子上；原题的点在正方形四条边上，用的是横坐标、纵坐标。",
          "从 (0,0) 出发沿着边绕一圈，把每个点换成「走了多远」放进 `positions`：左边是 `y`，上边是 `side + x`，右边是 `3 * side - y`，下边是 `4 * side - x`。再 `positions.sort()` 排好，`count` 记点数。", [5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 17]),
        S("先算好每个点的下一跳", "原题要从很多个起点各跳好多次，每次都用 `bisect_left` 重新找，会做很多重复的事。",
          "一开始就给每个点算好下一跳，存进 `jump`；跳的时候不用再找，直接 `current = jump[current]`。", [20, 24]),
        S("每个点都当一次起点", "小题总是从第一个点开始挑；正方形是一圈，从哪个点开始挑都可以，要都试一试。",
          "用 `for start in range(count):` 让每个点当起点，`current = start`；所有起点都不行，最后 `return False`。", [21, 22, 29]),
        S("首尾绕回来也要够远", "绳子其实是一圈接起来的：最后挑的点绕回第一个点，那一段也算距离，也得至少 `gap`。",
          "`perimeter = 4 * side` 是一圈的长度；挑够后查 `positions[current] - positions[start] <= perimeter - gap`，够远才 `return True`。", [16, 27, 28]),
        S("二分猜距离", "小题告诉你 `gap`；原题要找最大的 `gap`。隔得越远越难挑，所以可以二分猜。",
          "`low, high = 1, side`，猜 `middle = (low + high + 1) // 2`；`can_pick(middle)` 能挑就 `low = middle`，不能就 `high = middle - 1`，最后 `return low`。", [31, 32, 33, 34, 35, 36, 37, 38]),
        S("装进 LeetCode 的盒子", "LeetCode 规定答案要写在 `Solution` 这个盒子里，方法名叫 `maxDistance`。",
          "把代码放进 `class Solution:` 的 `maxDistance` 里，小帮手 `can_pick` 写在方法里面。", [3, 4]),
    ],
    end="合起来：把正方形一圈拉直成绳子，二分猜最近距离，每猜一个就让每个点当起点、用小题的办法跳 `k - 1` 次，首尾绕回来也够远就算能挑，最后交出最大的距离。")

D['zt-preimage-size-of-factorial-zeroes-function'] = dict(
    start="热身小题的 `zeros` 原样搬进了原题当小帮手：`count` 从 0 开始，`x` 一直除以 5、把商加进 `count`，数出 x! 末尾有几个 0，一模一样。",
    base=[3, 4, 5, 6, 7, 8],
    steps=[
        S("二分找最小的 x", "小题是给你 x 算有几个 0；原题反过来，给你 0 的个数 `k`，问哪些 x 做得到。x 越大，0 只会越多，所以可以二分。",
          "范围是 `low, high = 0, 5 * k`；`while low < high:` 猜 `mid`，`zeros(mid) < k` 就 `low = mid + 1`，否则 `high = mid`。停下时 `low` 是 0 至少有 `k` 个的最小 x。", [10, 11, 12, 13, 14, 15, 16]),
        S("正好就答 5，跳过就答 0", "找到的 `low` 可能正好有 `k` 个 0，也可能一下子多过了 `k`（比如 25 一次多两个 0）。",
          "`zeros(low) == k` 就 `return 5`：从它开始连着 5 个数 0 都一样多；不然 `k` 被跳过了，`return 0`。", [17, 18, 19]),
        S("装进 LeetCode 的盒子", "LeetCode 规定答案要写在 `Solution` 这个盒子里，方法名叫 `preimageSizeFZF`。",
          "把代码放进 `class Solution:` 的 `preimageSizeFZF` 里，小帮手 `zeros` 写在方法里面。", [1, 2]),
    ],
    end="合起来：用小题的 `zeros` 数 0，二分找出 0 至少有 `k` 个的最小 x；它正好有 `k` 个就答 5，被跳过了就答 0。")

D['zt-element-appearing-more-than-25-in-sorted-array'] = dict(
    start="热身小题数次数的两行，原题原样用上了：`first = bisect.bisect_left(arr, candidate)` 找第一次出现，`after_last` 找最后一次的下一格。原题的 `candidate` 就是小题的 `x`。",
    base=[1, 8, 9],
    steps=[
        S("只看三个格子", "小题告诉你要数哪个数 `x`；原题不知道是谁，一个个都数太慢。",
          "超过四分之一长的一段，一定盖住三格中的一格。所以 `n = len(arr)`，`for spot in (n // 4, n // 2, 3 * n // 4):`，拿 `candidate = arr[spot]` 当要数的数。", [5, 6, 7]),
        S("次数够多就交出", "小题数完就交出次数；原题要看次数是不是超过总数的四分之一。",
          "`(after_last - first) * 4 > n` 就是超过了，`return candidate`；三个都不是（其实不会发生）就 `return -1`。", [10, 11, 12]),
        S("装进 LeetCode 的盒子", "LeetCode 规定答案要写在 `Solution` 这个盒子里，方法名叫 `findSpecialInteger`。",
          "把代码放进 `class Solution:` 的 `findSpecialInteger` 里，`import bisect` 写在最上面。", [3, 4]),
    ],
    end="合起来：只拿四分之一、一半、四分之三这三格的数当候选，每个都用小题的二分办法数次数，次数乘 4 比 `n` 大就交出它。")

D['zt-most-beautiful-item-for-each-query'] = dict(
    start="热身小题的办法原题都用上了：`best_so_far` 记「到这件为止最好看的」，`best = max(best, beauty)` 一路更新；`bisect.bisect_right(prices, limit)` 数买得起几件，一件都买不起就是 0。",
    base=[1, 7, 8, 10, 12, 15, 16],
    steps=[
        S("先按价格排好拆成两排", "小题的价格已经排好，价格、美丽值分成两排给你；原题的东西是乱的，每件是 [价格, 美丽值] 一对。",
          "先 `items.sort()` 按价格排好；准备 `prices = []`，用 `for price, beauty in items:` 一件件拆开，`prices.append(price)` 记价格。", [5, 6, 9, 11]),
        S("每个钱数都答一次", "小题只问一次钱数 `limit`；原题的 `queries` 里有好多个钱数，每个都要答。",
          "`answer = []`，`for limit in queries:` 每个钱数都二分一次；原来交出的地方改成 `answer.append(0)` 和 `answer.append(best_so_far[count - 1])`，最后 `return answer`。", [13, 14, 17, 18, 19, 20]),
        S("装进 LeetCode 的盒子", "LeetCode 规定答案要写在 `Solution` 这个盒子里，方法名叫 `maximumBeauty`。",
          "把代码放进 `class Solution:` 的 `maximumBeauty` 里，`import bisect` 写在最上面。", [3, 4]),
    ],
    end="合起来：先按价格排好，一路记下到每件为止最好看的；再对每个钱数用二分数出买得起几件，查出那里记的最好看程度，凑成答案列表。")

D['zt-minimum-limit-of-balls-in-a-bag'] = dict(
    start="热身小题的 `cuts` 原题直接写在循环里：`needed = 0`，对每袋 `balls` 加上 `(balls - 1) // limit`，算出要拆几次，一模一样。",
    base=[6, 7, 8],
    steps=[
        S("二分猜上限", "小题告诉你每袋上限 `limit`；原题要找最小的上限。上限越大，要拆的次数越少，所以可以猜。",
          "答案在 1 到 `max(nums)` 之间：`low, high = 1, max(nums)`，`while low < high:` 猜中间 `limit = (low + high) // 2`。", [3, 4, 5]),
        S("次数够就往小猜", "算出要拆几次后，还要和 `maxOperations` 比，才知道这个上限行不行。",
          "`needed <= maxOperations` 就是够用，`high = limit` 往小猜；不够就 `low = limit + 1`。两头碰到，`return low`。", [9, 10, 11, 12, 13]),
        S("装进 LeetCode 的盒子", "LeetCode 规定答案要写在 `Solution` 这个盒子里，方法名叫 `minimumSize`。",
          "把代码放进 `class Solution:` 的 `minimumSize` 里，照着写就行。", [1, 2]),
    ],
    end="合起来：二分猜每袋的上限，每猜一个就用小题的办法算要拆几次，次数够用就往小猜，不够就往大猜，最后的 `low` 就是最小的上限。")

D['zt-fruits-into-baskets-iii'] = dict(
    start="热身小题的 `build` 原题一行不差地用来搭树：`size` 翻倍到够放所有篮子（原题用 `n` 记篮子个数），容量放最下面一层，再从下往上让每格记两个孩子里大的那个。",
    base=[3, 4, 5, 6, 7, 8, 9, 10, 11],
    steps=[
        S("一种种放，先看树顶", "小题搭好树就交出去；原题要拿这棵树来放水果，数有几种放不进。",
          "`unplaced = 0`，`for amount in fruits:` 一种种放；树顶 `tree[1]` 是最大的空篮子，`tree[1] < amount` 就放不进：`unplaced += 1`，`continue` 看下一种。最后 `return unplaced`。", [12, 13, 14, 15, 16, 28]),
        S("从树顶往下找最左边", "放得下时，要放进最左边那个装得下的篮子，不能随便挑。",
          "从 `node = 1` 往下走，`while node < size:`：左孩子装得下 `tree[2 * node] >= amount` 就往左 `node = 2 * node`，不然往右 `node = 2 * node + 1`。", [17, 18, 19, 20, 21, 22]),
        S("用掉篮子，往上重算", "篮子用过就不能再用，它上面那些格子记的「最大」也可能变了。",
          "`tree[node] = 0` 把篮子用掉；再 `node //= 2` 一路往上，`while node >= 1:` 每格重新算 `tree[node] = max(tree[2 * node], tree[2 * node + 1])`。", [23, 24, 25, 26, 27]),
        S("装进 LeetCode 的盒子", "LeetCode 规定答案要写在 `Solution` 这个盒子里，方法名叫 `numOfUnplacedFruits`。",
          "把代码放进 `class Solution:` 的 `numOfUnplacedFruits` 里，照着写就行。", [1, 2]),
    ],
    end="合起来：用小题的办法搭好比大小的树，每种水果先看树顶装不装得下，装得下就往下找最左边的篮子，用掉后一路往上重算，最后交出放不进的种数。")

D['zt-find-right-interval'] = dict(
    start="热身小题的 `values` 就是原题的 `start_values`：排好的起点一串数。`spot = bisect_left(start_values, end)` 找第一个不小于 `end` 的位置，`spot == len(starts)` 就是没找到，和小题一样。",
    base=[1, 7, 10, 11],
    steps=[
        S("起点从区间里拿出来", "小题直接给你一排起点 `starts`；原题给的是一个个区间 [起点, 终点]，起点是每个区间的第一个数。",
          "用 `for index, (start, end) in enumerate(intervals)` 拆出起点和下标，做成（起点, 下标）一对对再 `sorted` 排好。原题的 `starts` 就是小题排好的 `pairs`。", [6]),
        S("排一次，每个区间都查", "小题只查一个 `end`；原题每个区间的终点都要查一次。排序只要做一次就够了。",
          "`answer = []`，`for start, end in intervals:` 每个都二分；没找到改成 `answer.append(-1)`，找到就 `answer.append(starts[spot][1])`，最后 `return answer`。", [8, 9, 12, 13, 14, 15]),
        S("装进 LeetCode 的盒子", "LeetCode 规定答案要写在 `Solution` 这个盒子里，方法名叫 `findRightInterval`。",
          "把代码放进 `class Solution:` 的 `findRightInterval` 里，`from bisect import bisect_left` 写在最上面。", [4, 5]),
    ],
    end="合起来：把所有起点连同下标排好一次，再对每个区间的终点用二分找第一个够大的起点，交出它原来的下标，找不到就记 -1。")

D['zt-merge-in-between-linked-lists'] = dict(
    start="热身小题 `list1[:a] + list2 + list1[b + 1:]` 有两个接口：前一段接上 `list2`，`list2` 再接后一段。原题里就是 `before.next = list2` 和 `tail.next = after` 这两行。",
    base=[9, 13],
    steps=[
        S("走到缺口前面", "小题是列表，切片一下就拿到前一段；原题是真链表（一节节挂着的火车），不能切片，只能从火车头往后走。",
          "`before = list1` 站在火车头，`for _ in range(a - 1):` 每次 `before = before.next`，停在下标 a - 1，就是缺口前面那节。", [3, 4, 5]),
        S("再走到缺口后面", "还要找到缺口后面那节车厢（下标 b + 1），等会儿 `list2` 的尾巴要挂上它。",
          "`after = before` 接着走，`for _ in range(b - a + 2):` 每次 `after = after.next`，停下时就是缺口后面那节。", [6, 7, 8]),
        S("找到 list2 的尾巴", "小题用加号，列表自己知道最后在哪；链表要自己走到最后一节，才能在它后面挂东西。",
          "`tail = list2`，`while tail.next:` 就 `tail = tail.next`，停下时 `tail` 就是最后一节。", [10, 11, 12]),
        S("交出火车头、装盒子", "原题要交出接好的火车头，还要写在 LeetCode 的盒子里。",
          "火车头没被拆，直接 `return list1`；整段放进 `class Solution:` 的 `mergeInBetween` 里。", [1, 2, 14]),
    ],
    end="合起来：走到缺口前面的 `before`、缺口后面的 `after`，让 `before` 挂上 `list2`，再走到 `list2` 的尾巴挂上 `after`，就和小题的切片拼接一样了。")

D['zt-linked-list-components'] = dict(
    start="热身小题的 `wanted = set(nums)` 原题照样用；小题的 `parts` 就是原题的 `components`，每找到一段的结尾就 `components += 1`，最后交出它。",
    base=[3, 4, 8, 10],
    steps=[
        S("下标换成节点往后走", "小题是列表，用下标 `i` 一格格看；原题是链表，没有下标，只能从 `head` 一个个往后走。",
          "`node = head` 从头出发，`while node:` 一直走，每轮最后 `node = node.next` 走到下一个。", [5, 6, 9]),
        S("判断式子换成节点说法", "小题看的是 `values[i]` 和后面的 `values[i + 1]`；链表要换一种说法拿这两个值。",
          "自己是 `node.val`，后面那个是 `node.next.val`，「是最后一个」变成 `node.next is None`，式子的样子和小题一模一样。", [7]),
        S("装进 LeetCode 的盒子", "LeetCode 规定答案要写在 `Solution` 这个盒子里，方法名叫 `numComponents`。",
          "把代码放进 `class Solution:` 的 `numComponents` 里，照着写就行。", [1, 2]),
    ],
    end="合起来：把 `nums` 放进集合，从头走链表，碰到自己在集合里、后面没了或不在集合里的节点，就是一段的结尾，段数加 1，最后交出段数。")

D['zt-linked-list-random-node'] = dict(
    start="热身小题的 `values = []` 就是原题的 `self.values = []`，都准备一个空列表等着抄值；手指 `node = head` 也一样从第一节出发。",
    base=[6, 7],
    steps=[
        S("换成真的链表节点", "小题的链表是两排数，用 `nxt[node]` 找下一节，`-1` 表示没了；原题是真的节点，自己带着值和下一节。",
          "停的条件改成 `while node:`，抄值用 `self.values.append(node.val)`，往后走用 `node = node.next`。", [8, 9, 10]),
        S("装进会记东西的盒子", "原题是设计题：盒子造好时就把链表抄好存起来，以后每次抽奖都用这一份。",
          "`class Solution:` 里写 `def __init__(self, head: ListNode | None):`，抄好的列表放在 `self.values` 里，盒子自己记着。", [3, 5]),
        S("每次随机挑一个", "小题抄完就交出整个列表；原题要每次随机交出一个值，每个机会一样大。",
          "先 `import random` 拿来随机工具，`getRandom` 里写 `return random.choice(self.values)`，从列表里随便挑一个。", [1, 12, 13]),
    ],
    end="合起来：盒子造好时用小题的办法把链表的值一个个抄进 `self.values`，之后每次 `getRandom` 就从列表里随便挑一个交出去。")

D['zt-find-the-minimum-and-maximum-number-of-nodes-between-critical-points'] = dict(
    start="热身小题判断山尖、山谷的式子原题照样用：小题的 `mid`、`left`、`right` 换成 `current.val`、`prev.val`、`after.val`，算出 `is_peak`、`is_valley`，有一个成立就是关键点。",
    base=[11, 12, 13],
    steps=[
        S("三根手指走链表", "小题用下标 `i` 一下拿到左右邻居；链表没有下标，只能一个个往后走。",
          "用 `prev = head`、`current = head.next`、`after = current.next` 三根手指，`while current.next:` 走到倒数第二个；每轮三根手指都往后挪一步，`index` 记位置号。", [6, 7, 8, 9, 10, 19, 20, 21]),
        S("只记第一个和最新的", "小题把所有关键点下标都放进 `spots`；原题只要距离，不用全记，记住第一个和最新的就够了。",
          "`first_index`、`last_index` 先放 -1；第一次找到写进 `first_index = index`，每次找到都 `last_index = index`。", [3, 4, 14, 15, 16, 18]),
        S("挨着的两个算最近距离", "最近的两个关键点一定是挨着的，每找到一个新的，就和上一个比一比。",
          "`min_gap = 10**9` 先放很大的数；不是第一个时，`min_gap = min(min_gap, index - last_index)`。", [5, 17]),
        S("交出最近和最远", "原题要交出两个距离；关键点不到两个时要交出 [-1, -1]。",
          "`first_index == last_index` 就是不到两个，`return [-1, -1]`；不然最远是最后一个减第一个，`return [min_gap, last_index - first_index]`。", [22, 23, 24]),
        S("装进 LeetCode 的盒子", "LeetCode 规定答案要写在 `Solution` 这个盒子里，方法名叫 `nodesBetweenCriticalPoints`。",
          "把代码放进 `class Solution:` 的 `nodesBetweenCriticalPoints` 里，照着写就行。", [1, 2]),
    ],
    end="合起来：三根手指在链表上走，用小题的式子找关键点，只记第一个和最新的、顺手更新最近距离，最后最远就是最后一个减第一个，不到两个就交 [-1, -1]。")

D['zt-remove-zero-sum-consecutive-nodes-from-linked-list'] = dict(
    start="热身小题的本子 `last` 就是原题的 `last_node_with_sum`，都记「总和 → 最后出现在哪」。两遍都让 `running` 从 0 开始一路加，第一遍把总和记进本子，这几行和小题一样。",
    base=[5, 8, 9, 11, 14],
    steps=[
        S("下标 -1 换成假头", "小题把总和 0 先记在 -1，好让开头加起来是 0 的一段也能删掉；链表没有 -1 这个位置。",
          "做一个值为 0 的假头 `dummy = ListNode(0, head)`，本子 `last_node_with_sum = {}` 先空着，两遍都从 `node = dummy` 开始走，走到假头就会记下总和 0。最后交出 `dummy.next`。", [3, 4, 6, 12, 17]),
        S("下标换成节点往后走", "小题用下标 `i` 一格格走；链表没有下标，要顺着节点往后走。",
          "两遍都用 `while node:` 走，每轮最后 `node = node.next` 走到下一个节点。", [7, 10, 13, 16]),
        S("直接改链子跳过", "小题把留下的数抄进新列表 `result`，再跳到 `last[running] + 1`；链表不用抄，直接改连线就行。",
          "`node.next = last_node_with_sum[running].next`：把下一个接到同样总和最后出现的节点后面，中间加起来是 0 的那段就掉出去了。", [15]),
        S("装进 LeetCode 的盒子", "LeetCode 规定答案要写在 `Solution` 这个盒子里，方法名叫 `removeZeroSumSublists`。",
          "把代码放进 `class Solution:` 的 `removeZeroSumSublists` 里，照着写就行。", [1, 2]),
    ],
    end="合起来：接上假头，第一遍记下每个总和最后出现的节点，第二遍再算总和，每到一个节点就把它直接接到同总和最后那个节点后面，和为 0 的段全被跳过。")

D['zt-binary-search-tree-to-greater-sum-tree'] = dict(
    start="热身小题的 `running_sum` 就是原题的 `running_sum`：先是 0，每走到一个值就 `running_sum += node.val`，再把这里改成 `running_sum`，和小题从右往左加一模一样。",
    base=[3, 9, 10],
    steps=[
        S("用小帮手走遍整棵树", "小题是一排数，用 `for` 从右往左走；原题是一棵树，要用小帮手一层层走进去。",
          "写小帮手 `visit(node)`：碰到空的 `if node is None:` 就 `return` 回去；从树根 `visit(root)` 开始走。", [4, 6, 7, 12]),
        S("按右、自己、左的顺序走", "二叉搜索树右边的值都比自己大，左边都比自己小；要从大到小走，才像小题从右往左。",
          "先 `visit(node.right)` 把大的都加完，再加自己、改自己，最后 `visit(node.left)`。", [8, 11]),
        S("让小帮手改外面的和", "`running_sum` 写在小帮手外面，小帮手里直接改它，Python 会以为是一个新的名字。",
          "在小帮手开头写 `nonlocal running_sum`，说清楚改的就是外面那个。", [5]),
        S("在原树上改、装盒子", "小题抄一份新的 `answer` 来改；原题直接改树上的节点，还要写在 LeetCode 的盒子里。",
          "改完交出原来的树根 `return root`；整段放进 `class Solution:` 的 `bstToGst` 里。", [1, 2, 13]),
    ],
    end="合起来：按「右、自己、左」走遍二叉搜索树，值就从大到小出来，一路用 `running_sum` 累加，再把每个节点改成这个和，最后交出树根。")

for pid, d in D.items():
    obj = {'id': pid, 'start': d['start'], 'base': d['base'], 'steps': d['steps'], 'end': d['end']}
    with open(os.path.join(OUT, pid + '.json'), 'w', encoding='utf-8') as f:
        json.dump(obj, f, ensure_ascii=False, indent=1)
print(len(D))
