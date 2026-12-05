"""v212 💡 好懂版 pilot (the user: 「先拿 NeetCode 150 试 10 道好懂版吧」): for 10 NeetCode problems whose shown solution is a clever trick
(two pointers from both ends, fast/slow pointers, XOR, bit tricks, Kadane, backwards greedy) a slower but obvious solution, written by
hand. Each line: (code, long note, short 白话). idea = 整体思路, cx = 复杂度, vs = why the first tab is still worth learning.
python easysol_src.py → tiyi/in_easy/e1.json (checked and recorded by apply_easysol.py → tiyi/easysol/<id>.json)."""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
C, D = 'class Solution:', '`Solution` 是一个装解法的盒子。LeetCode 规定答案要写在这个盒子里，照着写就行。'
E = {}

E['trapping-rain-water'] = dict(
 idea='一格能接多少水，只看它左边最高的柱子和右边最高的柱子：两个里矮的那个，减去自己的高度。所以先从左往右走一遍，记下每一格「左边最高」；再从右往左走一遍，记下每一格「右边最高」；最后一格一格把水加起来。',
 cx='时间 O(n)：走三遍；空间 O(n)：多用了两排格子',
 vs='第一个标签的双指针不用多开两排格子，空间只要 O(1)，面试常考',
 lines=[(C, D, '装解法的盒子'),
  ('    def trap(self, height: List[int]) -> int:', '定义方法 `trap`：`height` 是一排柱子的高度，要交出一共能接多少水。类型写法只是说明书。', '开始写解法'),
  ('        n = len(height)', '`n` 记下一共有几根柱子。', '数一数有几根柱子'),
  ('        left_max = [0] * n', '准备一排格子 `left_max`，第 i 格要记「第 i 格和它左边所有柱子里最高的」。先全写 0。', '准备记左边最高'),
  ('        right_max = [0] * n', '再准备一排 `right_max`，第 i 格要记「第 i 格和它右边所有柱子里最高的」。', '准备记右边最高'),
  ('        highest = 0', '`highest` 是一路走过来见过的最高柱子，先是 0。', '目前最高是 0'),
  ('        for i in range(n):', '从左往右，把每一格的位置 `i` 拿出来。', '从左往右走'),
  ('            highest = max(highest, height[i])', '`max` 取两个里大的：看到更高的柱子就更新 `highest`。', '更新左边最高'),
  ('            left_max[i] = highest', '把「到这一格为止最高的」记进 `left_max[i]`。', '记下这格左边最高'),
  ('        highest = 0', '再从右边重新开始，`highest` 先归 0。', '重新从 0 开始'),
  ('        for i in range(n - 1, -1, -1):', '`range(n - 1, -1, -1)` 是从最后一格倒着数到 0：从右往左走。', '从右往左走'),
  ('            highest = max(highest, height[i])', '看到更高的柱子就更新 `highest`。', '更新右边最高'),
  ('            right_max[i] = highest', '把「这一格和它右边最高的」记进 `right_max[i]`。', '记下这格右边最高'),
  ('        water = 0', '`water` 用来加总水量，先是 0。', '水量从 0 开始'),
  ('        for i in range(n):', '最后一格一格地算水。', '一格一格算水'),
  ('            lower = min(left_max[i], right_max[i])', '`min` 取两个里小的：水的高度由左右两边最高柱子里矮的那个决定。', '两边最高取矮的'),
  ('            water += lower - height[i]', '水面高度减去自己的柱子高度，就是这一格的水，加进 `water`。', '加上这一格的水'),
  ('        return water', '交出总水量。', '交出总水量')])

E['jump-game'] = dict(
 idea='从前往后走，记住「目前最远能跳到哪一格」。每走到一格，先看这一格是不是已经够不着了；够得着，就用「这一格 + 能跳的步数」更新最远距离。最远距离到了最后一格，就能到。',
 cx='时间 O(n)：每格看一次；空间 O(1)',
 vs='第一个标签从后往前倒着找，代码一样短，换一个角度想同一件事',
 lines=[(C, D, '装解法的盒子'),
  ('    def canJump(self, nums: list[int]) -> bool:', '定义方法 `canJump`：`nums[i]` 是在第 i 格最多能跳几步，要交出能不能跳到最后一格（True 或 False）。', '开始写解法'),
  ('        farthest = 0', '`farthest` 记目前最远能跳到第几格。一开始站在第 0 格，所以是 0。', '最远先是 0'),
  ('        for i in range(len(nums)):', '从第 0 格开始，把每一格的位置 `i` 拿出来。', '从前往后看每一格'),
  ('            if i > farthest:', '如果这一格比最远能到的还远……', '这格够不着吗？'),
  ('                return False', '……说明根本走不到这里，更到不了最后一格，交出 False。', '够不着，到不了'),
  ('            farthest = max(farthest, i + nums[i])', '站在第 `i` 格最远能跳到 `i + nums[i]`，和原来的最远比，留下大的。', '更新最远能到哪'),
  ('            if farthest >= len(nums) - 1:', '如果最远已经能到最后一格（位置 `len(nums) - 1`）……', '能到最后一格吗？'),
  ('                return True', '……就交出 True。', '能到，交出 True'),
  ('        return True', '每一格都走完也没被挡住，就是能到，交出 True。', '走完了也能到')])

