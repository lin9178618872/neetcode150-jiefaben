import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'evo')

def S(title, why, how, lines):
    return {'title': title, 'why': why, 'how': how, 'lines': lines}

D = []

D.append({
 'id': 'zt-design-auction-system',
 'start': '小题的 while 循环就是原题 `getHighestBidder` 的后半段：看堆顶 `heap[0]`，对上账本就交出 `-user`，对不上就 `heappop` 扔掉，扔光了交 -1。小题的账本叫 `real`，原题叫 `self.bid_of`。',
 'base': [1, 22, 23, 25, 26, 27],
 'steps': [
  S('很多商品，钥匙变成一对', '小题只有一件商品，账本只记用户；原题有很多商品，同一个用户可以给好几件商品出价。',
    '真账本 `self.bid_of` 用 `(userId, itemId)` 这一对当钥匙；每件商品配一个堆，放在 `self.heap_of` 里。查账本就写成 `self.bid_of.get((-user, itemId))`。', [7, 8, 21, 24]),
  S('出价就丢一张纸条', '小题的纸条一开始就全给好了；原题的纸条是用户一次次出价才来的。',
    '`addBid` 里先在账本写下 `self.bid_of[(userId, itemId)] = bidAmount`，再用 `heappush` 往这件商品的堆里丢一张 `(-bidAmount, -userId)`，和小题的 `(-price, -user)` 一样带负号。', [10, 11, 12]),
  S('改价撤价只改账本', '小题的过期纸条是现成的；原题的过期纸条是用户改价、撤价造出来的。',
    '`updateBid` 直接请 `self.addBid(userId, itemId, newAmount)` 帮忙；`removeBid` 只做 `del self.bid_of[(userId, itemId)]`。旧纸条留在堆里不管，查的时候对不上账本就会被扔掉。', [14, 15, 17, 18]),
  S('装进拍卖本的盒子', '原题是设计题，要写成 `class AuctionSystem` 这个盒子，查最高价只是它的一个本领。',
    '写 `class AuctionSystem:`，在 `def __init__(self):` 里准备好两本本子；小题的 `highest` 改名叫 `getHighestBidder`，只收一个 `itemId`。', [4, 6, 20]),
 ],
 'end': '合起来：出价、改价都往账本写新价，再往商品的堆里丢一张纸条；撤价只删账本。查最高价时看堆顶，对不上账本的旧纸条扔掉，第一张对上的就是答案。',
})

D.append({
 'id': 'zt-maximum-subarray-sum-after-at-most-k-swaps',
 'start': '小题的「段外的数」原题也叫 `outside`，还排好了队：`cut = len(outside) - k` 后面那几个，就是小题的外援 `helpers`。小题最后加起来的那个和，原题叫 `seated_sum`（坐在长椅上的数的和）。',
 'base': [9, 12, 15, 29],
 'steps': [
  S('每一段都试一遍', '小题直接告诉你段是哪一段；原题要自己挑，所有段里最好的那个才是答案。',
    '`best = max(nums)` 打底；`for left in range(n)` 定左端，`for right in range(left, n)` 让右端一格格长，新进段的叫 `moving`；每段用 `best = max(best, seated_sum)` 留大的。`all_sorted` 先排好备用。', [5, 6, 7, 8, 13, 14, 30]),
  S('找出新来的候选人', '每长一格都像小题那样重新排一遍太慢。候选人是段里的数加外援，数走进段里，候选人名单会变。',
    '用 `cut` 判断：外面不超过 `k` 个，`newcomer = None`；`moving` 本来就是外援，外援空出名额补给 `outside[cut - 1]`；不然 `moving` 自己就是新候选人。再用 `bisect_left` 找到它，`del` 从外面删掉。', [16, 17, 18, 19, 20, 21, 22]),
  S('替补席和多出的座位', '段多一个数，长椅就多一个座位。候选人里没坐下的要有个地方待着，方便很快挑出最大的。',
    '替补席 `spare` 是存负数的堆，一开始放最大的 `k` 个。没新人就 `heappop` 让替补最大的坐下；新人比 `-spare[0]` 小就 `heappushpop` 换人；不然新人自己坐下。坐下的数叫 `gained`。', [10, 11, 23, 24, 25, 26, 27, 28]),
  S('装进 LeetCode 的盒子', 'LeetCode 规定答案写在 `Solution` 盒子里，还要先把堆工具和找位置的工具拿进来。',
    '写上 `import heapq` 和 `import bisect`，把代码放进 `class Solution:` 的 `maxSum` 里，最后 `return best`。', [1, 2, 3, 4, 31]),
 ],
 'end': '合起来：每个左端都让段一格格往右长，每长一格就算出新候选人，用替补席决定谁坐下，`seated_sum` 就是小题那个最大的和，所有段里最大的交出去。',
})

