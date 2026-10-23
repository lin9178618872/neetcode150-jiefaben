import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'tiyi', 'evo')

def S(title, why, how, lines):
    return {'title': title, 'why': why, 'how': how, 'lines': lines}

BOX = '装进 LeetCode 的盒子'
def box(name, lines, extra=''):
    return S(BOX, 'LeetCode 规定答案要写在 `Solution` 这个盒子里，方法名叫 `%s`。%s' % (name, extra),
             '把代码搬进 `class Solution:` 里，照着题目写好方法名，参数前面多一个 `self`，照着写就行。', lines)

D = {}

D['zt-find-minimum-time-to-finish-all-jobs'] = dict(
    start='小题的小帮手 `place(i)`、本子 `loads`、答案 `best` 原题都有，名字都一样：`if i == len(order):` 就是分完了；没分完就把这份交给一个人，`place(i + 1)` 去分下一份，回来再减掉。',
    base=[6, 8, 10, 18, 20, 21],
    steps=[
        S('两个人换成 k 个人', '小题只有 A、B 两个人；原题有 `k` 个工人，工作要分给他们。',
          '本子做成 `loads = [0] * k`，`for worker in range(k)` 一个一个试；先算 `new_load = loads[worker] + order[i]`，再 `loads[worker] = new_load` 交给他，回来减掉收回。', [4, 12, 13, 17, 19]),
        S('大的工作先分', '人多了、工作多了，分法多得数不清，要想办法少试几种。先分大的，能更早找到好的分法。',
          '用 `order = sorted(jobs, reverse=True)` 把工作从大到小排好，后面都用 `order`；`best = sum(order)` 先当作全给一个人做。', [3, 5]),
        S('不比 best 少就不分', '小题每种分法都走到底，再用 `min` 比。原题分到一半，某人的时间已经不比 `best` 少了，再分下去也不会更好。',
          '在 `if` 里写上 `new_load >= best` 就 `continue` 跳过。这样能走到底的分法一定更好，所以直接 `best = max(loads)`；要在小帮手里改它，先写 `nonlocal best`。', [7, 9, 14, 15]),
        S('时间一样的人只试一个', '两个工人手上的时间一样多，这份工作给谁，结果都一样，试两遍是白费力气。',
          '每一轮准备一个集合 `tried = set()`；同一个 `if` 里再用 `or` 加上 `loads[worker] in tried`，试过就跳过；没试过就 `tried.add(loads[worker])` 记下来。', [11, 16]),
        box('minimumTimeRequired', [1, 2], '还多给了工人数 `k`。'),
    ],
    end='合起来：工作从大到小排好，一份一份交给 k 个工人里的一个；太慢的、和别人时间一样的都跳过；分完就记下新的最好答案，最后交出 `best`。')

D['zt-next-special-palindrome-number'] = dict(
    start='小题的 `odd` 就是原题的 `odd_digits`，`counts` 就是 `half_counts`，`out` 就是 `specials`：奇数次的放中间，只摆左半边，拼成 `half + middle + half[::-1]`，拿走一个再放回去。',
    base=[6, 9, 10, 16, 18, 19, 20, 22],
    steps=[
        S('帮手带着东西走', '原题的 `build` 不写在里面，是盒子里另一个方法，看不到外面的名字，所以要把要用的东西都带着走。',
          '写成 `def build(self, counts, remaining, half, middle, specials)`：用 `remaining` 记左半边还差几位，`if remaining == 0:` 就装进去再 `return`；往下摆时写 `remaining - 1`。', [14, 15, 17, 21]),
        S('一组一组挑数字', '小题直接给你 `digits`；原题没给，要把 1 到 9 里所有可能的组合都试一遍。',
          '用 `for mask in range(1, 512)` 当 9 个开关，`digits = [d for d in range(1, 10) if mask >> (d - 1) & 1]` 挑出开着的数字。', [4, 5]),
        S('拼不成就换下一组', '小题拼不成就交出空列表；原题在一圈里，拼不成要换下一组，太长的也用不着。',
          '总长太长或者奇数次的数字不止一个，就用 `continue` 跳过这一组，换下一个 `mask`；能拼成的，就叫 `self.build(half_counts, sum(digits) // 2, "", middle, specials)` 去摆左半边。', [7, 8, 11]),
        S('挑比 n 大的最小那个', '小题交出全部回文数；原题只要比 `n` 大的、最小的那个特殊数。',
          '先准备 `specials = []` 装下所有组造出的数，最后 `return min(x for x in specials if x > n)`。', [3, 12]),
        box('specialPalindrome', [1, 2]),
    ],
    end='合起来：用 mask 挑出每一组数字，能拼成回文的就只摆左半边、照镜子拼出所有特殊数，最后挑比 n 大的最小那个交出去。')

