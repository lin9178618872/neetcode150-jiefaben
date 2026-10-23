import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'evo')

def S(title, why, how, lines):
    return {'title': title, 'why': why, 'how': how, 'lines': lines}

BOX = '装进 LeetCode 的盒子'
D = []

D.append(dict(id='zt-minimum-operations-to-convert-all-elements-to-zero',
 start='小题的 `x` 就是原题的 `number`。盘子 `stack`、一个个看数、比它大的盘子先弹走、要放新盘子时 `stack.append` 放上去，这几行和小题一模一样。',
 base=[3, 5, 6, 7, 10, 11],
 steps=[
  S('数一数不能搭便车的', '小题交出一排 True/False；原题只要一个数：最少几次。搭不上便车的数，每个都得单独花一次操作。',
    '不要 `answer` 了，换成计数器 `operations = 0`。要放新盘子时，说明前面没有同伴，正是小题里 False 的时候，就在那里加一句 `operations += 1`。', [4, 12]),
  S('遇到 0 跳过', '小题全是正数；原题多了 0。0 本来就是 0，不用操作，也不该放进盘子。',
    '弹完盘子后加 `if number == 0:` 和 `continue`，直接看下一个。0 比谁都小，会把盘子全弹走，正好说明 0 两边的数被隔开了。', [8, 9]),
  S(BOX, '原题要交出总次数，还要写在 LeetCode 规定的盒子里。',
    '最后 `return operations` 交出次数；整段放进 `class Solution:` 的 `minOperations` 里，参数前面多一个 `self`。', [1, 2, 13]),
 ],
 end='合起来：从左往右看数，比它大的盘子弹走；遇到 0 只弹不算；前面没有一样的同伴就放上新盘子、次数加 1，最后交出次数——这就是原题的解法。'))

D.append(dict(id='zt-parsing-a-boolean-expression',
 start='小题的 `op` 就是原题的 `operator`，小题的集合 `values` 原题也有。判断「非、与、或」的那几行一模一样，只是小题直接 `return`，原题先把答案存进 `result`。',
 base=[14, 15, 16, 17, 18, 19],
 steps=[
  S('一个字一个字叠上去', '小题直接给好运算符和一排值；原题给的是一整串字，括号里还能套括号，要自己读。',
    '准备一摞盘子 `stack = []`，用 `for ch in expression` 一个字一个字读；不是右括号（`if ch != \')\':`）就 `stack.append(ch)` 叠上去，再 `continue` 读下一个。', [3, 4, 7, 8, 9]),
  S('跳过左括号和逗号', '左括号和逗号只是用来隔开的，算的时候用不着，叠上去反而碍事。',
    '一读到就跳过：`if ch in \'(,\':` 然后 `continue`。这样盘子上只有 t、f 和运算符。', [5, 6]),
  S('读到右括号就拿下一层', '小题的 `vals` 和 `op` 是现成的；原题要从盘子上拿：右括号一来，最里面这一层就齐了。',
    '先 `values = set()`，再 `while stack[-1] in \'tf\':` 一直 `values.add(stack.pop())` 拿值；值拿完，下面那个就是运算符：`operator = stack.pop()`。然后用小题那几行算。', [10, 11, 12, 13]),
  S('结果叠回去', '算完的这一层，对外面那层括号来说，只是一个普通的 t 或 f。',
    '把答案 `stack.append(result)` 叠回盘子，外面那层读到它的右括号时，会把它当成自己的一个值拿下来。', [20]),
  S(BOX, '原题要交出真或假，还要写在 LeetCode 规定的盒子里。',
    '全部读完，盘子里只剩一个值：`return stack[0] == \'t\'` 交出真假；整段放进 `class Solution:` 的 `parseBoolExpr` 里。', [1, 2, 21]),
 ],
 end='合起来：一个字一个字读，跳过左括号和逗号，别的都叠上去；读到右括号就拿下这层的值和运算符，用小题算出 t 或 f 再叠回去，最后看剩下的那个——这就是原题解法。'))

