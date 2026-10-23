import json, os
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'evo')

def S(title, why, how, lines):
    return {"title": title, "why": why, "how": how, "lines": lines}

BOX = "LeetCode 规定答案要写在 `Solution` 这个盒子里，照着写就行。"

D = []

D.append(dict(id="zt-construct-binary-tree-from-preorder-and-postorder-traversal",
 start="小题的盘子 `stack` 和指针 `done` 原题都有：按前序一个个看 `for value in preorder[1:]`，栈顶完工就 `stack.pop()`、`done += 1`，再把新来的放上栈顶。",
 base=[4, 5, 8, 9, 14],
 steps=[
  S("数字换成真节点", "小题盘子里放的是数字；原题要真的搭出一棵树，盘子里得放节点 `TreeNode`。",
    "树根造成 `stack = [TreeNode(preorder[0])]`；每来一个数先 `node = TreeNode(value)`；看完工时比的是节点上的数，写成 `stack[-1].val == postorder[done]`。", [3, 6, 7]),
  S("挂到爸爸身上", "小题只要把爸爸 `stack[-1]` 记进 `answer`；原题要真的把孩子挂上去，还要分左边右边。",
    "把 `answer.append(stack[-1])` 换掉：`if stack[-1].left is None:` 就挂左边 `stack[-1].left = node`，不然挂右边 `stack[-1].right = node`。前序里先来的孩子先占左边。", [10, 11, 12, 13]),
  S("交树根、装盒子", "原题不要爸爸名单，要交出整棵树的树根。" + BOX,
    "树根一直压在盘子最底下，最后 `return stack[0]`；整段放进 `class Solution:` 的 `constructFromPrePost` 里，`pre`、`post` 改叫 `preorder`、`postorder`。", [1, 2, 15]),
 ],
 end="合起来：按前序一个个造节点，先把完工的节点从栈顶拿走，剩下的栈顶就是爸爸，左边空挂左边、不然挂右边，再把新节点压上栈，最后交出栈底的树根。"))

D.append(dict(id="zt-recover-a-tree-from-preorder-traversal",
 start="小题的手指 `i` 就是原题的 `position`，文字 `s` 就是 `traversal`。数短横线得到 `depth`、一位一位拼出 `value`，这几行和小题一模一样。",
 base=[4, 5, 6, 7, 8, 9, 10, 11, 12, 13],
 steps=[
  S("读出来就造节点", "小题读出层数和数字，就放进 `answer` 交出去；原题要把它们搭成一棵树，每个数先变成一个节点。",
    "不再写 `answer.append([depth, value])`，改成 `node = TreeNode(value)`，给这个数造一个树节点。", [14]),
  S("一叠盘子找爸爸", "新节点要挂到爸爸身上。爸爸就是上一层最近读到的那个节点，所以得记住从树根往下这一路的节点。",
    "准备 `path = []`，第几个盘子就在第几层。盘子比 `depth` 多，就 `path.pop()` 拿走太深的，剩下最上面的 `path[-1]` 就是爸爸。挂好后 `path.append(node)` 放上去。", [3, 15, 16, 21]),
  S("左边空就挂左边", "爸爸可能已经有一个孩子了。题目说只有一个孩子时一定在左边，所以先来的放左边。",
    "`if path and path[-1].left is None:` 就 `path[-1].left = node`；`elif path:` 就挂右边 `path[-1].right = node`。树根没有爸爸，`path` 是空的，两样都不做。", [17, 18, 19, 20]),
  S("交树根、装盒子", "原题要交出整棵树的树根。" + BOX,
    "树根是最底下的盘子，最后 `return path[0]`；整段放进 `class Solution:` 的 `recoverFromPreorder` 里。", [1, 2, 22]),
 ],
 end="合起来：像小题那样读出每个点的层数和数字，造成节点；把盘子弹到只剩层数那么多，顶上就是爸爸，左空挂左、不然挂右，再把新节点放上去，最后交出树根。"))