D.append({
 'id': 'zt-minimum-operations-to-halve-array-sum',
 'start': '小题砍最大数的办法原题全都有：数取负放进 `heap`、`heapify` 整理好，`heappop` 拿出最大的 `biggest`，少掉的一半加进 `reduced`，砍完的一半再放回去。',
 'base': [1, 5, 6, 8, 11, 12, 13],
 'steps': [
  S('不知道砍几次', '小题告诉你砍 `t` 次；原题没说砍几次，要一直砍到少掉的够总和的一半，次数要自己数。',
    '先算 `target = sum(nums) / 2`，把 `for _ in range(t)` 换成 `while reduced < target`；准备 `operations = 0`，每砍一次 `operations += 1`。', [7, 9, 10, 14]),
  S('交出次数、装盒子', '小题交出少掉了多少；原题要的是砍了几次，还要写进 LeetCode 的盒子。',
    '最后改成 `return operations`；整段放进 `class Solution:` 的 `halveArray` 里。', [3, 4, 15]),
 ],
 'end': '合起来：一直挑最大的数砍成一半，边砍边数次数，少掉的够了总和的一半就停，交出次数——这就是原题的解法。',
})

D.append({
 'id': 'zt-process-tasks-using-servers',
 'start': '小题挑一台服务器的几行原题一行不差：没空闲就把时间拨到 `busy[0][0]`，忙完的从 `busy` 放回 `free`，再 `heappop` 拿出权重最小的那台 `i`。',
 'base': [1, 7, 13, 14, 15, 16, 17, 18],
 'steps': [
  S('自己做好两个堆', '小题直接给好 `free` 和 `busy`；原题只给每台服务器的权重 `servers`，要自己做。',
    '`free = [(weight, i) for i, weight in enumerate(servers)]` 写成（权重，编号）；一开始没人忙，`busy = []`；时间从 `time = 0` 开始。', [6, 8, 10]),
  S('一个任务一个任务来', '小题只挑一次；原题有一串任务，第 `j` 个任务第 `j` 秒才到。',
    '`for j, duration in enumerate(tasks)` 一个个看。每次先 `time = max(time, j)`：时间不能早于任务到的时候，也不能往回走。然后做一次小题。', [11, 12]),
  S('记下答案、送去干活', '小题挑中就交出；原题挑中的服务器要去干活，忙完才能再用，还要记下答案。',
    '准备 `answer = []`，挑中后 `answer.append(i)`；再 `heapq.heappush(busy, (time + duration, weight, i))`，让它忙到 `time + duration`。', [9, 19, 20]),
  S('装进 LeetCode 的盒子', 'LeetCode 规定答案写在 `Solution` 盒子里，方法名叫 `assignTasks`。',
    '把代码放进 `class Solution:` 的 `assignTasks` 里，所有任务分完后 `return answer`。', [4, 5, 21]),
 ],
 'end': '合起来：任务一个个来，每来一个就定好时间、把忙完的放回空闲堆，挑权重最小的那台，记下编号再送它去忙，最后交出所有编号。',
})

