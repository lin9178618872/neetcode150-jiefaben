import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'evo')

def S(title, why, how, lines):
    return {'title': title, 'why': why, 'how': how, 'lines': lines}

D = []

D.append({'id': 'zt-duplicate-zeros',
 'start': '小题的 `d` 就是原题的 `zeros`：每个数要往右挪几格。`n = len(arr)`、倒着走的 `for i in range(n - 1, -1, -1):`、没出界才搬 `arr[i + zeros] = arr[i]`，都和小题一样。',
 'base': [3, 5, 6, 7],
 'steps': [
  S('先数出要挪几格', '小题直接告诉你挪 `d` 格；原题没给，每个数挪几格，要看它和它前面一共有几个 0。', '最后一个数前面有全部的 0，所以先用 `zeros = arr.count(0)` 数出 0 的总数，当作一开始要挪的格数。', [4]),
  S('走过一个 0 就少挪一格', '小题每个数挪的格数都一样；原题往前走，每走过一个 0，前面的 0 就少一个，前面的数挪得也少一格。', '搬完一个数就看 `if arr[i] == 0:`，是 0 的话 `zeros -= 1`，前面的数就少挪一格。', [8, 9]),
  S('0 再多写一个', '原题的 0 要写两遍：搬过去的是一个，还要在它左边一格再写一个。小题前面空出来写 0 的那两行，原题用不上。', '在 `zeros -= 1` 后面，看新位置 `i + zeros` 没出界，就写 `arr[i + zeros] = 0`，多写的那个 0 就放好了。', [10, 11]),
  S('装进 LeetCode 的盒子', 'LeetCode 规定答案写在 `Solution` 里，方法叫 `duplicateZeros`，而且直接改 `arr`，不用交出东西。', '把代码搬进 `class Solution:` 里，函数名改成 `duplicateZeros`，前面加 `self`；小题最后的 `return arr` 不要了。', [1, 2]),
 ],
 'end': '合起来：先数出 0 的个数，从后往前一个个搬，每遇到一个 0 就少挪一格，再在它左边多写一个 0，挤出去的就扔掉——这就是原题解法。'})

D.append({'id': 'zt-last-substring-in-lexicographical-order',
 'start': '小题的 `a` 就是冠军 `best`，`b` 就是挑战者 `rival`。`offset = 0` 一样；小题合在一行的比法拆成 `while rival + offset < n:` 和后面的比字母，一样就 `offset += 1`。',
 'base': [5, 7, 8, 9],
 'steps': [
  S('摆好擂台', '小题直接给你两个开头；原题要在所有开头里找出最大的那个，得自己定谁先上台。', '先让 `best = 0` 当冠军，`rival = 1` 当挑战者，再用 `n = len(s)` 记下字符串有多长。', [3, 4, 6]),
  S('挑战者输了就跳过去', '小题比出输赢就交出赢家；原题比完一场，还要换下一个挑战者接着比。', '`elif s[best + offset] > s[rival + offset]:` 冠军赢；挑战者和它后面比过的几个开头都输了，`rival = rival + offset + 1` 跳过去，再 `offset = 0` 从头比。', [10, 11, 12]),
  S('冠军输了就换冠军', '挑战者也可能赢，这时冠军要下台，而且冠军后面比过的几个开头也一起输了。', '`else:` 里写 `best = max(best + offset + 1, rival)` 换新冠军，`rival = best + 1` 是新挑战者，`offset = 0` 从头比。', [13, 14, 15, 16]),
  S('交出答案、装盒子', '小题挑战者字母先用完时冠军赢；原题这时 `while` 自己停下，冠军不变。原题要交出那一截字符串，还要写在盒子里。', '循环结束就 `return s[best:]`，交出冠军开头到结尾那一截；整段放进 `class Solution:` 的 `lastSubstring` 里。', [1, 2, 17]),
 ],
 'end': '合起来：冠军和挑战者一位一位比，一样就往后比；谁输了，谁和它后面比过的开头一起淘汰，跳过去换人再比；比完交出冠军开头到结尾那一截——这就是原题解法。'})

