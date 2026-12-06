"""v213 🧱 分块学代码 pilot (the user: 「帮我把我的前三个tag的原题拆开来知识点一组一组的学代码」 → chose 「把每道题的代码拆成几块」):
the shown solution (我的解法 first tab = make_step2_batches.shown_sol) of the first 10 NeetCode 150 problems cut into 3–5 blocks in order,
each a knowledge point: t = name (≤16 字), w = one sentence (≤40 字), a..b = its lines, k = ★ the key block. Hand-written.
python blocks_src.py → tiyi/blocks/<id>.json; tiyi/blocks_pack.py checks them and packs tiyi/blocks.json for build.rb."""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
B = {
 'duplicate-integer': [('准备一个空袋子', '`set()` 装见过的数，查「有没有」特别快', 3, 3),
   ('拿出来查：见过就是重复', '`for` 一个个拿数，`in` 查袋子，查到就交出 True', 5, 7, 1),
   ('没见过就放进袋子', '`add` 放进去，给后面的数对照', 9, 9),
   ('都没重复，交出 False', '循环走完还没交答案，说明没有重复', 11, 11)],
 'is-anagram': [('长度不同，直接不是', '先排除最简单的情况，省得往下数', 3, 4),
   ('准备两本记事本', '字典 `count_s`、`count_t` 记每个字母出现几次', 6, 7),
   ('数 s 的每个字母', '记过就 `+= 1`，没记过就记成 1', 9, 13, 1),
   ('同样数 t 的每个字母', '和上一块一模一样，只是换成 t', 15, 19),
   ('两本一样就是', '字典可以直接用 `==` 比较', 21, 21)],
 'two-integer-sum': [('准备记事本：数 → 位置', '字典 `seen` 记见过的数在第几个', 3, 3),
   ('同时拿出位置和数', '`enumerate` 一次给两样：位置 `i` 和数 `n`', 5, 5),
   ('算差再查', '先算还差几 `diff`，本子里有它就交出两个位置', 6, 8, 1),
   ('没找到，把自己记下', '先查再记，自己就不会和自己配对', 9, 9)],
 'anagram-groups': [('准备记事本：特征 → 一组词', '同一组的词，字母个数完全一样', 5, 5),
   ('数每个字母出现几次', '26 格的列表，`ord(c) - ord(\'a\')` 算出是第几格', 7, 10, 1),
   ('把计数变成能当名字的样子', '列表不能当字典的名字，变成 `tuple` 就可以', 12, 12),
   ('按特征放进对应的组', '第一次见到这个特征就先开一个空组，再放进去', 15, 18),
   ('交出所有组', '`values()` 拿出每一组，`list` 排成一排', 20, 20)],
 'top-k-elements-in-list': [('数每个数出现几次', '`count.get(num, 0)` 没记过就当 0，再加 1', 3, 5),
   ('准备一排桶', '第 i 个桶装出现 i 次的数，最多 n 次', 7, 9),
   ('按次数把数放进桶', '出现 `cnt` 次的数，放进第 `cnt` 个桶', 11, 12, 1),
   ('从次数最多的桶往回拿', '倒着拿，拿够 k 个就交出', 14, 19)],
 'string-encode-and-decode': [('编码：空的先做记号', '一个字符串都没有时，交出一个空格当记号', 2, 4),
   ('编码：用分隔符拼起来', '`chr(1)` 是看不见的字，不会出现在普通文字里；`join` 拼成一串', 6, 8, 1),
   ('解码：认出空的记号', '看到那个空格，就交回空列表', 10, 12),
   ('解码：按分隔符切开', '`split` 按同一个分隔符切回一个个字符串', 14, 16)],
 'products-of-array-discluding-self': [('准备三排格子，先全写 1', '`prefix` 记左边乘积，`postfix` 记右边乘积，`res` 放答案', 5, 11),
   ('从左往右算左边乘积', '`prefix[i]` = 前一格的左边乘积 × 前一个数', 18, 19, 1),
   ('从右往左算右边乘积', '`postfix[j]` = 后一格的右边乘积 × 后一个数', 27, 28, 1),
   ('左边 × 右边，交出答案', '每一格的答案就是两个乘积乘起来', 32, 35)],
 'valid-sudoku': [('准备三本记事本', '分别记每一行、每一列、每个小方块出现过的数', 3, 5),
   ('走遍 81 格，空格跳过', '两层 `for` 走每一格，`.` 是空格，`continue` 跳过', 7, 10),
   ('保证每处都有袋子', '`setdefault`：还没有袋子，就先放一个空的', 12, 14),
   ('查三个袋子有没有它', '行、列、小方块里任何一个出现过，就不合格', 16, 19, 1),
   ('放进三个袋子，最后合格', '记下这个数；81 格都看完，交出 True', 21, 25)],
 'longest-consecutive-sequence': [('准备：全部放进袋子', '`set` 查「在不在」特别快；`max_len` 记答案', 3, 4),
   ('只从开头开始数', '`num - 1` 不在袋子里，`num` 才是一段的开头', 6, 7, 1),
   ('从开头一直往后数', '`while` 下一个数还在，长度就加 1', 8, 13),
   ('记最长的，交出', '`max` 留下更长的那段', 15, 17)],
 'is-palindrome': [('两根手指放两头', '`left` 在最左，`right` 在最右', 4, 4),
   ('跳过不是字母数字的', '`isalnum()` 不是字母或数字，就把手指挪过去', 6, 11),
   ('对不上就不是回文', '都变小写再比，不一样就交出 False', 12, 13, 1),
   ('对上了，两边往中间走', '一直走到碰头都没问题，交出 True', 14, 18)],
}
if __name__ == '__main__':
    for pid, bl in B.items():
        out = [{'t': x[0], 'w': x[1], 'a': x[2], 'b': x[3], **({'k': 1} if len(x) > 4 and x[4] else {})} for x in bl]
        json.dump({'id': pid, 'blocks': out}, open(os.path.join(HERE, 'blocks', pid + '.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(len(B), 'written')