D.append(dict(id="zt-kth-largest-sum-in-a-binary-tree",
 start="小题的 `sums` 就是原题的 `level_sums`：层数不够 `k` 就交 -1，够就 `sort(reverse=True)` 从大到小排好，交出第 `k - 1` 个——这几行和小题一样。",
 base=[14, 15, 16, 17],
 steps=[
  S("自己把树分层", "小题直接给了分好的层 `levels`；原题只给树根 `root`，要自己一层一层找出来。",
    "`current = [root]` 装第一层；`while current:` 一层层走：准备 `next_level = []`，把每个节点的左右孩子放进去，再 `current = next_level` 换到下一层。", [4, 5, 7, 8, 9, 10, 11, 12, 13]),
  S("每层加起来记下", "小题用 `sums = [sum(level) for level in levels]` 一口气算完；原题的层是一边走一边找到的，只能一边走一边加。",
    "先准备空本子 `level_sums = []`，每走到一层，就把这层节点的值加起来记进去：`level_sums.append(sum(node.val for node in current))`。", [3, 6]),
  S("装进盒子", "LeetCode 规定答案要写在 `Solution` 盒子里，方法名叫 `kthLargestLevelSum`。",
    "把代码搬进 `class Solution:` 里，参数是树根 `root` 和 `k`，前面多一个 `self`，照着写就行。", [1, 2]),
 ],
 end="合起来：从树根开始一层层往下走，每层把值加起来记下，再把孩子收成下一层；分好层以后就是小题：不够 k 层交 -1，不然排好交出第 k 大。"))

D.append(dict(id="zt-number-of-good-leaf-nodes-pairs",
 start="小题的配对就是原题这三行：左边 `a` 步、右边 `b` 步，不超过 `distance` 就加上 `left[a] * right[b]`。小题的 `total` 原题叫 `good_pairs`；原题把「不超过」写进 `range(1, distance + 1 - a)`，省掉 `if`。",
 base=[15, 16, 17],
 steps=[
  S("表问孩子要", "小题直接给了 `left` 和 `right` 两张表；原题只有一棵树，表要自己问孩子要。",
    "写一个小帮手 `leaf_depths(node)`，交出一张表 `depths`；在里面用 `left = leaf_depths(node.left)`、`right = leaf_depths(node.right)` 问左右孩子要表（函数自己叫自己，叫递归）。", [5, 7, 13, 14]),
  S("最底下怎么交表", "递归要有停下来的地方：空节点下面没有叶子；叶子自己就是一片离爸爸 1 步的叶子。",
    "`if node is None:` 交出全 0 的表；左右都没孩子就是叶子，`depths[1] = 1` 再交出去。", [8, 9, 10, 11, 12]),
  S("合表往上交", "爸爸要的是「离爸爸几步」，比「离我几步」多 1 步，所以交上去之前要往后挪一格。",
    "`for d in range(1, distance):` 把 `left[d] + right[d]` 放进 `depths[d + 1]`，再 `return depths`。太远的叶子配不成对，就不记了。", [18, 19, 20]),
  S("每个节点都配一次", "小题只配一次；原题树里每个节点都要做一次配对，总数得放在小帮手外面一起数。",
    "外面放 `good_pairs = 0`，小帮手里写 `nonlocal good_pairs` 才能改它；从 `leaf_depths(root)` 开始问遍整棵树，最后 `return good_pairs`。", [3, 6, 22, 23]),
  S("装进盒子", BOX, "把代码搬进 `class Solution:` 的 `countPairs` 里，参数是 `root` 和 `distance`，前面多一个 `self`。", [1, 2]),
 ],
 end="合起来：每个节点先问左右孩子要「叶子离我几步」的表，像小题那样两边配对加进总数，再把两表合起来、每片叶子多 1 步交给爸爸，从树根问一遍就数完了。"))