D.append({'id': 'zt-maximum-distance-between-a-pair-of-values',
 'start': '小题的 `a` 是原题的 `nums1`，`b` 是 `nums2`，`x` 就是 `nums2[j]`。手指 `i = 0` 只往右走，`while i < len(nums1) and nums1[i] > nums2[j]:` 就 `i += 1`，和小题一模一样。',
 'base': [4, 6, 7],
 'steps': [
  S('改成按位置走', '小题只要拿出 `b` 里的数 `x`；原题还要知道它在第几个，才能量距离。', '把 `for x in b:` 改成 `for j in range(len(nums2)):`，用 `nums2[j]` 代替 `x`。', [5]),
  S('不记位置，量距离', '小题把每个位置都放进 `spots` 交出去；原题只要最大的距离 `j - i`。', '准备 `best = 0`；找到 `i` 后，先看 `if i < len(nums1):` 没出界，再用 `best = max(best, j - i)` 留下更大的。', [3, 8, 9]),
  S('交出答案、装盒子', '原题要交出最大距离，还要写在 LeetCode 的盒子里。', '最后 `return best`；整段放进 `class Solution:` 的 `maxDistance` 里，参数前面加 `self`。', [1, 2, 10]),
 ],
 'end': '合起来：手指 `j` 在第二串上往右走，手指 `i` 跟着往右挪到第一个合格的位置，没出界就量一量 `j - i`，留下最大的——这就是原题解法。'})

D.append({'id': 'zt-the-latest-time-to-catch-a-bus',
 'start': '小题先排好乘客，原题是 `passengers.sort()`。最后躲开有人的时刻：`taken = set(passengers)`，`while answer in taken:` 就 `answer -= 1`，三行和小题一模一样。',
 'base': [4, 15, 16, 17],
 'steps': [
  S('车也排好队', '小题只有一辆车；原题有好几辆，给的时刻还可能是乱的。', '用 `buses.sort()` 把车按开车时间排好，再 `for leave_time in buses:` 一辆一辆看。', [3, 6]),
  S('一个一个上车', '小题用一行列表挑出 `riders`；原题前面的车拉走的人，后面的车不能再拉，要记住拉到第几个人了。', '`rider = 0` 指着下一个没上车的人；每辆车 `seats = capacity`，有空座、有人、人在开车前到了，就 `rider += 1`、`seats -= 1`。', [5, 7, 8, 9, 10]),
  S('看最后一辆定答案', '你只能坐最后一辆车。小题看 `len(riders) < cap` 有没有坐满；原题看最后一辆剩下的 `seats`。', '`if seats > 0:` 没坐满，`answer = buses[-1]`；`else:` 坐满了，`answer = passengers[rider - 1]`，就是小题的 `riders[-1]`。', [11, 12, 13, 14]),
  S('装进 LeetCode 的盒子', 'LeetCode 规定答案写在 `Solution` 里，方法叫 `latestTimeCatchTheBus`。', '把代码搬进 `class Solution:` 里，函数名改好，参数前加 `self`，最后 `return answer`。', [1, 2, 18]),
 ],
 'end': '合起来：车和乘客都排好，一辆辆车照先到先上把人拉走；到最后一辆看坐没坐满定出时刻，再往前躲开有人的时刻——这就是原题解法。'})

D.append({'id': 'zt-flip-square-submatrix-vertically',
 'start': '小题的两根手指 `a`、`b` 就是原题的 `top`、`bottom`。`while top < bottom:` 碰头就停，换完 `top += 1`、`bottom -= 1` 往中间走，和小题一样。',
 'base': [5, 8, 9],
 'steps': [
  S('手指改成指着行', '小题的手指指着一排里的位置；原题要翻的是正方形那几行，手指要指着最上面一行和最下面一行。', '`top = x` 指着正方形最上面一行，`bottom = x + k - 1` 指着最下面一行。', [3, 4]),
  S('一次换一整段', '小题一次只换两个数；原题一次要把两行在正方形里的那几列都换掉。', '用 `for col in range(y, y + k):` 走过那几列，每列写 `grid[top][col], grid[bottom][col] = grid[bottom][col], grid[top][col]`。', [6, 7]),
  S('交出表格、装盒子', '原题要交出改好的表格，还要写在 LeetCode 的盒子里。', '最后 `return grid`；整段放进 `class Solution:` 的 `reverseSubmatrix` 里，参数前加 `self`。', [1, 2, 10]),
 ],
 'end': '合起来：一根手指从正方形最上面一行往下，一根从最下面一行往上，每次把两行在正方形里的那几列换一换，碰头就停——这就是原题解法。'})