E['find-duplicate-integer'] = dict(
 idea='准备一个空袋子，把数一个一个拿出来：袋子里已经有它，它就是重复的那个；没有就放进袋子。',
 cx='时间 O(n)；空间 O(n)：袋子要装最多 n 个数',
 vs='题目要求只用 O(1) 的额外空间，第一个标签的快慢指针做到了，这是面试真正要的写法',
 lines=[(C, D, '装解法的盒子'),
  ('    def findDuplicate(self, nums: List[int]) -> int:', '定义方法 `findDuplicate`：`nums` 里有一个数出现了不止一次，要把它找出来交出去。', '开始写解法'),
  ('        seen = set()', '`set()` 是一个空袋子，袋子里的东西不会重复，查有没有特别快。`seen` 用来装见过的数。', '准备空袋子'),
  ('        for num in nums:', '把 `nums` 里的数一个一个拿出来，叫它 `num`。', '一个一个拿出数'),
  ('            if num in seen:', '`in` 是「在不在里面」：这个数已经在袋子里了吗？', '这个数见过吗？'),
  ('                return num', '见过，它就是重复的那个，交出去。', '见过，就是它'),
  ('            seen.add(num)', '没见过，用 `add` 把它放进袋子。', '放进袋子'),
  ('        return -1', '题目保证一定有重复的，走不到这里；写一个 -1 只是让代码完整。', '不会走到这里')])

E['single-number'] = dict(
 idea='准备一本记事本，数一数每个数出现了几次。最后翻一遍，只出现 1 次的就是答案。',
 cx='时间 O(n)；空间 O(n)：记事本要记 n 个数',
 vs='题目要求 O(1) 的额外空间，第一个标签的异或 ^ 一个变量就够了：两个一样的数异或会变成 0',
 lines=[(C, D, '装解法的盒子'),
  ('    def singleNumber(self, nums: List[int]) -> int:', '定义方法 `singleNumber`：`nums` 里除了一个数，其他数都出现两次，要找出只出现一次的那个。', '开始写解法'),
  ('        count = {}', '`{}` 是一本空记事本（字典），`count` 记「数字 → 出现了几次」。', '准备记事本'),
  ('        for num in nums:', '把每个数一个一个拿出来，叫它 `num`。', '一个一个拿出数'),
  ('            if num in count:', '这个数记事本里已经有了吗？', '记过这个数吗？'),
  ('                count[num] += 1', '有了，就在它的次数上加 1。', '次数加 1'),
  ('            else:', '`else` 是「不然」：还没记过……', '还没记过'),
  ('                count[num] = 1', '……就记下它出现了 1 次。', '记下出现 1 次'),
  ('        for num in count:', '把记事本里的每个数一个一个拿出来。', '翻一遍记事本'),
  ('            if count[num] == 1:', '只出现了 1 次吗？', '只出现一次吗？'),
  ('                return num', '是的话，它就是答案，交出去。', '就是它'),
  ('        return 0', '题目保证一定有答案，走不到这里；写一个 0 只是让代码完整。', '不会走到这里')])