D.append(dict(id='zt-minimum-string-length-after-removing-substrings',
 start='小题的盘子 `stack`、`for ch in s` 一个个看、配上就 `stack.pop()` 拿走、配不上就 `stack.append(ch)` 叠上去、最后 `return len(stack)`，和原题一模一样。',
 base=[3, 4, 6, 7, 8, 9],
 steps=[
  S('多一种能删的 CD', '小题只能删 "AB"；原题还能删 "CD"，两种都要认出来。',
    '把判断里的 `== \'AB\'` 改成 `in ("AB", "CD")`：最上面的字母和 `ch` 拼起来是这两个里的一个，就删掉。删完下面露出来的字母还能接着配对，栈正好管这件事。', [5]),
  S(BOX, 'LeetCode 规定答案要写在 `Solution` 这个盒子里，方法名叫 `minLength`。',
    '把代码搬进 `class Solution:` 里，函数名改成 `minLength`，参数前面多一个 `self`，照着写就行。', [1, 2]),
 ],
 end='合起来：一个个字母叠上去，最上面的和新来的拼成 "AB" 或 "CD" 就一起删掉，最后剩几个盘子就是最短长度——这就是原题解法。'))

D.append(dict(id='zt-design-a-stack-with-increment-operation',
 start='小题拿一次的三步就是原题 `pop` 的后半段：`bonus = extra.pop()` 拿欠条，`if extra:` 就把欠条交给下面那个，再拿数加上 `bonus`。小题的 `nums`、`extra` 就是原题的 `self.stack`、`self.extra`。',
 base=[16, 17, 18, 19],
 steps=[
  S('数和欠条存在栈身上', '小题的数和欠条是一下子给好的；原题要造一个能一直用的栈，数和欠条都要存在栈自己身上。',
    '写 `class CustomStack:`，在 `__init__` 里准备 `self.stack = []` 和 `self.extra = []`，再用 `self.max_size = maxSize` 记住最多放几个。', [1, 3, 4, 5, 6]),
  S('一次只拿一个', '小题一口气拿光；原题每叫一次 `pop` 只拿一个，而且栈空了要交出 -1。',
    '把拿一次的几行放进 `def pop(self) -> int:`，不要 `while` 了；前面加 `if not self.stack:` 就 `return -1`；拿到的数直接 `return` 交出去，不用放进 `out`。', [13, 14, 15]),
  S('能放新数', '小题的数是现成的；原题还要能往上放数，放满了就不放。',
    '写 `def push`：`if len(self.stack) < self.max_size:` 才 `self.stack.append(x)`，同时 `self.extra.append(0)`，新数还什么都不欠。', [8, 9, 10, 11]),
  S('自己写欠条', '小题的欠条是给好的；原题要自己写，而且不能把底下 k 个数一个个加，太慢。',
    '写 `def increment`：栈里有数 `if self.stack:` 时，算出要加的最上面那个位置 `top = min(k, len(self.stack)) - 1`，只在 `self.extra[top] += val` 记一笔，拿的时候会一路往下传。', [21, 22, 23, 24]),
 ],
 end='合起来：放数时欠条从 0 开始，加数时只在一个位置记欠条，拿数时把欠条交给下面那个、再加上欠的交出去——这就是原题的整个栈。'))

D.append(dict(id='zt-validate-stack-sequences',
 start='小题的 `i` 就是原题的 `pop_index`，都指着下一个该拿走的数。「最上面对上就一直拿」的 `while`、`stack.pop()`、往后挪一格，和小题一样。',
 base=[4, 7, 8, 9],
 steps=[
  S('一边放一边拿', '小题的盘子是现成的一摞；原题要按 `pushed` 一个个放上去，而且每放一个都可能马上要拿。',
    '从空盘子 `stack = []` 开始，`for value in pushed` 每次 `stack.append(value)` 放一个，紧接着做一遍小题的 `while`。盘子里还有，说明还没拿够，所以不用再看 `i < len(popped)`。', [3, 5, 6]),
  S('看盘子空没空', '小题交出拿走了几个；原题问这个拿走的顺序能不能做到。',
    '全部放完后，`return not stack`：盘子全拿光了，说明每个数都按顺序拿走了，交出真；还剩着就交出假。', [10]),
  S(BOX, 'LeetCode 规定答案要写在 `Solution` 这个盒子里，方法名叫 `validateStackSequences`。',
    '把代码搬进 `class Solution:` 里，用 `validateStackSequences` 当名字，参数前面多一个 `self`，照着写就行。', [1, 2]),
 ],
 end='合起来：按顺序一个个放上盘子，每放一个就做一遍小题：最上面对上就一直拿；全放完盘子空了就做得到——这就是原题解法。'))