D.append({
 'id': 'zt-seat-reservation-manager',
 'start': '小题的空座位 `free` 就是原题的 `self.free_seats`：都是 1 到 n 排好的列表。预约 `heappop` 拿最小号、退座 `heappush` 放回去，也和小题一模一样。',
 'base': [1, 6, 9, 12],
 'steps': [
  S('拆成三个本领', '小题一次给你所有操作 `ops`，用 for 循环做完；原题是别人一次次来叫，每次只做一件事。',
    '拆成三个方法：`__init__` 准备好空座位，`reserve` 交出最小的号，`unreserve` 把 `seatNumber` 放回去。小题的 for 循环和 `got` 都不要了。', [5, 8, 11]),
  S('装进管理员盒子', '设计题要把三个本领装进同一个盒子，空座位要放在大家都能用到的地方。',
    '写 `class SeatManager:`，把小题的 `free` 改名 `self.free_seats`，挂在 `self` 身上，三个方法都能用。', [3]),
 ],
 'end': '合起来：管理员一开始准备好 1 到 n 的空座位堆，有人预约就拿出最小的号，有人退座就放回去——这就是原题的解法。',
})

D.append({
 'id': 'zt-maximum-total-subarray-value-ii',
 'start': '小题从几排里拿最大 `k` 个的做法原题都有：`heapify` 整理队伍，`for _ in range(k)` 拿 k 次，`heappop` 拿出最大的，`total -= negative` 加上分数。',
 'base': [1, 26, 27, 28, 29, 30],
 'steps': [
  S('每个左端就是一排', '小题的几排数是现成的；原题没有排，要自己看出：同一个左端，右端越往左缩，分数越小，正好从大到小。',
    '每排第一个就是最长的那段，所以 `heap = [(-value(left, n - 1), left, n - 1) for left in range(n)]`，`n` 是数字个数。', [6, 25]),
  S('下一个就是右端缩一格', '小题拿走一个，就放进那排下一个 `rows[r][j + 1]`；原题的下一个是右端缩短一格的那段。',
    '`if right > left:` 还能缩，就 `heapq.heappush(heap, (-value(left, right - 1), left, right - 1))` 放回队伍。', [31, 32]),
  S('现算分数的小帮手', '排没写出来，分数要用的时候现算：一段的最大数减最小数。一个个数过去太慢了。',
    '`value(left, right)` 用两块长度是 2 的几次方的小段盖住整段：算出 `level` 和 `other`，`top` 取两块里大的最大数，`bottom` 取小的最小数，交出 `top - bottom`。', [18, 19, 20, 21, 22, 23]),
  S('先做好倍增表', '`value` 要很快查到「从某处开始、长 2 的几次方」那段的最大和最小数，得先把表做好。',
    '`big` 和 `small` 第 0 层就是 `nums[:]`；`while step * 2 <= n` 一层层做，新格子是两个挨着的旧格子取 `max` 或 `min`，再 `step *= 2`。', [7, 8, 9, 10, 11, 12, 13, 14, 15, 16]),
  S('装进 LeetCode 的盒子', 'LeetCode 规定答案写在 `Solution` 盒子里，方法名叫 `maxTotalValue`。',
    '把代码放进 `class Solution:` 的 `maxTotalValue` 里，挑满 `k` 段后 `return total`。', [4, 5, 33]),
 ],
 'end': '合起来：先做倍增表好现算分数，每个左端当一排、最长的段先进队，拿走一段就把右端缩一格放回去，拿 k 次加起来就是答案。',
})