D['zt-sliding-puzzle'] = dict(
    start='小题的 `s` 就是原题的 `state`：用 `state.index("0")` 找空格，拆成 `list(state)`、对调两格、`"".join(cells)` 连回去，没见过的才排队，找不到就交出 -1，都和小题一样。',
    base=[14, 16, 18, 19, 20, 21, 25],
    steps=[
        S('板子连成一串', '小题一开始就是一串字；原题给的是 2 行 3 列的板子，要先连成一串，才能用小题的办法。',
          '`start = "".join(str(number) for number in board[0] + board[1])` 把两行接起来；解开的样子也连成 `goal = "123450"`。', [6, 7]),
        S('查邻居表换格子', '小题空格只能和左右换；原题是板子，上下左右都能换，连成一串后不能再简单地加减 1。',
          '先写好 `neighbors` 表，里面第几张小名单就记第几格挨着哪些格子；换的时候用 `for spot in neighbors[zero]`，也不用再查出没出界。', [5, 17]),
        S('袋子记见过，另外数圈', '小题用字典 `steps` 同时记「见过」和「几步」；原题把两件事分开做。',
          '`seen = {start}` 记见过，`moves = 0` 数圈；`while queue:` 里用 `for _ in range(len(queue)):` 做完一圈就 `moves += 1`；新样子先 `seen.add(next_state)`，碰到 `goal` 就 `return moves`。', [8, 10, 11, 12, 15, 22, 24]),
        S('换成 deque 排队', '小题用 `for s in queue` 一边走一边往后加；原题要一圈一圈数，得从队伍前面拿走。',
          '从工具箱拿来 `deque`，`queue = deque([start])`；每次 `state = queue.popleft()` 拿出最前面的，新样子 `queue.append(next_state)` 排到后面。', [1, 9, 13, 23]),
        box('slidingPuzzle', [3, 4]),
    ],
    end='合起来：把板子连成一串，排队一圈一圈往外找，空格查邻居表和挨着的砖对调，没见过的才排队，第一次碰到 "123450" 就交出圈数。')

D['zt-maximum-candies-you-can-get-from-boxes'] = dict(
    start='小题的 `unlocked`、`opened`、`queue` 和小帮手 `try_open` 原题都有：能开又没开过就记下、排进队伍；拆到钥匙就 `unlocked[key] = 1`，再 `try_open(key)` 试一次。',
    base=[4, 6, 8, 10, 11, 19, 20, 21],
    steps=[
        S('盒子要在手里', '小题的盒子全在你手里；原题只有 `initialBoxes` 在手里，别的要从盒子里找出来。',
          '加一本 `have_box = [False] * n`；条件改成 `if have_box[box] and unlocked[box] and not opened[box]:`；一开始 `for box in initialBoxes:` 先记到手里，再 `try_open(box)`。', [3, 5, 9, 12, 13, 14]),
        S('盒子里还有盒子', '小题的盒子里只有钥匙；原题的盒子里还装着别的盒子。',
          '拆一个盒子时，再 `for inner in containedBoxes[box]:`，用 `have_box[inner] = True` 记到手里，再 `try_open(inner)` 试一试。', [22, 23, 24]),
        S('数糖果', '小题数开了几个盒子；原题要数一共拿到多少颗糖。',
          '先 `total = 0`，每拆一个盒子就 `total += candies[box]`，最后 `return total`。', [15, 18, 25]),
        S('换成 deque 排队', '小题用 `for b in queue` 一边走一边往后加；原题换成两头都能进出的 `deque`。',
          '`queue = deque()`，`while queue:` 只要还有盒子，就 `box = queue.popleft()` 从最前面拿一个出来拆。', [7, 16, 17]),
        box('maxCandies', [1, 2]),
    ],
    end='合起来：手里的盒子能开就开，开了就拿糖、拿钥匙、拿里面的盒子，每拿到新东西就再试着开一次，队伍空了交出糖果总数。')