D.append({'id': 'zt-count-the-number-of-incremovable-subarrays-i',
 'start': '小题的 `end` 就是原题的 `head_end`：从 0 开始，只要下一个比现在的大就往右挪，`head_end += 1`。原题这三行和小题一模一样，找出开头最长能留到哪。',
 'base': [4, 5, 6],
 'steps': [
  S('整串都上升', '小题找到位置就交差；原题要数拿法。如果开头一路走到最后，说明整串都在变大，拿走哪段都行。', '先 `n = len(nums)`；`if head_end == n - 1:` 就 `return n * (n + 1) // 2`，交出所有段的个数。', [3, 7, 8]),
  S('结尾什么都不留', '拿走一段后，剩下的是「上升的开头 + 上升的结尾」。先数结尾一个都不留的拿法。', '开头可以留 0 个到 `head_end + 1` 个，所以 `count = head_end + 2`。', [9]),
  S('结尾一格格变长', '结尾也可以留一些。结尾从最后一个开始往左多留，每多留一个就有新的拿法。', '`for tail_start in range(n - 1, 0, -1):` 往左试，每次 `count += head_end + 2`；`if nums[tail_start - 1] >= nums[tail_start]:` 结尾不再上升就 `break`。', [10, 13, 14, 15]),
  S('开头往左退到能接上', '开头留下的最后一个数，要比结尾第一个数小，不然接不上。', '在加之前写 `while head_end >= 0 and nums[head_end] >= nums[tail_start]:`，不够小就 `head_end -= 1` 往左退。', [11, 12]),
  S('交出总数、装盒子', '原题要交出拿法的总数，还要写在 LeetCode 的盒子里。', '最后 `return count`；整段放进 `class Solution:` 的 `incremovableSubarrayCount` 里。', [1, 2, 16]),
 ],
 'end': '合起来：先用小题找出上升的开头；整串上升就直接算；否则让结尾一格格变长，开头往左退到能接上，每次把开头的留法加进总数——这就是原题解法。'})

D.append({'id': 'zt-count-the-number-of-incremovable-subarrays-ii',
 'start': '小题的 `x` 就是右边留下的第一个数 `nums[keep_from]`。小题的 `count` 往右数到不够小；原题的左手 `prefix_end` 倒过来往左退到够小为止，停的地方一样，留法 `count + 1` 就是 `prefix_end + 2`。',
 'base': [11, 12, 13],
 'steps': [
  S('先找出上升的左截', '小题直接给你一排上升的 `left`；原题要自己找出开头一个比一个大的那段到哪。', '先用 `n = len(nums)` 数出个数，左手从 `prefix_end = 0` 出发；只要下一个数比现在的大，左手就 `prefix_end += 1` 往右挪一格。', [3, 4, 5, 6]),
  S('整串都上升', '如果左手一直走到最后，整串本来就一个比一个大，拿掉哪一段都行。', '看 `if prefix_end == n - 1:`，是的话就直接 `return n * (n + 1) // 2`，交出所有段的个数。', [7, 8]),
  S('右边全拿掉', '右边一个都不留时，左边怎么留都行，就是小题里 `x` 特别大的情况。', '先算 `total = prefix_end + 2`：留 0 个，或留到左手为止的任何一个。', [9]),
  S('右手往左走', '右边也能留一截。原题要试每一个右截的开头，每试一个就做一次小题。', '`for keep_from in range(n - 1, 0, -1):` 从最后往左试；`if nums[keep_from - 1] >= nums[keep_from]:` 右截不再上升就 `break`。', [10, 14, 15]),
  S('交出总数、装盒子', '原题要交出总数，还要写在 LeetCode 的盒子里。', '最后 `return total`；整段放进 `class Solution:` 的 `incremovableSubarrayCount` 里。', [1, 2, 16]),
 ],
 'end': '合起来：先找出上升的左截，整串上升就直接算；否则右手一格格往左，左手跟着往左退到够小，每次把 `prefix_end + 2` 种留法加进总数——这就是原题解法。'})