D.append(dict(id='zt-maximum-subarray-min-product',
 start='小题的卡片 `stack` 原题也有：`start = i` 先从自己开始，`while stack and stack[-1][1] >= number:` 收卡片，`stack.append((start, number))` 放新卡片，这几行一模一样。',
 base=[7, 9, 10, 13],
 steps=[
  S('收卡片时算一段', '小题只要每个数往左能伸到哪；原题要「最小数 × 段和」。卡片被收走时，它往右也伸不动了，这一段就定下来了。',
    '收卡片改成 `start, smallest = stack.pop()`，把最小数也拿出来；段和是 `prefix[i] - prefix[start]`，先 `best = 0`，再 `best = max(best, smallest * (prefix[i] - prefix[start]))` 留大的。', [6, 11, 12]),
  S('前缀和一减出段和', '上一步要算一段的和。每次都把这段的数一个个加，太慢了。',
    '先做前缀和：`prefix = [0]`，`for number in nums` 每次 `prefix.append(prefix[-1] + number)`。这样任何一段的和，两个前缀和一减就出来。', [3, 4, 5]),
  S('结尾补一个 0', '走到最后，还留在盘子上的卡片没被收走，它们管的段就没算。',
    '改成 `for i, number in enumerate(nums + [0]):`。最后的 0 比谁都小，会把卡片全收走、全算完。小题的 `answer` 也用不着了。', [8]),
  S('取余、装盒子', '原题要交出最大值除以 10 的 9 次方加 7 的余数，还要写在 LeetCode 的盒子里。',
    '比完大小最后才取余：`return best % (10**9 + 7)`；整段放进 `class Solution:` 的 `maxSumMinProduct` 里。', [1, 2, 14]),
 ],
 end='合起来：先算前缀和；再用小题的卡片一个个往左伸，卡片被收走时，它管的一段就定了，用「最小数 × 段和」更新最大值；结尾补 0 收走全部，最后取余——这就是原题解法。'))

D.append(dict(id='zt-remove-all-occurrences-of-a-substring',
 start='小题的盘子 `kept`、`for letter in s` 一个个看、先 `kept.append(letter)` 叠上去、最后 `return \'\'.join(kept)` 连成一串，和原题一模一样。',
 base=[3, 5, 6, 9],
 steps=[
  S('换成任意的 part', '小题要删的固定是 "abc"，正好 3 个字母；原题要删的 `part` 是给的，长短不一定。',
    '先用 `size = len(part)` 量出长度，把小题里的 `3` 换成 `size`、`\'abc\'` 换成 `part`；再加一句 `len(kept) >= size`，盘子够这么多个才去比。', [4, 7, 8]),
  S(BOX, 'LeetCode 规定答案要写在 `Solution` 这个盒子里，方法名叫 `removeOccurrences`。',
    '把代码搬进 `class Solution:` 里，用 `removeOccurrences` 当名字，参数前面多一个 `self`，再多收一个 `part`。', [1, 2]),
 ],
 end='合起来：一个个字母叠上盘子，最上面 `size` 个拼成 `part` 就整段删掉，下面露出来的还能和后面的再拼，最后把剩下的连起来——这就是原题解法。'))

D.append(dict(id='zt-create-maximum-number',
 start='小题的 `pick` 原题原样搬了进来，当成小帮手：从一排数字里按顺序挑 `count` 个，栈顶比新数字小又还能扔，就扔掉。',
 base=[3, 4, 5, 6, 7, 8, 9, 10, 11],
 steps=[
  S('把两串合成一串', '原题有两排数字，各挑出一串后，要合成一串最大的，两串各自的前后顺序都不能变。',
    '写小帮手 `merge(first, second)`：`while first or second` 每次比一比剩下的整串谁大 `first > second`，从大的那串 `pop(0)` 拿最前面的放进 `result`。比整串是因为开头一样大时要看后面。', [13, 14, 15, 16, 17, 18]),
  S('每种分法都试一遍', '一共挑 `k` 个，可不知道第一排挑几个最好，只能都试一下。',
    '`count1` 从 `max(0, k - len(nums2))` 试到 `min(k, len(nums1))`，两排各 `pick` 一串再 `merge` 成 `candidate`，先 `best = []`，再 `best = max(best, candidate)` 留大的。', [20, 21, 22, 23]),
  S(BOX, '原题要交出最大的那串，还要写在 LeetCode 规定的盒子里。',
    '最后 `return best`；两个小帮手和这些代码都放进 `class Solution:` 的 `maxNumber` 里。', [1, 2, 24]),
 ],
 end='合起来：每种分法都试：两排各用小题的 `pick` 挑出最大的一串，再用 `merge` 合成一串，和目前最大的比，留下最大的——这就是原题解法。'))