D['zt-minimum-number-of-operations-to-make-x-and-y-equal'] = dict(
    start='小题的 `num` 就是原题的 `number`：字典 `steps` 记步数，碰到 `y` 交出步数，能被 5 整除就 `choices.append(number // 5)`，没走过的才记下、排队，都和小题一样。',
    base=[6, 10, 11, 15, 16, 17, 19, 20, 21],
    steps=[
        S('多两种变法', '小题只能减 1 和除以 5；原题还能加 1，能被 11 整除时还能除以 11。',
          '改成 `choices = [number - 1, number + 1]`，再加上 `if number % 11 == 0:` 就 `choices.append(number // 11)`。', [12, 13, 14]),
        S('定个上界', '能加 1 以后，数会越涨越大，队伍永远排不完。往上走太多只会白费步数。',
          '定好 `limit = x + 11`，条件改成 `if 0 < nxt <= limit and nxt not in steps:`，超过上界的就不去。', [5, 18]),
        S('x 不比 y 大', '小题说好 y 不比 x 大；原题的 x 可能更小，这时除法帮不上忙。',
          '一开头加上 `if x <= y:`，就直接 `return y - x`：一步一步加 1 就行。', [3, 4]),
        S('换成 deque 排队', '小题用 `for num in queue` 一边走一边往后加；原题换成两头都能进出的 `deque`。',
          '`queue = deque([x])`，`while queue:` 里用 `number = queue.popleft()` 从最前面拿出一个数。', [7, 8, 9]),
        box('minimumOperationsToMakeEqual', [1, 2]),
    ],
    end='合起来：x 不比 y 大就直接加；否则从 x 排队一圈圈往外找，每个数试减 1、加 1、除 11、除 5，不超上界、没走过的才排队，第一次碰到 y 就交出步数。')

D['zt-sum-of-distances-in-tree'] = dict(
    start='小题的答案本子 `answer = [0] * n` 原题照抄，最后 `return answer` 也一样。小题「挪一步：近的点少 1、远的点多 1」那个公式，原题也要用。',
    base=[19, 23],
    steps=[
        S('先记下邻居', '小题的点排成一条线，谁挨着谁一看就知道；原题是树，要先把每条连线记下来。',
          '做好 `neighbors = [[] for _ in range(n)]`，`for a, b in edges:` 两头都记：`neighbors[a].append(b)`、`neighbors[b].append(a)`。', [3, 4, 5, 6]),
        S('排队记爸爸和深度', '线上第 i 个点离 0 号点就是 i 步；树上要自己走一遍，才知道每个点的爸爸和深度。',
          '`parent = [-1] * n`、`depth = [0] * n`、`order = [0]`；`for node in order:` 看每个邻居 `child`，`if child != parent[node]:` 就记爸爸、深度加 1、`order.append(child)`。', [7, 8, 9, 10, 11, 12, 13, 14, 15]),
        S('0 号点的答案', '小题 0 号点的答案是 `sum(range(n))`，因为第 i 个点离它 i 步；树上每个点离 0 号点的步数就是它的深度。',
          '改成 `answer[0] = sum(depth)`，把所有深度加起来。', [20]),
        S('倒着数每枝几个点', '小题往右挪一步，右边有 `n - i` 个点变近；树上从爸爸挪到孩子，变近的是孩子那一枝，要先数出来。',
          '`subtree_size = [1] * n`，再 `for node in reversed(order[1:]):` 从深往浅看，`subtree_size[parent[node]] += subtree_size[node]` 加到爸爸身上。', [16, 17, 18]),
        S('从爸爸挪到孩子', '小题从左边那个点 `answer[i - 1]` 挪过来；树上要从爸爸挪过来。',
          '`for node in order[1:]:` 从上往下，`answer[node] = answer[parent[node]] + n - 2 * subtree_size[node]`，公式和小题一样，`size` 换成那一枝的点数。', [21, 22]),
        box('sumOfDistancesInTree', [1, 2]),
    ],
    end='合起来：先排队走一遍记下爸爸和深度，倒着数出每一枝几个点；0 号点的答案是深度总和，再从爸爸挪到孩子，用小题的公式算出每个点。')