D.append({
 'id': 'zt-time-to-cross-a-bridge',
 'start': '小题的 `busy` 和 `wait`，就是原题左岸的 `busy_left` 和 `wait_left`；时钟都叫 `clock`。到点的人从 `busy_left` 拿出来、排进桥边队伍，也和小题一样。',
 'base': [1, 9, 11, 13, 14],
 'steps': [
  S('最慢的人先过桥', '小题等的人只比编号，大的先过；原题先比过桥时间之和，大的先过，一样再比编号大的。',
    '排队纸条写成 `(-(time[i][0] + time[i][2]), -i)`，两样都加负号，最慢的就在堆顶。一开始所有人都在左岸 `wait_left` 排队，再 `heapify`。', [6, 7, 15]),
  S('右岸也有两个堆', '工人要过桥去右岸拿箱子，右岸也有人在忙、有人在等。',
    '准备 `wait_right` 和 `busy_right`；右岸拿好箱子的人，也像左岸那样从 `busy_right` 拿出来，排进 `wait_right`。', [8, 10, 16, 17, 18]),
  S('右岸的人先过桥', '小题只有一头有人等；原题桥两头都有人等，规定右岸的人先过。',
    '`if wait_right:` 就拿出右岸最慢的人，`clock += time[i][2]` 带箱子过桥，再放进 `busy_left` 去放箱子，忙到 `clock + time[i][3]`。', [19, 20, 21, 24]),
  S('左岸的人去拿箱子', '右岸没人等时，左岸的人才能空手过去；箱子都有人管了，就不用再派人。',
    '`elif n > 0 and wait_left:` 拿出左岸最慢的人，`clock += time[i][0]` 过桥，`n -= 1`，再放进 `busy_right` 去拿箱子。', [25, 26, 27, 28, 29]),
  S('没人能过就拨时钟', '小题没人等时拨到下一个人到的时刻；原题两岸都有人在忙，要拨到最早忙完的那个。',
    '`else:` 里把 `busy_left` 和 `busy_right` 最早忙完的时刻放进 `next_times`，再 `clock = min(next_times)`。', [30, 31, 32, 33, 34, 35, 36]),
  S('搬完就交答案', '小题等大家都过完桥才停；原题最后一个箱子到左岸就要交出时间，还要装进盒子。',
    '外面用 `while True` 一直做；`if n == 0 and not wait_right and not busy_right:` 就 `return clock`。整段放进 `class Solution:` 的 `findCrossingTime`。', [4, 5, 12, 22, 23]),
 ],
 'end': '合起来：两岸各有忙碌堆和等待堆，每轮先把忙完的人送去排队，右岸先过、左岸再去拿箱子，都过不了就拨时钟，最后一个箱子过桥时交出时间。',
})

D.append({
 'id': 'zt-super-ugly-number',
 'start': '小题合并几排的办法原题都有：卡片放进堆 `heapify`，每次 `heappop` 拿出最小的，和最后一个不一样才接上去。小题的 `out` 就是原题的 `ugly`。',
 'base': [1, 7, 9, 10, 11],
 'steps': [
  S('每个质数就是一排', '小题的几排数是现成的；原题没有排，要自己想：一个质数乘上每个丑数，就是一排从小到大的数。',
    '`ugly = [1]` 先放第一个丑数；每个质数一张卡片 `(prime, prime, 0)`：乘出来的数、质数、乘的是第几个丑数。', [5, 6]),
  S('边找边长出下一个', '小题的下一个是 `lists[r][j + 1]`；原题的排没写出来，下一个是这个质数乘下一个丑数。',
    '卡片往后挪一格，算出 `prime * ugly[index + 1]` 再 `heappush` 放回堆。它乘的那个丑数比刚找到的数小，所以它后面一定已经有数了。', [12]),
  S('找够 n 个就停', '小题把所有数都合完才停；原题的排没有尽头，只要第 `n` 个。',
    '`while heap` 换成 `while len(ugly) < n`，找够了交出 `ugly[-1]`。整段放进 `class Solution:` 的 `nthSuperUglyNumber`。', [3, 4, 8, 13]),
 ],
 'end': '合起来：每个质数一排，排里是它乘上各个丑数；像小题那样每次拿最小的、去掉重复接到 `ugly` 后面，再把那排往后挪，第 n 个就是答案。',
})