D.append({'id': 'zt-shortest-subarray-to-be-removed-to-make-array-sorted',
 'start': '小题的 `a` 是原题排好的开头，`x` 就是 `arr[left]`；`b` 是从 `right` 开始的结尾，手指 `j` 就是 `right`。`while right < n and arr[right] < arr[left]:` 就 `right += 1`，和小题一样。',
 'base': [10, 11, 12],
 'steps': [
  S('找出排好的结尾', '小题直接给你排好的 `b`；原题要自己找出结尾那段排好的数从哪里开始。', '`n = len(arr)`，`right = n - 1`；只要 `arr[right - 1] <= arr[right]`，就 `right -= 1` 往左长。', [3, 4, 5, 6]),
  S('本来就排好了', '如果结尾一路长到了最左边，整串本来就排好，一个都不用删。', '看 `if right == 0:`，是的话一个都不用删，直接 `return 0` 交出 0。', [7, 8]),
  S('先记一种删法', '开头一个都不留也行，那就把 `right` 前面的全删掉。', '先写 `shortest = right`，当作目前最少的删法。', [9]),
  S('量要删几个', '小题把每个位置放进 `spots`；原题要的是中间删掉几个，取最少。', '把放进列表改成 `shortest = min(shortest, right - left - 1)`：中间有 `right - left - 1` 个要删。', [13]),
  S('开头断了就停', '小题的 `a` 整排都排好；原题只有开头一段是排好的，再往右就不能留了。', '量完看 `if arr[left] > arr[left + 1]:`，下一个更小就 `break` 停下。', [14, 15]),
  S('交出答案、装盒子', '原题要交出最少删几个，还要写在 LeetCode 的盒子里。', '最后 `return shortest`；整段放进 `class Solution:` 的 `findLengthOfShortestSubarray` 里。', [1, 2, 16]),
 ],
 'end': '合起来：先找出排好的结尾；开头一格格往右留，结尾手指照小题往右推到能接上，量中间要删几个留下最少的，开头断了就停——这就是原题解法。'})

D.append({'id': 'zt-maximum-coins-from-k-consecutive-bags',
 'start': '小题的 `best_right` 就是原题的小帮手 `best_right_aligned`：`best = 0`，一段段看，小题的 `lo` 就是 `window_start = end - k + 1`，`total` 就是 `window_coins`，最后用 `max` 留下最多的再交出。',
 'base': [3, 5, 8, 10, 17, 18],
 'steps': [
  S('先把段排好', '小题每次把所有段都数一遍，顺序无所谓；原题要让窗口一路往右滑，段得从左到右排好。', '在小帮手开头写 `segments = sorted(segments)`，按开头从小到大排。', [4]),
  S('整段的钱攒起来', '原题的段很多，每个窗口都重新数一遍太慢了。', '用 `inside = 0` 攒钱、`first = 0` 指着最左边还在的段；每看一段就 `inside += (end - start + 1) * amount`。', [6, 7, 9]),
  S('甩掉出框的段', '窗口往右滑，最左边的段可能整段都跑到窗口外面了，它的钱不能算。', '`while segments[first][1] < window_start:` 就拆出那段，`inside -= (gone_end - gone_start + 1) * gone_amount`，再 `first += 1`。', [11, 12, 13, 14]),
  S('减掉露在外面的', '最左边那段可能只有一截在窗口里，左边还露出几袋。', '用 `sticking_out` 算出左边露出几袋（没露出来就是 0），再从 `inside` 里减掉这几袋的钱，得到这个窗口能拿的 `window_coins`。', [15, 16]),
  S('翻过来再算一次', '小题只试框右边贴着段结尾；还有框左边贴着段开头的情况没算。', '把数轴翻过来做出 `flipped`，两种各算一次，`return max(best_right_aligned(coins), best_right_aligned(flipped))`。', [20, 21]),
  S('装进 LeetCode 的盒子', 'LeetCode 规定答案写在 `Solution` 里，方法叫 `maximumCoins`。', '把代码搬进 `class Solution:` 里，小帮手放在 `maximumCoins` 里面，`k` 直接从外面拿。', [1, 2]),
 ],
 'end': '合起来：段排好后，窗口右边贴着每段结尾往右滑，攒整段的钱、甩掉出框的段、减掉露出来的几袋；再把数轴翻过来算一次，取多的——这就是原题解法。'})