D['zt-minimum-score-of-a-path-between-two-cities'] = dict(
    start='小题的 `neighbors`、`seen`、`queue` 原题照搬：从城市 1 出发排队，`if not seen[next_city]:` 就标记、再排队——和小题走遍城市 1 这一片一模一样。',
    base=[3, 7, 8, 9, 11, 15, 16, 17],
    steps=[
        S('路多了长度', '小题的路只连着两个城；原题每条路还有长度 `distance`。',
          '`for a, b, distance in roads:` 一次拿出三样，名单上记成一对：`neighbors[a].append((b, distance))`、`neighbors[b].append((a, distance))`。', [4, 5, 6]),
        S('把一对拆开', '名单上现在是一对一对的，要把城市和路长分开拿出来。',
          '先 `city = queue.popleft()` 叫出城市，再 `for next_city, distance in neighbors[city]:` 拆开；`next_city` 就是小题的 `d`。', [12, 13]),
        S('一路比出最短的路', '小题交出能到的城市；原题要这一片里最短的那条路，因为路能来回走，哪条都能绕进路线里。',
          '先 `smallest = float("inf")`，每看到一条路就 `smallest = min(smallest, distance)`，最后 `return smallest`。', [10, 14, 18]),
        box('minScore', [1, 2]),
    ],
    end='合起来：从城市 1 排队走遍连着的这一片，路上看到的每条路都比一比长度，走完交出最短的那条，就是最小分数。')

D['zt-minimum-number-of-flips-to-convert-binary-matrix-to-zero-matrix'] = dict(
    start='小题的 `masks` 就是原题的 `flip_masks`，`m` 就是 `mask`：从 `steps = {start: 0}` 出发，用 `state ^ mask` 翻面，没见过才记步数、排队，到 0 就交出步数，和小题一样。',
    base=[23, 27, 28, 29, 30, 31, 32, 33, 34],
    steps=[
        S('板子变成一个数', '小题是一排灯，第 i 盏就是第 i 位；原题是板子，要先给每个格子编个号。',
          '量出 `rows`、`cols`，第 `r` 行第 `c` 格是 `r * cols + c` 号；从 `start = 0` 开始，两层 `for` 看每格，是 1 就 `start |= 1 << (r * cols + c)`。', [6, 7, 8, 9, 10, 11, 12]),
        S('每格做一张卡片', '小题点一盏灯，翻自己和左右两盏；原题点一格，翻自己和上下左右五格。',
          '`flip_masks = []`；每格从 `mask = 0` 开始，五个方向 `dr, dc` 算出 `nr`、`nc`，没出界就 `mask |= 1 << (nr * cols + nc)`，做完 `flip_masks.append(mask)`。', [13, 14, 15, 16, 17, 18, 19, 20, 21, 22]),
        S('换成 deque 排队', '小题用 `for state in queue` 一边走一边往后加；原题换成两头都能进出的 `deque`。',
          '从工具箱拿来 `deque`，`queue = deque([start])`，`while queue:` 里用 `state = queue.popleft()` 拿出最前面的样子。', [1, 24, 25, 26]),
        box('minFlips', [4, 5]),
    ],
    end='合起来：把板子变成一个数，给每格做一张翻面卡片，再从开始的样子排队一圈圈用异或翻面，第一次变成 0 就交出点了几下。')