D.append({
 'id': 'zt-minimum-cost-to-hire-k-workers',
 'start': '小题一路留下最小 `k` 个的做法，就是原题留下质量最小的 k 个人：存负数的 `heap`，小题的 `total` 原题叫 `quality_sum`，人多了就 `heappop` 请走最大的。',
 'base': [1, 10, 11, 14, 15, 16, 17, 18],
 'steps': [
  S('先按单价排好队', '小题的数直接按顺序走；原题每人有质量和最低工资，要先算单价（最低工资 ÷ 质量），按单价从小到大走。',
    '`zip` 一对对拿，`workers.append((min_wage / work_quality, work_quality))`，再 `workers.sort()`；然后 `for price, work_quality in workers` 一个个请进来。', [6, 7, 8, 9, 13]),
  S('只留最便宜的', '小题交出每一步的和；原题这一组的钱是单价 `price` 乘质量总和，而且只要最少的那个。',
    '`best = float("inf")` 打底；凑满 `k` 个时 `best = min(best, price * quality_sum)`，最后 `return best`。', [12, 19, 20]),
  S('装进 LeetCode 的盒子', 'LeetCode 规定答案写在 `Solution` 盒子里，方法名叫 `mincostToHireWorkers`。',
    '把代码放进 `class Solution:` 的 `mincostToHireWorkers` 里，参数前面多一个 `self`。', [4, 5]),
 ],
 'end': '合起来：工人按单价从小到大请进来，堆里一直留质量最小的 k 个，每凑满 k 个就算单价乘质量总和，留下最少的钱交出去。',
})

D.append({
 'id': 'zt-matchsticks-to-square',
 'start': '小题的回溯小帮手 `place` 原题几乎照搬：放完就 `return True`，放上去试 `place(index + 1)`，不行就拿下来，都不行 `return False`。小题的 `i` 原题叫 `index`。',
 'base': [12, 13, 14, 21, 22, 23, 24, 25, 27],
 'steps': [
  S('两条边变四条', '小题分成两条边，边长 `side` 直接给；原题要拼正方形，四条边，边长要自己算。',
    '`total = sum(matchsticks)`，除不尽 4 就 `return False`，`side = total // 4`；`edges = [0, 0, 0, 0]`，`for edge in range(4)` 四条边轮流试。', [3, 4, 5, 6, 10, 16]),
  S('长火柴先放', '原题火柴可能很多，乱放会试很久；长的先放，走不通能早点发现。',
    '`sticks = sorted(matchsticks, reverse=True)` 从长到短排；最长那根 `sticks[0] > side` 就肯定放不下，直接 `return False`。', [7, 8, 9]),
  S('一样长的边只试一次', '两条边一样长时，火柴放哪条结果都一样，再试一遍是白费力气。',
    '每根火柴准备 `tried = set()`；`length = edges[edge]`，放不下或 `length in tried` 就 `continue`，不然先 `tried.add(length)` 再放上去。', [15, 17, 18, 19, 20]),
  S('装进 LeetCode 的盒子', 'LeetCode 规定答案写在 `Solution` 盒子里，方法名叫 `makesquare`。',
    '把代码放进 `class Solution:` 的 `makesquare` 里，参数是 `matchsticks`。', [1, 2]),
 ],
 'end': '合起来：先算出边长、把火柴从长到短排，再一根根往四条边上放，一样长的边只试一次，放不下就拿下来换，全放完就能拼成正方形。',
})