D.append({'id': 'zt-divide-an-array-into-subarrays-with-minimum-cost-ii',
 'start': '小题一个个窗口挑最小的 `need` 个加起来留下最小的，就是原题的 `best = smallest_sum()`、`for right in range(dist + 2, n):` 和 `best = min(best, smallest_sum())`。小题的 `w` 是 dist+1。',
 'base': [31, 32, 35],
 'steps': [
  S('先付掉第一个数', '原题第一段一定从位置 0 开始，`nums[0]` 一定要付；剩下 `k - 1` 个开头，才是小题。', '`n = len(nums)`，`need = k - 1`；最后 `return nums[0] + best`，把必须付的加回去。', [3, 4, 36]),
  S('给数字排名次', '原题数字很多，每个窗口都 `sorted` 一遍太慢，要换一种记法。先给每个位置排个名次。', '`order` 按数字从小到大排好位置，`rank = [0] * n`，再用 `for place, index in enumerate(order, 1):` 写下 `rank[index] = place`。', [5, 6, 7, 8]),
  S('两棵树记个数和总和', '要很快知道窗口里名次靠前的数有几个、加起来多少，就用树状数组（一种能很快改、很快加的表）。', '`count_tree` 记个数、`sum_tree` 记总和；小帮手 `change(index, sign)` 从名次出发往上改，每次 `place += place & -place`。', [9, 10, 11, 12, 13, 14, 15, 16]),
  S('跳着找最小的几个', '小题用 `sorted(nums[i:i + w])[:need]` 挑最小的几个；原题改成在树上跳着凑够 `need` 个。', '小帮手 `smallest_sum()` 从大步子开始试：`count_tree[place + step] <= left` 就整段拿走，加进 `total`，`step >>= 1` 步子减半。', [17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28]),
  S('窗口挪一格只改两个数', '小题每个窗口重新切一段；原题窗口往右挪时，只有一个数进来、一个数出去。', '先 `change(index, 1)` 放好第一个窗口；之后每次 `change(right, 1)` 放进新来的，`change(right - dist - 1, -1)` 拿出掉出去的。', [29, 30, 33, 34]),
  S('装进 LeetCode 的盒子', 'LeetCode 规定答案写在 `Solution` 里，方法叫 `minimumCost`。', '把代码搬进 `class Solution:` 里，两个小帮手放在 `minimumCost` 里面，参数前加 `self`。', [1, 2]),
 ],
 'end': '合起来：先付掉 `nums[0]`，剩下在长 dist+1 的窗口里挑最小的 `k - 1` 个；用两棵树记个数和总和，窗口挪一格只改两个数，跳着凑出最小和，留下最小的——这就是原题解法。'})