E['number-of-one-bits'] = dict(
 idea='把数写成二进制，一位一位看。`n % 2` 是最后一位（0 或 1），`n // 2` 把最后一位去掉。每次看一位，是 1 就记一个，直到 n 变成 0。',
 cx='时间 O(位数) = O(32)；空间 O(1)',
 vs='第一个标签的 n &= n - 1 每次直接去掉一个 1，只循环「1 的个数」那么多次',
 lines=[(C, D, '装解法的盒子'),
  ('    def hammingWeight(self, n: int) -> int:', '定义方法 `hammingWeight`：数一数 `n` 写成二进制以后有几个 1。', '开始写解法'),
  ('        count = 0', '`count` 用来数 1 的个数，先是 0。', '从 0 开始数'),
  ('        while n > 0:', '只要 `n` 还没变成 0，就一直做下面的事。', 'n 还没变成 0 吗？'),
  ('            if n % 2 == 1:', '`%` 是取余数：`n % 2` 就是二进制的最后一位。最后一位是 1 吗？', '最后一位是 1 吗？'),
  ('                count += 1', '是 1，就数一个。', '数一个 1'),
  ('            n = n // 2', '`//` 是除完只要整数：`n // 2` 把二进制的最后一位去掉。比如 1011 变成 101。', '去掉最后一位'),
  ('        return count', '每一位都看完了，交出 1 的个数。', '交出 1 的个数')])

E['counting-bits'] = dict(
 idea='对 0 到 n 的每个数，都老老实实数一遍它二进制里有几个 1：用 `% 2` 看最后一位，用 `// 2` 去掉最后一位，直到变成 0。',
 cx='时间 O(n log n)：每个数要看它的每一位；空间 O(1)（不算答案）',
 vs='第一个标签用「去掉最右边的 1 以后的那个数，答案前面已经算过了」，每个数一步就算出来，只要 O(n)',
 lines=[('from typing import List', '从 `typing` 里拿来 `List`，用来写类型说明。', '拿来类型说明'),
  (C, D, '装解法的盒子'),
  ('    def countBits(self, num: int) -> List[int]:', '定义方法 `countBits`：对 0 到 `num` 的每个数，数出二进制里有几个 1，排成一排交出去。', '开始写解法'),
  ('        ans = []', '`ans` 是一个空列表，用来一个一个放答案。', '准备放答案'),
  ('        for i in range(num + 1):', '把 0 到 `num` 的每个数 `i` 一个一个拿出来。', '一个一个拿出数'),
  ('            x = i', '把 `i` 抄一份叫 `x`，等一下要一位一位去掉它，不能改坏 `i`。', '抄一份来数'),
  ('            ones = 0', '`ones` 数 `x` 里有几个 1，先是 0。', '从 0 开始数'),
  ('            while x > 0:', '只要 `x` 还没变成 0……', 'x 还没变成 0 吗？'),
  ('                ones += x % 2', '`x % 2` 是最后一位（0 或 1），直接加进 `ones`。', '加上最后一位'),
  ('                x = x // 2', '`x // 2` 去掉最后一位。', '去掉最后一位'),
  ('            ans.append(ones)', '这个数数完了，把它的 1 的个数放进 `ans`。', '放进答案'),
  ('        return ans', '交出整排答案。', '交出答案')])

E['missing-number'] = dict(
 idea='0 到 n 里少了一个数。把给的数都放进袋子，然后从 0 数到 n，哪个数不在袋子里，就是少的那个。',
 cx='时间 O(n)；空间 O(n)：袋子要装 n 个数',
 vs='第一个标签用异或 ^，一个变量就够，空间只要 O(1)',
 lines=[(C, D, '装解法的盒子'),
  ('    def missingNumber(self, nums: List[int]) -> int:', '定义方法 `missingNumber`：`nums` 是 0 到 n 里缺了一个的 n 个数，要找出缺的那个。', '开始写解法'),
  ('        seen = set(nums)', '`set(nums)` 把所有数放进一个袋子 `seen`，查「在不在」特别快。', '全部放进袋子'),
  ('        for k in range(len(nums) + 1):', '从 0 数到 n（`len(nums)` 就是 n），把每个数 `k` 拿出来。', '从 0 数到 n'),
  ('            if k not in seen:', '`not in` 是「不在里面」：`k` 不在袋子里吗？', 'k 不在袋子里吗？'),
  ('                return k', '不在，它就是缺的那个，交出去。', '缺的就是它'),
  ('        return -1', '题目保证一定缺一个，走不到这里；写 -1 只是让代码完整。', '不会走到这里')])