D.append(dict(id='zt-smallest-substring-with-identical-characters-i',
 start='小题把 `s` 切成一段段的 `runs` 那几行，原题原样留着（`len(s)` 换成了 `n`）；小题用 `sum` 一下加完要翻的次数，原题拆成 `flips = 0` 再 `for run in runs` 一段段加。',
 base=[10, 11, 12, 13, 14, 15, 16, 17, 18, 22, 23, 24],
 steps=[
  S('二分猜 limit', '小题直接告诉你 `limit`；原题不知道最长段该是多少，要自己找出最短能做到的那个。',
    '`low, high = 2, n` 定范围，每次猜中间 `limit = (low + high) // 2`，用小题算出 `flips`；`flips <= numOps` 就 `high = limit` 试更短，否则 `low = limit + 1`，最后 `return low`。', [19, 20, 21, 25, 26, 27, 28, 29]),
  S('答案是 1 要单独算', '最长段是 1 时，翻过的字符会和旁边一段粘在一起，小题的算法不准：比如 "0110"，小题说翻 1 次，其实要翻 2 次。',
    '先数和 0101… 有几处不同：`if int(ch) != i % 2:` 就 `mismatch += 1`；变成 1010… 要翻 `n - mismatch` 个，`min(mismatch, n - mismatch) <= numOps` 就 `return 1`。', [3, 4, 5, 6, 7, 8, 9]),
  S(BOX, 'LeetCode 规定答案要写在 `Solution` 这个盒子里，方法名叫 `minLength`。',
    '把代码搬进 `class Solution:` 里，用 `minLength` 当名字，参数前面多一个 `self`，再收 `s` 和 `numOps`。', [1, 2]),
 ],
 end='合起来：先看能不能翻成一个隔一个，能就交出 1；不能就把字符串切成一段段，二分猜最长段，用小题算要翻几次，够用就试更短的——这就是原题解法。'))

D.append(dict(id='zt-smallest-substring-with-identical-characters-ii',
 start='小题数和 0101… 有几处不同的几行，原题一模一样：`mismatches = 0`，`for i, ch in enumerate(s)`，`if int(ch) != i % 2:` 就加 1。',
 base=[4, 5, 6, 7],
 steps=[
  S('够翻就交出 1', '小题交出要翻几个；原题问最长一段最短能多长。翻的次数够，就能一个隔一个，最长段只有 1。',
    '先 `n = len(s)`，把小题最后那句改成判断 `min(mismatches, n - mismatches) <= numOps`，够就 `return 1`。', [3, 8, 9]),
  S('切成一段段', '不够翻时最长段至少是 2，这时要看原来每段连着相同的字符有多长。',
    '`runs = []`、`count = 1`，`for i in range(1, n)` 每次和前一个比：一样就 `count += 1`，不一样就 `runs.append(count)` 再 `count = 1`；最后补一句 `runs.append(count)`。', [10, 11, 12, 13, 14, 15, 16, 17, 18]),
  S('二分猜最长段', '最长段能做到几，要自己猜：猜得越短，要翻的越多。',
    '`low = 2`、`high = max(runs)`，猜中间 `middle`，每段要翻 `run // (middle + 1)` 次，加起来是 `flips`；`flips <= numOps` 就 `high = middle`，否则 `low = middle + 1`。', [19, 20, 21, 22, 23, 24, 25, 26, 27, 28]),
  S(BOX, 'LeetCode 规定答案要写在 `Solution` 这个盒子里，方法名叫 `minLength`。',
    '把代码搬进 `class Solution:` 里，用 `minLength` 当名字，参数前面多一个 `self`，再收 `s` 和 `numOps`。', [1, 2]),
 ],
 end='合起来：先用小题算翻成一个隔一个要几次，够就交出 1；不够就切成一段段，二分猜最长段、算要翻几次，够用就试更短的——这就是原题解法。'))