D.append({'id': 'zt-defuse-the-bomb',
 'start': '小题就是原题 `k` 大于 0 的情况：`n = len(code)`、`start, end = 1, k`，再一个个位置走，减掉出去的 `window -= code[start % n]`，两边各挪一格，加上进来的 `window += code[end % n]`，都一样。',
 'base': [3, 8, 12, 14, 15, 16, 17],
 'steps': [
  S('先做好装答案的格子', '小题用 `answer.append(window)` 一个个接上；原题先要一排 0，因为 `k` 是 0 时要直接交出全是 0 的一圈。', '写 `answer = [0] * n`，循环里改成 `answer[i] = window` 填进对应的格子。', [4, 13]),
  S('k 是 0 就直接交', '原题的 `k` 可能是 0，这时每个数都换成 0。', '`if k == 0:` 就 `return answer`，交出全是 0 的一圈。', [5, 6]),
  S('k 小于 0 换窗户', '原题的 `k` 可能小于 0，这时要加前面的几个，第 0 个数的前面绕到了最后面。', '`if k > 0:` 照小题 `start, end = 1, k`；`else:` 改成 `start, end = n + k, n - 1`。后面挪窗户的办法不用改。', [7, 9, 10]),
  S('第一扇窗户直接切', '小题用 `%` 一个个加出第一扇窗户；原题两种窗户都在 0 到 `n - 1` 里面，不会绕圈。', '直接切出来加：`window = sum(code[start:end + 1])`。', [11]),
  S('装进 LeetCode 的盒子', 'LeetCode 规定答案写在 `Solution` 里，方法叫 `decrypt`。', '把代码搬进 `class Solution:` 里，函数名改成 `decrypt`，参数前加 `self`，最后 `return answer`。', [1, 2, 18]),
 ],
 'end': '合起来：`k` 是 0 直接交出全 0；否则按 `k` 的正负摆好第一扇窗户，一格格往右挪，减掉出去的、加上进来的，把每个和填进答案——这就是原题解法。'})

D.append({'id': 'zt-minimum-adjacent-swaps-for-k-consecutive-ones',
 'start': '小题的第一招原样搬来：`shifted = [spot - order for order, spot in enumerate(spots)]`，每个位置减去它的序号。再取中间那个数当目标，原题写成 `center = shifted[middle]`。',
 'base': [4, 12],
 'steps': [
  S('先找出 1 在哪', '小题直接给你 `spots`；原题给的是一串 0 和 1，要自己找出每个 1 的位置。', '`spots = [i for i, value in enumerate(nums) if value == 1]`，只留下是 1 的位置。', [3]),
  S('只挑挨着的 k 个', '小题让所有 1 挤在一起；原题只要 `k` 个，挑挨着的哪一组都行，要最少的。', '`best = float(\'inf\')`；`for left in range(len(shifted) - k + 1):` 每组从 `left` 开始、到 `right` 前一个为止，中间是 `middle = left + k // 2`。', [8, 9, 10, 11]),
  S('做好前缀和', '小题一个个加 `abs(value - center)`；原题组数很多，每组都一个个加太慢。', '先做前缀和：`prefix = [0]`，再 `for value in shifted:` 把 `prefix[-1] + value` 接到后面，以后一段的和一减就有。', [5, 6, 7]),
  S('两边一下子算出步数', '中间左边的数都不比 `center` 大，右边的都不比它小，可以用前缀和一下子算出走几步。', '`left_cost` 是 `center` 乘左边个数减左边的和，`right_cost` 是右边的和减 `center` 乘个数；`best = min(best, left_cost + right_cost)`。', [13, 14, 15]),
  S('交出答案、装盒子', '原题要交出最少次数，还要写在 LeetCode 的盒子里。', '最后 `return best`；整段放进 `class Solution:` 的 `minMoves` 里。', [1, 2, 16]),
 ],
 'end': '合起来：找出 1 的位置，减去序号；每组挨着的 `k` 个都变成中间那个数，用前缀和一下子算出两边走几步，留下最少的——这就是原题解法。'})

D.append({'id': 'zt-continuous-subarrays',
 'start': '小题的队伍 `queue` 就是原题的 `biggest`，小题的 `i, x` 就是 `right, number`。队尾比新数小就 `biggest.pop()`，再 `biggest.append(right)`，和小题一模一样；`deque` 也是同样搬来的。',
 'base': [1, 6, 10, 11, 12, 13],
 'steps': [
  S('再来一支记最小', '小题只要最大的数；原题要看最大减最小，所以还要知道窗口里最小的数。', '照着做一支 `smallest = deque()`，大小反过来：队尾比新数大就 `smallest.pop()`，再 `smallest.append(right)`。', [7, 14, 15, 16]),
  S('窗口长短不固定', '小题窗口一直长 `w`，用 `queue[0] <= i - w` 赶走过期的；原题窗口左边要看最大减最小超没超过 2。', '`left = 0`；`while nums[biggest[0]] - nums[smallest[0]] > 2:` 就 `left += 1`，队头位置小于 `left` 的用 `popleft()` 请走。', [8, 17, 18, 19, 20, 21, 22]),
  S('数合格的子数组', '小题交出每个窗口的最大数；原题要数合格的子数组一共有几个。', '`total = 0`；每走一格，`left` 到 `right` 都合格，以 `right` 结尾的有 `right - left + 1` 个，`total += right - left + 1`。', [9, 23]),
  S('交出总数、装盒子', '原题要交出总数，还要写在 LeetCode 的盒子里。', '最后 `return total`；整段放进 `class Solution:` 的 `continuousSubarrays` 里。', [4, 5, 24]),
 ],
 'end': '合起来：两支队伍记窗口里的最大和最小，右边一格格进来，最大减最小超过 2 就收左边，再把以 `right` 结尾的子数组个数加进总数——这就是原题解法。'})