E['maximum-subarray'] = dict(
 idea='把每一个位置都当一次「开头」，从开头一路往后加，每加一个数就看看现在的和是不是最大的。所有开头都试完，记下的最大和就是答案。',
 cx='时间 O(n²)：两层循环，数很多时会超时；空间 O(1)',
 vs='第一个标签（Kadane）只走一遍，O(n)：前面的和变成负的就不要了，从这个数重新开始',
 lines=[(C, D, '装解法的盒子'),
  ('    def maxSubArray(self, nums: list[int]) -> int:', '定义方法 `maxSubArray`：在 `nums` 里找一段连在一起的数，让它们的和最大，交出这个最大的和。', '开始写解法'),
  ('        best = nums[0]', '`best` 记目前找到的最大和，先用第一个数。', '最大和先是第一个数'),
  ('        for start in range(len(nums)):', '把每一个位置都当一次开头 `start`。', '每个位置当开头'),
  ('            total = 0', '`total` 是从 `start` 开始一路加起来的和，每换一个开头都从 0 开始。', '和从 0 开始'),
  ('            for end in range(start, len(nums)):', '从开头往后，把结尾 `end` 一个一个往后推。', '结尾一格格往后推'),
  ('                total += nums[end]', '把结尾这个数加进 `total`，就是 `start` 到 `end` 这一段的和。', '加上这个数'),
  ('                best = max(best, total)', '和目前最大的比，留下大的。', '更新最大和'),
  ('        return best', '所有开头、结尾都试过了，交出最大和。', '交出最大和')])

E['reverse-bits'] = dict(
 idea='把 n 的 32 位从最后一位开始一位一位拿下来，按拿的顺序接到答案后面：先拿到的最后一位，最后就跑到了最前面，整串就倒过来了。',
 cx='时间 O(32)；空间 O(1)',
 vs='第一个标签用位运算 >> << |，和这里做的是同一件事，只是用二进制的写法；面试常见',
 lines=[(C, D, '装解法的盒子'),
  ('    def reverseBits(self, n: int) -> int:', '定义方法 `reverseBits`：把 `n` 的 32 位二进制左右倒过来，交出倒过来以后的数。', '开始写解法'),
  ('        res = 0', '`res` 是倒过来的答案，先是 0。', '答案先是 0'),
  ('        for i in range(32):', '一共 32 位，做 32 次。', '做 32 次'),
  ('            bit = n % 2', '`n % 2` 拿到 `n` 二进制的最后一位，叫它 `bit`。', '拿下最后一位'),
  ('            n = n // 2', '`n // 2` 把这一位从 `n` 上去掉。', '去掉这一位'),
  ('            res = res * 2 + bit', '`res * 2` 让答案往左挪一位，空出最后一位，再把 `bit` 放进去。这样先拿到的位会越挪越靠前。', '接到答案后面'),
  ('        return res', '32 位都接好了，交出答案。', '交出答案')])

E['max-water-container'] = dict(
 idea='每两根柱子都试一遍：水的高度是两根里矮的那根，宽度是它们相隔几格，面积 = 高 × 宽。记下最大的面积。',
 cx='时间 O(n²)：两层循环，柱子很多时会超时；空间 O(1)',
 vs='第一个标签的双指针从两头往中间走，每次挪矮的那根，只走一遍，O(n)',
 lines=[(C, D, '装解法的盒子'),
  ('    def maxArea(self, heights: List[int]) -> int:', '定义方法 `maxArea`：`heights` 是一排柱子的高度，选两根装水，要交出最多能装多少。', '开始写解法'),
  ('        best = 0', '`best` 记目前最大的水量，先是 0。', '最大水量先是 0'),
  ('        for left in range(len(heights)):', '把每一根柱子当左边那根 `left`。', '每根当左边'),
  ('            for right in range(left + 1, len(heights)):', '再把它右边的每一根当右边那根 `right`。', '每根当右边'),
  ('                height = min(heights[left], heights[right])', '水只能到矮的那根那么高，`min` 取两个里小的。', '水高 = 矮的那根'),
  ('                width = right - left', '两根柱子相隔几格，就是宽度。', '算出宽度'),
  ('                best = max(best, height * width)', '面积 = 高 × 宽，和目前最大的比，留下大的。', '更新最大水量'),
  ('        return best', '每两根都试过了，交出最大水量。', '交出最大水量')])

if __name__ == '__main__':
    out = []
    for pid, e in E.items():
        out.append({'id': pid, 'code': '\n'.join(l[0] for l in e['lines']), 'ex': [l[1] for l in e['lines']], 'short': [l[2] for l in e['lines']],
                    'idea': e['idea'], 'cx': e['cx'], 'vs': e['vs']})
    os.makedirs(os.path.join(HERE, 'in_easy'), exist_ok=True)
    json.dump(out, open(os.path.join(HERE, 'in_easy', 'e1.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(len(out), 'written')