D.append(dict(id="zt-minimum-distance-between-bst-nodes",
 start="小题的 `smallest` 和 `previous` 原题照样有：先设成 `float(\"inf\")` 和 `None`；有上一个数就相减、留下小的，再把自己记成上一个。只是小题的 `value` 原题换成节点上的数 `node.val`。",
 base=[3, 4, 10, 11, 12],
 steps=[
  S("按顺序走树", "小题直接给排好的 `nums`；原题是一棵二叉搜索树（左边都比自己小、右边都比自己大），要自己按从小到大把值拿出来。",
    "写小帮手 `visit(node)`：空节点就 `return`；先 `visit(node.left)`，再处理自己，最后 `visit(node.right)`。值就从小到大一个个出来，代替 `for value in nums`。", [5, 7, 8, 9, 13]),
  S("小帮手改外面的数", "`smallest` 和 `previous` 写在小帮手外面，在小帮手里直接改，会被当成新的名字。",
    "在 `visit` 里第一行写 `nonlocal smallest, previous`，说清楚改的就是外面那两个。", [6]),
  S("开走、交答案、装盒子", "原题要从树根出发走一遍，交出最小的差。" + BOX,
    "`visit(root)` 从树根开始走，然后 `return smallest`；整段放进 `class Solution:` 的 `minDiffInBST` 里。", [1, 2, 14, 15]),
 ],
 end="合起来：按「左边、自己、右边」走二叉搜索树，值就从小到大一个个出来，每来一个就和上一个相减，留下最小的差——这就是原题的解法。"))

D.append(dict(id="zt-count-nodes-equal-to-average-of-subtree",
 start="小题的 `matches` 原题照样有：倒着走到每个点，看「子树的和 `//` 个数」等不等于自己的值，等于就 `matches += 1`。小题的 `total`、`size` 原题叫 `subtree_sum`、`subtree_size`。",
 base=[11, 15, 16, 17],
 steps=[
  S("先把节点排成一队", "小题的点有编号，爸爸总比自己小；原题是真的树，没有编号，得自己排一个「孩子总在爸爸后面」的队。",
    "`order = [root]`，`for node in order:` 从队头一个个看，把左右孩子 `order.append` 到队尾。这样每个孩子都排在爸爸后面。", [3, 4, 5, 6, 7, 8]),
  S("倒着走这条队", "小题倒着数编号 `range(len(vals) - 1, -1, -1)`，孩子先算好；原题对应的是倒着走这条队。",
    "用 `for node in reversed(order):` 从队尾往前走，孩子排在后面，就一定先被算好。", [12]),
  S("爸爸问孩子要结果", "小题是孩子算好后加到爸爸身上；原题节点只知道孩子 `node.left`、`node.right`，不知道爸爸，所以反过来让爸爸去拿。",
    "用字典 `subtree_sum`、`subtree_size` 按节点记，空孩子记成 `{None: 0}`。每个点：和 = 左 + 右 + `node.val`，个数 = 左 + 右 + 1。", [9, 10, 13, 14]),
  S("装进盒子", BOX, "把代码搬进 `class Solution:` 的 `averageOfSubtree` 里，参数是树根 `root`，前面多一个 `self`。", [1, 2]),
 ],
 end="合起来：先把节点一层层排成一队，再倒着走，每个节点从孩子那里拿来和与个数、加上自己，看平均数是不是等于自己的值，数出一共有几个。"))

D.append(dict(id="zt-smallest-subtree-with-all-the-deepest-nodes",
 start="小题的 `dive` 原题照搬：空就交 `0, None`；问左右孩子各拿两个答案，哪边深就用哪边的、层数加 1。小题的 `ld`、`la` 原题叫 `left_depth`、`left_answer`，`t[1]`、`t[2]` 换成 `node.left`、`node.right`。",
 base=[3, 4, 5, 6, 7, 8, 9, 10, 11],
 steps=[
  S("一样深交出节点", "小题要交的是树根的值；原题要交的是那棵子树的根节点本身。",
    "两边一样深时，把 `return ld + 1, t[0]` 换成 `return left_depth + 1, node`，交出节点 `node` 自己，不是它的值。", [12]),
  S("从树根问、装盒子", "原题给的是树根 `root`。" + BOX,
    "用 `return dive(root)[1]` 拿出第二个答案交出去；把 `dive` 写进 `class Solution:` 的 `subtreeWithAllDeepest` 里面。", [1, 2, 13]),
 ],
 end="合起来：小帮手问左右孩子各有几层、答案是谁，哪边深就跟哪边，一样深就交出自己；从树根问一遍，第二个答案就是包住所有最深节点的最小子树。"))