D.append({'id': 'zt-count-subarrays-where-max-element-appears-at-least-k-times',
 'start': '小题的 `r` 就是原题的 `right`，`x` 就是 `biggest`。`total = 0`，一格格往右走 `for right in range(len(nums)):`，看 `if nums[right] == biggest:`，这几行和小题一样。',
 'base': [6, 7, 8],
 'steps': [
  S('先找出最大的数', '小题直接给你 `x`；原题要找的是整串里最大的那个数。', '用 `biggest = max(nums)` 找出来，后面都拿它来比。', [3]),
  S('数窗口里有几个', '小题只要有一个 `x`，记下最后的位置 `last` 就行；原题要至少 `k` 个，得数一数。', '准备 `inside = 0`；新走进来的是最大数，就 `inside += 1`。', [4, 9]),
  S('左边挪到刚好不够', '够 `k` 个时，往右缩左边也许还够；要找到刚好不够的地方，才知道有几个开头合格。', '`left = 0`；`while inside >= k:` 就看要挪走的是不是最大数，是就 `inside -= 1`，再 `left += 1`。', [5, 10, 11, 12, 13]),
  S('加上开头的个数', '小题加 `last + 1`，因为 0 到 `last` 都能当开头；原题从 0 到 `left` 前一个都能当开头。', '把加法改成 `total += left`，一共 `left` 个开头。', [14]),
  S('交出总数、装盒子', '原题要交出总数，还要写在 LeetCode 的盒子里。', '最后 `return total`；整段放进 `class Solution:` 的 `countSubarrays` 里。', [1, 2, 15]),
 ],
 'end': '合起来：找出最大的数，右边一格格进来就数窗口里有几个，够 `k` 个就把左边挪到刚好不够，再把 `left` 个合格开头加进总数——这就是原题解法。'})

D.append({'id': 'zt-get-equal-substrings-within-budget',
 'start': '小题的伸缩窗户原样搬来：`left`、`spent`、`best` 都从 0 开始，右边伸、`while spent > maxCost:` 超预算就 `left += 1` 缩左边，`best = max(best, right - left + 1)` 记最长。',
 'base': [3, 4, 5, 6, 8, 10, 11],
 'steps': [
  S('每格的钱自己算', '小题直接给你每格的钱 `costs`；原题要自己算：把这一格的字母改成另一个，要花两个编号差那么多。', '把 `costs[right]` 换成 `abs(ord(s[right]) - ord(t[right]))`；退钱时 `costs[left]` 也换成 `abs(ord(s[left]) - ord(t[left]))`。', [7, 9]),
  S('装进 LeetCode 的盒子', 'LeetCode 规定答案写在 `Solution` 里，方法叫 `equalSubstring`，预算叫 `maxCost`。', '把代码搬进 `class Solution:` 里，`budget` 都改成 `maxCost`，长度用 `len(s)`，最后 `return best`。', [1, 2, 12]),
 ],
 'end': '合起来：每格的钱是两个字母编号的差，右边一格格伸进来，花超了就缩左边，一路记下最长的窗口——这就是原题解法。'})

for d in D:
    with open(os.path.join(OUT, d['id'] + '.json'), 'w', encoding='utf-8') as f:
        json.dump(d, f, ensure_ascii=False, indent=1)
print(len(D))