D.append({
 'id': 'zt-beautiful-arrangement',
 'start': '小题的框架原题都有：开关 `used`、小帮手 `place` 从第 `n` 个位置往前放，位置变成 0 就算 1 种。小题的 `x`、`p`、`total`，原题叫 `number`、`position`、`count`。',
 'base': [3, 5, 6, 7, 8, 9, 11, 12, 13, 14, 16],
 'steps': [
  S('换掉能放的条件', '小题只要数字不坐自己的位；原题要数字和位置号能互相整除才行。',
    '把 `x != p` 换成 `(number % position == 0 or position % number == 0)`，前面还是 `not used[number]` 看它没用过。', [10]),
  S('装进 LeetCode 的盒子', 'LeetCode 规定答案写在 `Solution` 盒子里，方法名叫 `countArrangement`。',
    '把代码放进 `class Solution:` 的 `countArrangement` 里，参数前面多一个 `self`。', [1, 2]),
 ],
 'end': '合起来：从第 n 个位置往前放，每个位置都试没用过、又能和位置号互相整除的数字，放好全部位置就算 1 种，加起来就是答案。',
})

D.append({
 'id': 'zt-maximum-length-of-a-concatenated-string-with-unique-characters',
 'start': '小题点亮字母格子的办法原题照搬：`mask` 从 0 开始，每个字母用 `|=` 点亮一格；用 `&` 看两排格子撞没撞，等于 0 就是没撞。',
 'base': [7, 8, 9, 15],
 'steps': [
  S('每个单词都变成格子', '小题只有两个单词；原题有一串单词，要先把每个单词的格子都算好。',
    '`masks = []` 准备好，`for word in arr` 一个个看，像小题那样点亮格子，再 `masks.append(mask)` 放进去。', [3, 4, 10]),
  S('扔掉自己就撞的单词', '小题说单词自己没有重复字母；原题没这么说，像有两个 a 的单词怎么接都不行。',
    '`len(set(word)) < len(word)` 说明去重后变少了，有重复字母，就 `continue` 跳过它。', [5, 6]),
  S('回溯挑一些单词', '原题不是只问两个能不能接，而是挑一些接起来，要试很多种挑法。',
    '小帮手 `dfs(start, used)` 从 `start` 往后试每个单词，不撞就用 `used | masks[i]` 合起来、从 `i + 1` 接着挑，用 `max` 留最长的，最后 `return best`。从 `dfs(0, 0)` 开始。', [12, 14, 16, 17, 19]),
  S('数亮了几格', '原题要交出长度。接起来的单词没有重复字母，亮了几格就是多长。',
    '`best = used.bit_count()` 先把现在的长度当成最好的。', [13]),
  S('装进 LeetCode 的盒子', 'LeetCode 规定答案写在 `Solution` 盒子里，方法名叫 `maxLength`。',
    '把代码放进 `class Solution:` 的 `maxLength` 里，参数是 `arr`。', [1, 2]),
 ],
 'end': '合起来：先扔掉自己有重复字母的单词，把其余单词变成格子，再回溯挑单词，不撞才接上，亮了几格就是长度，交出最长的。',
})

D.append({
 'id': 'zt-maximum-score-words-formed-by-letters',
 'start': '小题的回溯原题都有：`have` 数手里的字母，先试不要第 `i` 个单词，字母够就 `subtract` 扣掉、试要它，再 `update` 还回来。小题的 `best` 原题叫 `best_from`，`result` 原题叫 `best`。',
 'base': [3, 8, 9, 10, 12, 13, 15, 16, 18],
 'steps': [
  S('先算好每个单词', '小题每个单词算 1 个；原题每个单词值的分不一样，要先算出来，每次都现数字母也慢。',
    "`word_need = [Counter(word) for word in words]` 先数好每个单词要几张字母；`word_score` 把每个字母的分 `score[ord(ch) - ord('a')]` 加起来。", [4, 5]),
  S('要它就拿它的分', '小题选了一个单词就加 1；原题要加上这个单词的分数。',
    '`need = word_need[i]` 直接拿算好的；把 `1 + best(i + 1)` 换成 `word_score[i] + best_from(i + 1)`。', [11, 14]),
  S('改名、装盒子', 'LeetCode 规定答案写在 `Solution` 盒子里，还多给了每个字母的分 `score`。',
    '写 `class Solution:` 和 `maxScoreWords`；小帮手 `best` 改名叫 `best_from`。', [1, 2, 7]),
 ],
 'end': '合起来：先算好每个单词要哪些字母、值几分，再一个个单词试要或不要，要的话扣字母、拿分、试完还回来，交出最高的总分。',
})