D.append(dict(id="zt-univalued-binary-tree",
 start="小题的做法原题全有：`target` 记下树根的值，`stack` 先放树根，`while stack:` 一个个拿出来比，不一样就 `return False`，都比完交 `True`。小题的 `t[0]` 原题写成 `node.val`。",
 base=[3, 4, 5, 6, 7, 8, 13],
 steps=[
  S("孩子换成左右", "小题的树是列表，孩子在 `t[1]`、`t[2]`；原题是节点 `TreeNode`，孩子叫 `node.left`、`node.right`。",
    "把 `for child in (t[1], t[2]):` 拆成两句：`if node.left:` 就放进 `stack`，`if node.right:` 也放进去。", [9, 10, 11, 12]),
  S("装进盒子", "LeetCode 规定答案要写在 `Solution` 盒子里，方法名叫 `isUnivalTree`。",
    "把代码搬进 `class Solution:` 里，参数 `tree` 换成树根 `root`，前面多一个 `self`。", [1, 2]),
 ],
 end="合起来：记下树根的数字，用一摞盘子把每个节点拿出来比，有一个不一样就交 False，孩子放进盘子接着比，全都一样就交 True。"))

D.append(dict(id="zt-number-of-nodes-in-the-sub-tree-with-the-same-label",
 start="小题的进出差原题照搬：`stack = [(0, False)]` 一件件拿事，走进时把此刻的数先存进 `answer[node]`，放一张收尾的 `(node, True)`，收尾时用现在的数减它，最后交出 `answer`。",
 base=[8, 10, 11, 12, 14, 16, 20, 24],
 steps=[
  S("按字母分开数", "小题数子树里所有的点；原题只数和自己字母一样的点，所以每个字母要分开数。",
    "`seen` 从一个数换成 `seen = Counter()`。先拿出 `letter = labels[node]`，进出都只看 `seen[letter]`：进来存 `answer[node] = seen[letter]`，再 `seen[letter] += 1`。", [7, 13, 15, 18, 19]),
  S("自己建邻居名单", "小题直接给每个点的孩子 `children`；原题只给连线 `edges`，线也不说谁是爸爸。",
    "准备 `graph = [[] for _ in range(n)]`，每条线 `for a, b in edges:` 两头互相记成邻居。走的时候改成 `for child in graph[node]:`。", [3, 4, 5, 6, 21]),
  S("别走回爸爸", "邻居名单里也有爸爸，不拦住的话会从孩子又走回爸爸，没完没了。",
    "用 `visited = [False] * n` 打勾，走进一个点就 `visited[node] = True`；邻居 `if not visited[child]:` 才当成孩子放进栈。", [9, 17, 22, 23]),
  S("装进盒子", BOX, "把代码搬进 `class Solution:` 的 `countSubTrees` 里，参数是 `n`、`edges`、`labels`，前面多一个 `self`。", [1, 2]),
 ],
 end="合起来：先用连线建好双向邻居名单，再用待办栈走树；走进一个点记下它的字母此刻数到几，收尾时用现在的次数减它，就是子树里同字母的点数。"))