D.append(dict(id='zt-find-smallest-letter-greater-than-target',
 start='小题的 `nums`、`x` 就是原题的 `letters`、`target`，字母也能比大小。二分的几行一模一样，只是原题把 `left, right = 0, len(nums)` 拆成了两行。',
 base=[3, 4, 5, 6, 7, 8, 9, 10],
 steps=[
  S('找不到就绕回第一个', '小题找不到时交出 `len(nums)`；原题要交出一个字母，一个都比不过时，要绕回第一个字母。',
    '交出 `letters[left % len(letters)]`：`left` 等于长度时，除以长度的余数是 0，正好变成第一个字母；别的时候余数就是 `left` 自己。', [11]),
  S(BOX, 'LeetCode 规定答案要写在 `Solution` 这个盒子里，方法名叫 `nextGreatestLetter`。',
    '把代码搬进 `class Solution:` 里，用 `nextGreatestLetter` 当名字，参数前面多一个 `self`，照着写就行。', [1, 2]),
 ],
 end='合起来：用小题的二分找到第一个比目标大的字母的位置 `left`，再用取余绕一圈，找不到就交出第一个字母——这就是原题解法。'))

D.append(dict(id='zt-sell-diminishing-valued-colored-balls',
 start='小题的 `total` 就是原题的 `money`：一种颜色一种颜色看，`if count > line:` 就用「(首 + 尾) × 个数 ÷ 2」把高出水位线的球钱一下加完，这几行一模一样。',
 base=[14, 16, 17, 18],
 steps=[
  S('二分找水位线', '小题告诉你 `line`；原题只说卖 `orders` 个。线越低卖得越多，要找最低的、高出的球又不超过 `orders` 个的线。',
    '`low = 0`、`high = max(inventory)`，猜 `mid`，用 `sum` 数出高出 `mid` 的球有几个 `sold`；`sold <= orders` 就 `high = mid`，否则 `low = mid + 1`；最后 `line = low`。', [4, 5, 6, 7, 8, 9, 10, 11, 12, 13]),
  S('补卖还差的几个', '高出水位线的球可能还不够 `orders` 个，差的那几个只能从正好在水位线上的颜色里卖，每个卖 `line` 元。',
    '先 `sold = 0`，算钱时顺手 `sold += count - line` 数一数卖了几个；最后 `money += (orders - sold) * line` 补上差的。', [15, 19, 20]),
  S('取余、装盒子', '钱可能特别多，题目要求对 `MOD` 取余，还要写在 LeetCode 的盒子里。',
    '先写好 `MOD = 10 ** 9 + 7`，最后 `return money % MOD`；整段放进 `class Solution:` 的 `maxProfit` 里。', [1, 2, 3, 21]),
 ],
 end='合起来：先二分找最低的水位线，再用小题把高出的球钱一下算完，还差的几个按水位线的价钱补上，最后取余——这就是原题解法。'))

D.append(dict(id='zt-maximum-number-of-alloys',
 start='小题的二分原题也有：`while low < high:`，猜 `mid = (low + high + 1) // 2`，钱够就 `low = mid`，不够就 `high = mid - 1`，这几行一模一样。',
 base=[7, 8, 13, 14, 15],
 steps=[
  S('好几种金属的钱加起来', '小题只有一种金属；原题一台机器要好几种，每种都可能要买，钱要加起来再和预算比。',
    '猜 `mid` 份时先 `money = 0`，`for need, have, price in zip(machine, stock, cost):` 把每种缺的钱 `money += max(0, need * mid - have) * price` 加起来，再 `if money <= budget:`。', [9, 10, 11, 12]),
  S('上边界换一下', '小题的上边是 `have + budget`；原题有好几种存货，份数不会超过最少的那种存货加预算。',
    '下边还是 `low = 0`，上边改成 `high = min(stock) + budget`，用 `min` 挑最少的存货。', [5, 6]),
  S('每台机器都试一遍', '原题有好几台机器，只能用一台，可不知道哪台做得最多。',
    '先 `best = 0`，`for machine in composition:` 每台机器都做一遍二分，做完 `best = max(best, low)` 留最多的。', [3, 4, 16]),
  S(BOX, '原题要交出最多的份数，还要写在 LeetCode 规定的盒子里。',
    '最后 `return best`；整段放进 `class Solution:` 的 `maxNumberOfAlloys` 里，参数前面多一个 `self`。', [1, 2, 17]),
 ],
 end='合起来：每台机器都二分猜份数，猜一个就把各种金属缺的钱加起来和预算比，够就猜多点，不够就猜少点，最后留下所有机器里最多的——这就是原题解法。'))