D.append({
 'id': 'zt-minimum-moves-to-spread-stones-over-grid',
 'start': '小题整段就是原题的后半段：`best = float("inf")`，用 `permutations` 试遍石头的排法，`zip` 配好空格，行差加列差算步数，`min` 留最少的。',
 'base': [1, 14, 15, 16, 17, 18, 19, 20],
 'steps': [
  S('看一遍格子', '小题直接给好 `extras` 和 `empties`；原题只给 3×3 的格子，每格写着有几块石头。',
    '`for row in range(3)` 和 `for col in range(3)` 每格看一遍：是 0 就记进 `empties`；多出几块，就用 `for _ in range(grid[row][col] - 1)` 记几次进 `extras`。', [6, 7, 8, 9, 10, 11, 12, 13]),
  S('装进 LeetCode 的盒子', 'LeetCode 规定答案写在 `Solution` 盒子里，方法名叫 `minimumMoves`。',
    '把代码放进 `class Solution:` 的 `minimumMoves` 里，参数是 `grid`。', [4, 5]),
 ],
 'end': '合起来：先看一遍格子，记下空格和多出来的每块石头，再像小题那样试遍石头去空格的配法，交出走得最少的步数。',
})

D.append({
 'id': 'zt-tiling-a-rectangle-with-the-fewest-squares',
 'start': '小题找下一块砖的几行原题照搬：`low = min(heights)` 找最矮，`start` 是最左边的最矮列，`end` 往右走看砖最宽多宽。小题的 `len(heights)` 原题写成 `m`。',
 'base': [10, 14, 15, 16, 17],
 'steps': [
  S('砌上去再拿下来', '小题只找出下一块最大能多大；原题要真的砌，还不知道哪种边长最好，得每种都试试。',
    '小帮手 `place(count)` 里，边长 `size` 从 `end - start` 往小试：这几列 `heights[col] += size`，`place(count + 1)` 接着砌，回来再 `heights[col] -= size` 拿掉。', [6, 18, 19, 20, 21, 22, 23]),
  S('砌满就记块数', '原题要的是最少几块，要知道什么时候砌满了，再记下用了几块。',
    '墙是 `heights = [0] * m`，`best = n * m` 先当全用小砖；`low == n` 就砌满了，`best = count`（先写 `nonlocal best`）；从 `place(0)` 开始。', [3, 4, 7, 11, 12, 13, 25]),
  S('不会更好就回头', '砌法太多，全试一遍太慢。块数已经不比 `best` 少，再砌也不会更好。',
    '一进 `place` 就看 `if count >= best:`，是就 `return` 回头，不往下试了。', [8, 9]),
  S('装进 LeetCode 的盒子', 'LeetCode 规定答案写在 `Solution` 盒子里，方法名叫 `tilingRectangle`。',
    '把代码放进 `class Solution:` 的 `tilingRectangle` 里，最后 `return best`。', [1, 2, 26]),
 ],
 'end': '合起来：每次像小题那样找到最矮最左的位置和最大边长，从大到小试每种砖，砌上去接着砌、回来再拿掉，砌满就记块数，不会更好就回头。',
})

for d in D:
    with open(os.path.join(OUT, d['id'] + '.json'), 'w', encoding='utf-8') as f:
        json.dump(d, f, ensure_ascii=False, indent=1)
print(len(D))