D.append(dict(id="zt-k-th-smallest-in-lexicographical-order",
 start="小题的 `count_prefix` 就是原题的小帮手 `count_starting_with`：从 `first`、`last` 一层层往下数，每层加上 `min(last, n) - first + 1`，里面一行没变。只是 `n` 不用传进来，直接用外面的。",
 base=[3, 4, 5, 6, 7, 8, 9, 10, 11],
 steps=[
  S("从 1 出发走几步", "小题只数一枝有几个；原题要找字典顺序的第 `k` 个。字典顺序像走一棵树：1 下面是 10、11……，1 的右边兄弟是 2。",
    "先站在 `current = 1`，它已经是第 1 个，所以 `k -= 1`，再 `while k > 0:` 一步步走。", [13, 14, 15]),
  S("整枝跳还是往下走", "一个一个走太慢，`n` 可能很大。用小题数出一整枝有几个，就能整枝跳过去。",
    "`size = count_starting_with(current)`；`if size <= k:` 答案不在这枝，`k -= size`、`current += 1` 跳到兄弟；`else:` 就往下一层，`k -= 1`、`current *= 10`。", [16, 17, 18, 19, 20, 21, 22]),
  S("交答案、装盒子", "步数用完时站着的数就是答案。" + BOX,
    "最后 `return current`；把小帮手和这些都放进 `class Solution:` 的 `findKthNumber` 里，小帮手写在方法里面。", [1, 2, 23]),
 ],
 end="合起来：从 1 出发，用小题数出当前这一整枝有几个数；步数够就整枝跳到右边兄弟，不够就往下走一层，步数用完时站着的数就是第 k 个。"))

D.append(dict(id="zt-longest-common-suffix-queries",
 start="小题的 `common` 倒着一个个比字母，不一样就 `break`，一样就多一个。原题查询时也这样：`for letter in reversed(query)`，树上没路就 `break`，有路就往下走一步，相同的结尾又长一个字母。",
 base=[20, 21, 22, 23],
 steps=[
  S("词倒着挂进字典树", "小题每个查询都和每个词比一遍；原题词和查询都很多，太慢。把词倒着存成字典树（按字母分叉的树），结尾相同就走同一条路。",
    "`children = [{}]` 记每个点后面的路；每个词从树根 `node = 0` 出发，`for letter in reversed(word):` 走，没路就新开一个点 `children.append({})`，再走过去。", [3, 5, 8, 9, 10, 11, 12, 14]),
  S("每个点记最好的词", "小题一样长时挑更短、再一样挑更前面的，用 `-len(word)` 来比；原题提前在每个点上把这个答案记好。",
    "`best` 记走到每个点最短的词：新点先 `best.append(index)`；走到老点时，`if len(word) < len(wordsContainer[best[node]]):` 才换。一样长不换，前面的词留着。", [4, 13, 15, 16]),
  S("树根也要比一比", "一个字母都对不上时，相同的结尾长度是 0，所有词都算数，也要挑最短最前的，这就是树根 0 号点。",
    "每个词都和树根记的词比：`if len(word) < len(wordsContainer[best[0]]):` 就 `best[0] = index`。", [6, 7]),
  S("一个个查、交答案", "小题只查一个词；原题要一个个查，交出一串位置。",
    "`for query in wordsQuery:` 每次从 `node = 0` 出发倒着走，停下后 `answer.append(best[node])`；最后 `return answer`。", [17, 18, 19, 24, 25]),
  S("装进盒子", BOX, "把代码搬进 `class Solution:` 的 `stringIndices` 里，参数是 `wordsContainer` 和 `wordsQuery`，前面多一个 `self`。", [1, 2]),
 ],
 end="合起来：先把每个词倒着挂进字典树，每个点记下最短最靠前的词；查询也倒着走，走不动就停，停下那个点记的词，就是结尾最像的那个。"))