D['zt-minesweeper'] = dict(
    start='小题整个 `count_mines` 都在原题里：`mines = 0`，`dr`、`dc` 各取 -1、0、1，算出 `nr`、`nc`，是 `\'M\'` 就 `mines += 1`。原题每翻一格就做一次。',
    base=[15, 16, 17, 18, 19, 22, 23],
    steps=[
        S('先量好行和列', '原题要一遍一遍问有没有出界，每次都写 `len(board)` 太长。',
          '先用 `rows = len(board)` 记下有几行，用 `cols = len(board[0])` 记下有几列；问有没有出界时，就改成 `0 <= nr < rows` 和 `0 <= nc < cols`，又短又清楚。', [3, 4, 20]),
        S('点到雷就结束', '小题只数雷；原题要先看点到的是不是雷，是雷游戏就结束了。',
          '`start_r, start_c = click` 拆开位置；`if board[start_r][start_c] == \'M\':` 就改成 `\'X\'`，再 `return board`。', [5, 6, 7, 8]),
        S('写上数字或 B', '小题交出雷的个数；原题要把它写在盘面上。',
          '`if mines > 0:` 就 `board[r][c] = str(mines)`；`else:` 一颗都没有，就写 `\'B\'`。', [24, 25, 26, 27]),
        S('没雷就接着翻', '一颗雷都没有的格子，周围也要一起翻开；翻出来的空白格又要接着翻。',
          '数雷时顺便 `neighbors.append((nr, nc))` 记下邻居；准备一摞 `stack = [(start_r, start_c)]`，`while stack:` 里 `r, c = stack.pop()`；没雷就 `stack.extend(neighbors)`。', [9, 10, 11, 14, 21, 28]),
        S('翻过的不再翻', '一个格子可能被好几个邻居放进那一摞，翻过的再翻一次就乱了。',
          '拿出格子先看 `if board[r][c] != \'E\':`，不是没翻开的空地就 `continue`。', [12, 13]),
        box('updateBoard', [1, 2, 29], '最后要交出盘面。'),
    ],
    end='合起来：点到雷就改成 X；否则从点的格子开始一格格翻，每格用小题数周围的雷，有雷写数字，没雷写 B 再把邻居放进那一摞接着翻。')

D['zt-circular-array-loop'] = dict(
    start='小题的 `n = len(nums)`、`current = start`、`(current + nums[current]) % n` 原题都有：原题先把下一格叫 `next_index`，再 `current = next_index` 走过去。',
    base=[3, 9, 12, 17],
    steps=[
        S('记号写出发编号', '小题只从一格出发，记 `True` 就够了；原题从每格都出发，要分清是这次走过还是以前走过。',
          '`seen` 换成 `visited_by = [-1] * n`，-1 是没人走过；`while visited_by[current] == -1:` 一直跳，每到一格写上 `visited_by[current] = start`。', [4, 10, 11]),
        S('每格都当出发点', '小题直接给你 `start`；原题要看从所有格子出发有没有圈。',
          '`for start in range(n):` 一格一格试；以前走过的 `if visited_by[start] != -1:` 就 `continue`，结果早就知道了。', [5, 6, 7]),
        S('方向变了就停', '原题的圈要方向一致，也不能只有一格（原地跳回自己）。',
          '出发时记下 `forward = nums[start] > 0`；`if (nums[next_index] > 0) != forward or next_index == current:` 就 `break`，换下一个出发点。', [8, 13, 14]),
        S('跳回这次的格子才算圈', '小题跳到走过的格子就交出下标；原题只有跳回这次写过的格子才算圈，以前那次走过的不算。',
          '`if visited_by[next_index] == start:` 就 `return True`；所有出发点都试完还没有，就 `return False`。', [15, 16, 18]),
        box('circularArrayLoop', [1, 2]),
    ],
    end='合起来：从每格出发绕圈跳，一路写上出发编号；方向变了或原地跳就停，跳回这次写过的格子就是圈，全试完没有就交出 False。')