D.append(dict(id='zt-maximize-active-section-with-trade-ii',
 start='小题记每块 0 有多长的 `sizes` 那几行、相邻两块加起来的 `pair`、数 1 的 `s.count(\'1\')`，原题都原样留着（数出的 1 存进 `ones`）。',
 base=[4, 6, 7, 8, 9, 10, 11, 13, 15],
 steps=[
  S('记下每块 0 在哪', '原题每次只问一小段，要知道每块 0 从哪开始、到哪结束，才能找出哪些块在这段里。',
    '多一个 `starts = []`，新的一块开头时 `starts.append(i)`；再算出每块的结尾 `ends = [starts[k] + sizes[k] - 1 for k in range(len(starts))]`。', [5, 12, 14]),
  S('找段里第一块和最后一块', '原题有很多个问题，每个问题先要知道这段里是哪几块 0。',
    '`for left, right in queries:` 一个个回答，用 `bisect_left(ends, left)` 找第一块 `first`，`bisect_right(starts, right) - 1` 找最后一块 `last`；开头要借来 `bisect` 工具。', [1, 22, 23, 24, 25]),
  S('两头的块被剪短', '段两头的 0 块可能只露出一部分，不能直接用整块的长度。',
    '`best = 0`，`if last > first:` 才能做；`head`、`tail` 是两头露在段里的长度，只有两块就是 `head + tail`，否则两头各配旁边一整块，取大的；最后 `answer.append(ones + best)`。', [26, 27, 28, 29, 30, 34]),
  S('中间的用倍增表查', '中间完整的相邻两块就是小题的 `pair`，可每个问题都把它扫一遍太慢了。',
    '先做倍增表 `table = [pair]`，每加一层 `step *= 2`，新一格取 `max(prev[k], prev[k + step])`，一格管的个数翻倍；查的时候算出 `level`，用这一层的两格盖住整段，取最大的。', [16, 17, 18, 19, 20, 21, 31, 32, 33]),
  S(BOX, '原题要交出每个问题的答案，还要写在 LeetCode 规定的盒子里。',
    '先准备 `answer = []`，最后 `return answer`；整段放进 `class Solution:` 的 `maxActiveSectionsAfterTrade` 里。', [2, 3, 35]),
 ],
 end='合起来：先记下每块 0 的起点、长度、结尾，算好 `pair` 和倍增表；每个问题用二分找出第一块和最后一块，两头单独算，中间查表，取最大加上原来的 1——这就是原题解法。'))

D.append(dict(id='zt-kth-smallest-product-of-two-sorted-arrays',
 start='小题的 `count_at_most` 原题也有：`total = 0`，`for first in nums1` 一个个拿，正数时 `total += bisect.bisect_right(nums2, limit // first)`，最后交出 `total`，和小题一样。',
 base=[1, 6, 7, 9, 15],
 steps=[
  S('负数和 0 也要数', '小题的 `nums1` 全是正数；原题有负数和 0。乘负数大小会翻过来，要数右边那一段；乘 0 都是 0。',
    '正数照旧放在 `if first > 0:` 下面；`elif first < 0:` 时向上取整算出 `smallest_ok`，用 `bisect.bisect_left` 数右边那一段；是 0 时 `elif limit >= 0:` 就 `total += len(nums2)`。', [8, 10, 11, 12, 13, 14]),
  S('二分猜答案', '小题给你 `limit` 让你数个数；原题要找第 `k` 小的乘积，得自己猜。',
    '在 `low = -10 ** 10` 和 `high = 10 ** 10` 之间猜 `middle`；`count_at_most(middle) >= k` 说明答案不比它大，`high = middle`；否则 `low = middle + 1`；最后 `return low`。', [17, 18, 19, 20, 21, 22, 23, 24, 25]),
  S(BOX, 'LeetCode 规定答案写在 `Solution` 盒子里；小帮手放进方法里面，两排数直接从外面拿。',
    '写 `class Solution:` 和 `kthSmallestProduct`，小帮手改成 `def count_at_most(limit):`，只收一个 `limit`，`nums1`、`nums2` 用外面的。', [3, 4, 5]),
 ],
 end='合起来：二分猜一个乘积，用小题（加上负数和 0 的情况）数一数不超过它的乘积有几个，够 `k` 个就往小猜，不够就往大猜，最后碰到的就是第 `k` 小——这就是原题解法。'))

for d in D:
    with open(os.path.join(OUT, d['id'] + '.json'), 'w', encoding='utf-8') as f:
        json.dump(d, f, ensure_ascii=False, indent=1)
print(len(D))