D.append(dict(id="zt-longest-happy-string",
 start="小题的判断原题第 13 行照搬：最后两个都是它 `result[-1] == result[-2] == letter`，就不能再放。小题的 `s` 原题叫 `result`，`first` 叫 `letter`；没有第二个字母时小题交 `\"\"`，原题直接 `break` 停下。",
 base=[13, 14, 15],
 steps=[
  S("用堆排出顺序", "小题直接给排好的 `order`；原题只给三个个数，而且每放一个字母个数就变，顺序要随时重排。",
    "`import heapq`，准备 `heap = []`，把还剩着的字母以 `(-count, letter)` 放进去：负数越小越靠前，剩得多的就排在最前面。", [1, 6, 7, 8, 9]),
  S("拿第一个和第二个", "小题的 `order[0]`、`order[1]` 是现成的；原题要从堆里拿出来。",
    "`heapq.heappop(heap)` 拿出剩得最多的 `letter`；要换时再拿一次第二多的 `second_letter`，放进 `result` 把两个隔开。", [12, 16, 17]),
  S("用掉一个放回堆", "小题只挑一次；原题要一直拼下去，用掉的字母个数要减 1，没用上的也得放回去。",
    "负的个数加 1，`if second_negative + 1 < 0:` 还剩就放回；没用上的 `heapq.heappush(heap, (negative, letter))` 原样放回。`else:` 不会三连就放 `letter`，同样减 1 放回。", [18, 19, 20, 21, 22, 23, 24]),
  S("一直拼、装盒子", "原题要一直拼到拼不了，交出整个字符串。" + BOX,
    "`result = []` 装字母，`while heap:` 一直拼；最后 `return \"\".join(result)` 连成字符串；整段放进 `class Solution:` 的 `longestDiverseString` 里。", [4, 5, 10, 11, 25]),
 ],
 end="合起来：每轮从堆里拿剩得最多的字母，像小题那样看会不会三个连着；会就换第二多的，用掉的减 1 放回堆，没有第二个就停，最后把字母连成字符串。"))

D.append(dict(id="zt-find-servers-that-handled-most-number-of-requests",
 start="小题的 `if not free:` 原题照样有：没有空闲的服务器，这个请求就扔掉，小题交 -1，原题用 `continue` 去看下一个。小题用 `(s - i) % k` 算转几步，原题的号码牌里也是它。",
 base=[13, 14],
 steps=[
  S("号码牌放进堆", "小题每次都把 `free` 全比一遍，请求一多就太慢；原题想每次一下子就拿到要找的那台。",
    "给空闲的服务器发号码牌 `i + (server - i) % k`，放进堆 `free`，号码最小的就是转圈先碰到的。一开始 `free = list(range(k))`；接活时 `heapq.heappop(free) % k` 变回编号。", [1, 6, 15]),
  S("忙的另放一堆", "小题直接告诉你谁空闲；原题要自己管：接了活的服务器要忙一阵，忙完才能再接。",
    "`busy` 堆放（忙完时间, 编号），接活就 `heapq.heappush(busy, (arrival[i] + load[i], server))`。新请求来时，`while busy and busy[0][0] <= arrival[i]:` 把忙完的拿出来，发新号码牌放回 `free`。", [7, 10, 11, 12, 17]),
  S("请求一个个来", "小题只处理一个请求 `i`；原题有一串请求，要按顺序一个个处理，还要记每台接了几个。",
    "`for i in range(len(arrival)):` 一个个来；`handled = [0] * k` 一开始全是 0，接下请求的那台 `handled[server] += 1`。", [8, 9, 16]),
  S("找最忙的、装盒子", "原题要交出接请求最多的那几台。" + BOX,
    "`most = max(handled)` 找出最多是几个，把等于 `most` 的编号都收集起来交出；整段放进 `class Solution:` 的 `busiestServers` 里。", [4, 5, 18, 19]),
 ],
 end="合起来：每个请求来时，先把忙完的服务器按新号码牌放回空闲堆；空闲堆空就扔掉请求，不然拿号码最小的那台接活、记一次、放进忙碌堆，最后交出接得最多的几台。"))