D['zt-number-of-ways-to-assign-edge-weights-i'] = dict(
    start='小题几乎整个搬进了原题：`n = len(edges) + 1`、邻居名单 `neighbors`、深度表 `depth`、从 1 号点一层层往外走。小题的 `nb` 在原题叫 `neighbor`。',
    base=[6, 7, 8, 9, 10, 11, 12, 16, 17, 18, 19],
    steps=[
        S('换成 deque 排队', '小题用 `for node in queue` 一边走一边往后加；原题换成两头都能进出的 `deque`。',
          '从工具箱拿来 `deque`，`queue = deque([1])`；`while queue:` 里用 `node = queue.popleft()` 拿出最前面的点。', [1, 13, 14, 15]),
        S('最深几条边变成填法', '小题交出最深几条边；原题要的是填法有几种：前面的边随便填 1 或 2，最后一条只有一种能让总和是奇数。',
          '先 `deepest = max(depth)`，再 `return pow(2, deepest - 1, 10**9 + 7)`，第三个数让它边算边取余数。', [20, 21]),
        box('assignEdgeWeights', [4, 5]),
    ],
    end='合起来：先用小题排队一层层走，求出最深的点离根几条边，再算 2 的「边数减 1」次方，就是让总和变奇数的填法个数。')

D['zt-all-ancestors-of-a-node-in-a-directed-acyclic-graph'] = dict(
    start='小题的 `children`、`stack` 原题都有，小题的 `a, b` 原题叫 `start, end`：从 `source` 出发，`stack.pop()` 拿点，没到过的就标记、放进那一叠，和小题一样。',
    base=[3, 4, 5, 9, 10, 11, 12, 13, 14, 16],
    steps=[
        S('每个点轮流出发', '小题只从一个 `source` 出发；原题要每个点的祖先，所以每个点都要当一次出发点。',
          '`for source in range(n):` 从小到大轮流做小题，每次都重新 `seen = [False] * n`，换一个出发点就重新记。', [7, 8]),
        S('走到谁就记进谁的名单', '小题交出走到的点；原题要倒过来想：从 `source` 走到 `child`，`source` 就是它的祖先。',
          '先做 `ancestors = [[] for _ in range(n)]`，走到 `child` 时 `ancestors[child].append(source)`；出发点从小到大，名单自动排好序，最后 `return ancestors`。', [6, 15, 17]),
        box('getAncestors', [1, 2]),
    ],
    end='合起来：每个点从小到大轮流出发，顺着箭头往深处走，走到哪个点就把出发点写进它的祖先名单，最后交出所有名单。')

D['zt-most-profitable-path-in-a-tree'] = dict(
    start='小题的 `bob_time = [n] * n`、`node = bob` 原题照搬：每一秒记下 `bob_time[node] = second`，再 `node = parent[node]` 往爸爸走，和小题一样。',
    base=[17, 18, 20, 21],
    steps=[
        S('排队记爸爸和深度', '小题直接给了 `parent`；原题只给了边，要自己从 0 号点走一遍，才知道谁是爸爸。',
          '做邻居名单 `neighbors`，两头都记；`order = [0]`，`for node in order:` 看邻居，`if child != parent[node]:` 就记爸爸、`depth[child] = depth[node] + 1`、排到名单后面。', [3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16]),
        S('Bob 数秒往上走', '小题一直走到没有爸爸；原题已经知道 `depth[bob]`，正好知道要走几秒。',
          '把 `while` 换成 `for second in range(depth[bob] + 1):`，`second` 就不用自己加 1 了。', [19]),
        S('Alice 开门得分', '原题多了 Alice：她第 `depth[node]` 秒到，比 Bob 早得全分，同时到得一半，晚了门已经开了得 0 分。',
          '准备 `score = [0] * n`，按名单顺序看每个点：她比 Bob 早到（`depth[node] < bob_time[node]`）就得全部的 `amount[node]`；两人同时到，用 `elif` 写上得一半 `amount[node] // 2`。', [22, 24, 25, 26, 27, 28]),
        S('加上爸爸的分，挑最大', '走到一个点的总分，是走到爸爸的总分再加这扇门；Alice 要走到叶子才停。',
          '`if node != 0:` 就 `score[node] += score[parent[node]]`；只有一个邻居的是叶子，用 `best = max(best, score[node])` 比，`best` 先是 `float("-inf")`，最后 `return best`。', [23, 29, 30, 31, 32, 33]),
        box('mostProfitablePath', [1, 2]),
    ],
    end='合起来：先排队记下爸爸和深度，再用小题让 Bob 往上走记下时间；然后从上往下算 Alice 每个点的总分，叶子里挑最大的交出。')