D.append(dict(id="zt-maximum-number-of-points-from-grid-queries",
 start="小题的做法原题都有：询问按值从小到大排好，`for index in order:` 一个个处理，堆顶比询问小就拿出来、`points += 1`，再把分数填进 `answer[index]`。小题的 `heap` 原题叫 `frontier`。",
 base=[1, 8, 12, 13, 14, 15, 16, 18, 23, 24],
 steps=[
  S("堆里记下哪一格", "小题拿出来只要数一下；原题要知道踩到的是哪一格，才能接着找它的邻居。",
    "堆里每项放（格子的数字, 行, 列），比大小时先比数字；拿出来写成 `_, r, c = heapq.heappop(frontier)`，`r`、`c` 就是行和列。", [17]),
  S("从左上角连着走", "小题所有格子一开始都在堆里；原题要从左上角出发连着走，只有踩过的格子旁边的才能踩。",
    "一开始 `frontier = [(grid[0][0], 0, 0)]` 只放左上角；每踩上一格，就看它下上右左四个邻居，用 `heapq.heappush(frontier, (grid[nr][nc], nr, nc))` 放进堆。", [9, 19, 22]),
  S("出界和重复都不要", "邻居可能在表格外面，也可能已经进过堆，同一个格子不能放两次、数两次。",
    "先量出 `rows`、`cols`；打勾表 `seen` 里左上角先打勾。邻居要满足 `0 <= nr < rows and 0 <= nc < cols and not seen[nr][nc]`，才 `seen[nr][nc] = True` 再放进堆。", [6, 7, 10, 11, 20, 21]),
  S("装进盒子", BOX, "把代码搬进 `class Solution:` 的 `maxPoints` 里，参数是 `grid` 和 `queries`，前面多一个 `self`。", [4, 5]),
 ],
 end="合起来：询问从小到大排好，堆里一开始只有左上角；每次拿出最小的格子，比询问小就踩上、分数加 1，再把没打勾的邻居放进堆，踩不动了就把分数填给这个询问。"))

D.append(dict(id="zt-minimum-pair-removal-to-sort-array-ii",
 start="小题的 `nums = nums[:]` 原题叫 `values = nums[:]`，都在复印件上改；数次数的 `count` 原题叫 `operations`：每合并一次加 1，最后交出去。",
 base=[6, 15, 36, 37],
 steps=[
  S("用堆找最小的一对", "小题每次用 `min` 把所有相邻的对重新比一遍；原题数很多，这样太慢。",
    "`import heapq`；把每对 `(values[i] + values[i + 1], i)` 放进列表，`heapq.heapify(heap)` 变成堆；每次 `heapq.heappop(heap)` 拿出和最小的。和一样就比位置，正好选最左边。", [1, 5, 9, 10, 17]),
  S("记邻居代替挪数组", "小题用 `nums[i:i + 2]` 把两个数换成一个，后面的数都要往前挪，数一多就太慢。",
    "`left`、`right` 记每个位置左右邻居是谁。合并 `i` 和右邻居 `j = right[i]`：`values[i] = pair_sum`，`right[i] = after` 跳过 `j`，`left[after] = i`。", [7, 8, 18, 21, 22, 31, 33, 34]),
  S("扔掉过时的纸条", "合并以后，堆里有些对已经不在了，或者和已经变了，可是堆里没法直接删掉。",
    "拿出来先检查：`if j == n or values[i] + values[j] != pair_sum:` 就 `continue` 扔掉。被吃掉的 `j` 记成 `right[j] = n`，以后一看就认得出。", [19, 20, 35]),
  S("新的一对放进堆", "合并出来的新数会和左右邻居组成新的对，堆里得有它们，以后才找得到。",
    "左边有邻居 `if before >= 0:` 就放进 `(values[before] + pair_sum, before)`；右边有邻居 `if after < n:` 就放进 `(pair_sum + values[after], i)`。", [24, 27, 28, 32]),
  S("坏地方只改附近", "小题每轮用 `any` 把整排看一遍有没有左比右大；原题太慢，改成记个数 `bad`，合并时只有附近会变。",
    "开头数一遍 `bad`；合并时先减掉 `i` 和 `j` 之间、左右邻居那两处原来的坏地方，再加上和新数比出来的；`while bad > 0:` 到 0 就停。", [11, 12, 13, 14, 16, 23, 25, 26, 29, 30]),
  S("装进盒子", BOX, "把代码搬进 `class Solution:` 的 `minimumPairRemoval` 里，前面多一个 `self`。", [3, 4]),
 ],
 end="合起来：用堆拿出和最小的一对，过时的扔掉；用左右邻居记号把两个数合成一个，把新的对放进堆，只改合并处附近的坏地方个数，到 0 就停，交出合并次数。"))

for d in D:
    with open(os.path.join(OUT, d['id'] + '.json'), 'w', encoding='utf-8') as f:
        json.dump({k: d[k] for k in ('id', 'start', 'base', 'steps', 'end')}, f, ensure_ascii=False, indent=1)
print(len(D))