D['zt-find-closest-node-to-given-two-nodes'] = dict(
    start='小题的 `distances_from` 原题几乎照搬：步数表 `distance`、`steps`、`node`，只要有路又没来过，就记步数、往下走，最后 `return distance`。',
    base=[4, 5, 6, 7, 8, 9, 10, 11],
    steps=[
        S('小题变成小帮手', '原题要从两个起点各走一次，同样的事写两遍太麻烦。',
          '写成方法里的小帮手 `def distances_from(start):`，`edges` 直接用外面的；再 `first = distances_from(node1)`、`second = distances_from(node2)`。', [3, 13, 14]),
        S('挑两人都能到的点', '小题交出一张表就完了；原题要找两人都能到的点，看走得远的那个人走几步。',
          '`for node in range(len(edges)):` 从 0 号看起，`if first[node] != -1 and second[node] != -1:` 才算，`farther = max(first[node], second[node])`。', [17, 18, 19]),
        S('留下最小的那个', '两人都能到的点可能有好几个，要挑 `farther` 最小的；一样小时留编号小的。',
          '先 `best_node = -1`、`best_distance = float(\'inf\')`；`if farther < best_distance:` 才换，一样时不换，编号小的就留下了；最后 `return best_node`。', [15, 16, 20, 21, 22, 23]),
        box('closestMeetingNode', [1, 2]),
    ],
    end='合起来：从两个起点各做一次小题得到两张步数表，再从编号 0 往大看，两人都能到的点取较大步数，留下最小的那个点交出。')

D['zt-snakes-and-ladders'] = dict(
    start='小题的 `divmod`、`row_from_bottom`、`offset`、`row`、`col` 原题原样都有，只是小题的 `square` 换成走到的格子 `target`：`divmod(target - 1, n)`。',
    base=[17, 18, 19, 20, 21, 22],
    steps=[
        S('从格子 1 排队找', '小题只算一个格子在哪；原题要最少掷几次，要从格子 1 一圈一圈往外找。',
          '`goal = n * n`，`moves = {1: 0}` 记次数，`queue = deque([1])`；`while queue:` 里 `square = queue.popleft()`，到 `goal` 就 `return moves[square]`，队空了 `return -1`。', [1, 5, 6, 7, 8, 9, 10, 11, 12, 28]),
        S('掷骰子走几格', '每个格子都能掷出 1 到 6，要都试一遍，但不能走出棋盘。',
          '`for roll in range(1, 7):` 算出 `target = square + roll`；`if target > goal:` 就 `break`，更大的点数也走不了。', [13, 14, 15, 16]),
        S('碰到蛇或梯子', '小题只交出位置；原题要看那一格上有没有蛇或梯子。',
          '用小题找到 `row`、`col` 后，`if board[row][col] != -1:` 就 `target = board[row][col]`，被送过去。', [23, 24]),
        S('没到过的才排队', '同一个格子可能从好几处到，第一次到时次数最少，以后再到就不用管了。',
          '`if target not in moves:` 就 `moves[target] = moves[square] + 1`，再 `queue.append(target)` 排到队尾。', [25, 26, 27]),
        box('snakesAndLadders', [3, 4]),
    ],
    end='合起来：从格子 1 排队一圈圈往外找，每次掷 1 到 6，用小题找到格子位置，有蛇或梯子就被送走，没到过的记次数再排队，到最后一格交出次数。')

for pid, d in D.items():
    obj = {'id': pid, 'start': d['start'], 'base': d['base'], 'steps': d['steps'], 'end': d['end']}
    with open(os.path.join(OUT, pid + '.json'), 'w', encoding='utf-8') as f:
        json.dump(obj, f, ensure_ascii=False, indent=1)
print(len(D))
