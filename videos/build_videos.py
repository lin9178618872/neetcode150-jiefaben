"""Collect the video links for the page -> videos/videos.json

Sources (every link comes from one of these, nothing is typed from memory):
  * 代码随想录: the author's own repo (github.com/youngyangyang04/leetcode-master, problems/*.md), matched to our problems by the
    力扣 link inside each write-up (carl_videos.json, made by the parser in this folder)
  * NeetCode: github.com/neetcode-gh/leetcode/.problemSiteData.json (YouTube ids), each one checked with YouTube's oEmbed
  * a short list of other Bilibili videos (灵茶山艾府《基础算法精讲》 and a few more), each one opened and its title/uploader
    checked by hand in this session (see VERIFIED below)
usage: python videos/build_videos.py   (from the project folder)
"""
import json, os, re, sys, glob, urllib.request, urllib.parse, concurrent.futures as cf

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
data = json.load(open(os.path.join(os.environ.get('TMPDIR', '/tmp'), 'vt', 'data.json'), encoding='utf-8'))
basics = json.load(open(os.path.join(os.environ.get('TMPDIR', '/tmp'), 'vt', 'basics.json'), encoding='utf-8'))
nc_site = json.load(open(os.path.join(HERE, 'neetcode_site.json'), encoding='utf-8'))
carl = json.load(open(os.path.join(HERE, 'carl_videos.json'), encoding='utf-8'))

V = {}                                   # key -> {u, t, by, zh}
def bili(bv, title, by):
    V['b:' + bv] = {'u': 'https://www.bilibili.com/video/' + bv, 't': title, 'by': by, 'zh': True}
    return 'b:' + bv

# ---- Bilibili videos opened and checked in this session (title | uploader as the page shows them)
VERIFIED = [
    ('BV1bP411c7oJ', '两数之和 三数之和【基础算法精讲 01】', '灵茶山艾府'),
    ('BV1Qg411q7ia', '盛最多水的容器 接雨水【基础算法精讲 02】', '灵茶山艾府'),
    ('BV1hd4y1r7Gq', '滑动窗口【基础算法精讲 03】', '灵茶山艾府'),
    ('BV1AP41137w7', '二分查找 红蓝染色法【基础算法精讲 04】', '灵茶山艾府'),
    ('BV1QK411d76w', '数组峰值 搜索旋转排序数组【基础算法精讲 05】', '灵茶山艾府'),
    ('BV1sd4y1x7KN', '反转链表【基础算法精讲 06】', '灵茶山艾府'),
    ('BV1KG4y1G7cu', '环形链表II【基础算法精讲 07】', '灵茶山艾府'),
    ('BV1VP4y1Q71e', '删除链表重复节点【基础算法精讲 08】', '灵茶山艾府'),
    ('BV1UD4y1Y769', '看到递归就晕？带你理解递归的本质！【基础算法精讲 09】', '灵茶山艾府'),
    ('BV18M411z7bb', '如何灵活运用递归？【基础算法精讲 10】', '灵茶山艾府'),
    ('BV14G411P7C1', '验证二叉搜索树【基础算法精讲 11】', '灵茶山艾府'),
    ('BV1W44y1Z7AR', '二叉树的最近公共祖先【基础算法精讲 12】', '灵茶山艾府'),
    ('BV1hG4y1277i', '二叉树的层序遍历【基础算法精讲 13】', '灵茶山艾府'),
    ('BV1mG4y1A7Gu', '回溯算法套路①子集型回溯【基础算法精讲 14】', '灵茶山艾府'),
    ('BV1xG4y1F7nC', '回溯算法套路②组合型回溯+剪枝【基础算法精讲 15】', '灵茶山艾府'),
    ('BV1mY411D7f6', '回溯算法套路③排列型回溯+N皇后【基础算法精讲 16】', '灵茶山艾府'),
    ('BV1Xj411K7oF', '动态规划入门：从记忆化搜索到递推【基础算法精讲 17】', '灵茶山艾府'),
    ('BV16Y411v7Y6', '0-1背包 完全背包【基础算法精讲 18】', '灵茶山艾府'),
    ('BV1TM4y1o7ug', '最长公共子序列 编辑距离【基础算法精讲 19】', '灵茶山艾府'),
    ('BV1ub411Q7sB', '最长递增子序列【基础算法精讲 20】', '灵茶山艾府'),
    ('BV17o4y187h1', '树形 DP：树的直径【基础算法精讲 23】', '灵茶山艾府'),
    ('BV1VN411J7S7', '单调栈【基础算法精讲 26】', '灵茶山艾府'),
    ('BV1bM411X72E', '单调队列 滑动窗口最大值【基础算法精讲 27】', '灵茶山艾府'),
    ('BV1qW4y1a7fU', '8天python从入门到精通（零基础全套，164 集）', '黑马程序员'),
    ('BV1sy4y1q79M', '手把手带你刷Leetcode力扣｜各个击破数据结构和算法（Python，82 集）', '爱学习的饲养员'),
    ('BV1Az4y1S7c7', '【数据结构 10】Trie｜前缀树｜字典树', '爱学习的饲养员'),
    ('BV14j411f7DJ', '时间复杂度和空间复杂度，大O表示法【数据结构和算法入门2】', '图灵星球TuringPlanet'),
    ('BV17K411J7yR', '算法新手如何刷力扣（LeetCode）？【干货分享】', 'LeetCode力扣'),
    ('BV1uT4y1p7Jy', '图-最短路径-Dijkstra(迪杰斯特拉)算法', '蓝不过海呀'),
    ('BV1HigNz8Emt', '图论：最短路算法之Dijkstra（堆优化版）', '代码随想录'),
]
for bv, t, by in VERIFIED:
    bili(bv, t, by)

# ---- 代码随想录: per-problem videos (by 力扣 slug), and the theory / 卡码网 ones
carl_by_slug = {}
for name, v in carl.items():
    for x in v['videos']:
        key = bili(x['bv'], x['title'] or name, '代码随想录') if ('b:' + x['bv']) not in V else 'b:' + x['bv']
    if v['kind'] == 'leetcode' and v['slug']:
        lst = carl_by_slug.setdefault(v['slug'], [])          # e.g. 77 has two write-ups (组合, 组合优化): keep both videos
        lst += ['b:' + x['bv'] for x in v['videos'] if 'b:' + x['bv'] not in lst]
# titles checked on the video page where 代码随想录's repo gives the same video two different titles
# (the 99.岛屿数量 广搜 and 深搜 articles both link the 深搜 video)
TITLE_FIX = {'BV18PRGYcEiB': '图论：来用深搜解决一道题目，两种深搜写法，你掉坑了吗？ | 卡码网：99.岛屿数量'}
for bv, title in TITLE_FIX.items():
    if 'b:' + bv in V: V['b:' + bv]['t'] = title
def carl_named(fragment):
    """the first video of a 代码随想录 write-up whose file name contains `fragment`"""
    for name, v in carl.items():
        if fragment in name:
            return 'b:' + v['videos'][0]['bv']
    raise KeyError(fragment)
def carl_n(slug):
    return carl_by_slug[slug][0]

# ---- NeetCode (English) by slug
nc_by_slug = {x['link'].strip('/'): x for x in nc_site}
nc_by_video = {x['video']: x for x in nc_site}

def slug_of(p):
    m = re.search(r'problems/([^/?#]+)', p.get('lc') or '')
    return m.group(1) if m else p.get('slug')

# ---- knowledge points: one topic per kind of problem; each category of the three lists points at one topic
T = {
    'hash':      ('哈希表', [carl_n('valid-anagram'), carl_n('two-sum'), carl_n('intersection-of-two-arrays')]),
    'array':     ('数组', [carl_n('binary-search'), carl_n('remove-element'), carl_n('squares-of-a-sorted-array'), carl_n('spiral-matrix-ii')]),
    'string':    ('字符串', [carl_n('reverse-string'), carl_n('reverse-words-in-a-string'), carl_by_slug['find-the-index-of-the-first-occurrence-in-a-string'][0]]),
    'twoptr':    ('双指针', ['b:BV1bP411c7oJ', 'b:BV1Qg411q7ia', carl_n('remove-element')]),
    'window':    ('滑动窗口', ['b:BV1hd4y1r7Gq', carl_n('minimum-size-subarray-sum')]),
    'stack':     ('栈与队列', [carl_n('implement-queue-using-stacks'), carl_n('valid-parentheses'), 'b:BV1VN411J7S7', 'b:BV1bM411X72E']),
    'monostack': ('单调栈', ['b:BV1VN411J7S7', carl_n('daily-temperatures')]),
    'bsearch':   ('二分查找', [carl_n('binary-search'), 'b:BV1AP41137w7', 'b:BV1QK411d76w']),
    'linked':    ('链表', [carl_n('remove-linked-list-elements'), carl_n('reverse-linked-list'), 'b:BV1sd4y1x7KN', 'b:BV1KG4y1G7cu']),
    'tree':      ('二叉树与递归', [carl_named('二叉树理论基础'), 'b:BV1UD4y1Y769', 'b:BV18M411z7bb', 'b:BV1hG4y1277i']),
    'heap':      ('堆（优先队列）', [carl_n('top-k-frequent-elements')]),
    'trie':      ('前缀树（字典树）', ['b:BV1Az4y1S7c7']),
    'backtrack': ('回溯', [carl_named('回溯算法理论基础'), 'b:BV1mG4y1A7Gu', 'b:BV1xG4y1F7nC', 'b:BV1mY411D7f6']),
    'graph':     ('图（深搜 / 广搜 / 并查集）', [carl_named('图论理论基础'), carl_named('图论深搜理论基础'), carl_named('图论广搜理论基础'), carl_named('图论并查集理论基础')]),
    'advgraph':  ('图进阶（最短路 / 最小生成树）', ['b:BV1uT4y1p7Jy', 'b:BV1HigNz8Emt', carl_named('寻宝-prim'), carl_named('寻宝-Kruskal')]),
    'dp':        ('动态规划', [carl_named('动态规划理论基础'), 'b:BV1Xj411K7oF', carl_n('climbing-stairs'), carl_n('house-robber')]),
    'dp2':       ('二维动态规划', [carl_n('unique-paths'), 'b:BV1TM4y1o7ug', 'b:BV16Y411v7Y6', carl_named('背包理论基础01背包-1')]),
    'greedy':    ('贪心', [carl_named('贪心算法理论基础')]),
    'intervals': ('区间', [carl_n('merge-intervals'), carl_n('non-overlapping-intervals')]),
    'math':      ('数学与矩阵', [carl_n('spiral-matrix-ii')]),
    'bit':       ('位运算', []),
    'other':     ('其他', []),
}
TOPIC_SEARCH = {'bit': '位运算 入门 讲解', 'other': None}
CAT = {
    'nc': {'Arrays & Hashing': 'hash', 'Two Pointers': 'twoptr', 'Sliding Window': 'window', 'Stack': 'stack', 'Binary Search': 'bsearch',
           'Linked List': 'linked', 'Trees': 'tree', 'Heap / Priority Queue': 'heap', 'Backtracking': 'backtrack', 'Tries': 'trie',
           'Graphs': 'graph', 'Advanced Graphs': 'advgraph', '1-D Dynamic Programming': 'dp', '2-D Dynamic Programming': 'dp2',
           'Greedy': 'greedy', 'Intervals': 'intervals', 'Math & Geometry': 'math', 'Bit Manipulation': 'bit'},
    'carl': {'数组': 'array', '链表': 'linked', '哈希表': 'hash', '字符串': 'string', '双指针法': 'twoptr', '二分查找': 'bsearch',
             '栈与队列': 'stack', '二叉树': 'tree', '回溯算法': 'backtrack', '贪心算法': 'greedy', '动态规划': 'dp', '单调栈': 'monostack',
             '图论': 'graph', '位运算': 'bit', '其他': 'other'},
    'ext': {'数组与哈希': 'hash', '字符串': 'string', '双指针': 'twoptr', '滑动窗口': 'window', '栈': 'stack', '二分查找': 'bsearch',
            '链表': 'linked', '二叉树': 'tree', '字典树': 'trie', '堆': 'heap', '回溯': 'backtrack', '图': 'graph', '图（进阶）': 'advgraph',
            '动态规划': 'dp', '动态规划（二维）': 'dp2', '贪心': 'greedy', '区间': 'intervals', '数学与几何': 'math', '位运算': 'bit', '其他': 'other'},
}

# ---- 入门基础: a few videos for each chapter, and a precise one for a section when there is one
C = lambda slug: carl_n(slug)
MOD = {
    'py-basics': (['b:BV1qW4y1a7fU'], {}),
    'py-collections': (['b:BV1sy4y1q79M', 'b:BV1qW4y1a7fU'], {}),
    'complexity': (['b:BV14j411f7DJ'], {}),
    'arrays-strings': ([C('remove-element'), C('squares-of-a-sorted-array'), C('reverse-string')], {
        '原地修改的经典写法': [C('remove-element')], '字符串不可变': [C('reverse-string')], '拼接的代价': [C('reverse-words-in-a-string')]}),
    'two-pointers-window': (['b:BV1bP411c7oJ', 'b:BV1Qg411q7ia', 'b:BV1hd4y1r7Gq', C('minimum-size-subarray-sum')], {
        '对撞指针：有序数组里找两个数': ['b:BV1bP411c7oJ'], '对撞指针的另一类': [C('reverse-string')], '同向（快慢）指针': [C('remove-element')],
        '滑动窗口就是': ['b:BV1hd4y1r7Gq', C('minimum-size-subarray-sum')]}),
    'binary-search': ([C('binary-search'), 'b:BV1AP41137w7', 'b:BV1QK411d76w'], {
        '经典模板：闭区间写法': [C('binary-search')], '找「第一个满足条件的位置」': ['b:BV1AP41137w7'], '找「最后一个满足条件的位置」': ['b:BV1AP41137w7']}),
    'hash-stack-queue': ([C('valid-anagram'), C('implement-queue-using-stacks'), 'b:BV1VN411J7S7', 'b:BV1bM411X72E'], {
        '哈希表为什么快': [C('valid-anagram')], '用 set 记': [C('intersection-of-two-arrays')], '用 dict 记「值': [C('two-sum')],
        '栈就是 list': [C('implement-queue-using-stacks')], '括号匹配': [C('valid-parentheses')], '单调栈': ['b:BV1VN411J7S7', C('daily-temperatures')],
        '队列与 deque': [C('sliding-window-maximum')]}),
    'linked-list': ([C('remove-linked-list-elements'), C('reverse-linked-list'), 'b:BV1KG4y1G7cu'], {
        '哑结点 dummy': [C('remove-linked-list-elements')], '反转链表的三指针写法': [C('reverse-linked-list'), 'b:BV1sd4y1x7KN'],
        '快慢指针找中点': ['b:BV1KG4y1G7cu'], '快慢指针判环': [C('linked-list-cycle-ii'), 'b:BV1KG4y1G7cu']}),
    'tree-recursion': ([carl_named('二叉树理论基础'), 'b:BV1UD4y1Y769', 'b:BV1hG4y1277i'], {
        '递归三要素': [carl_named('二叉树的递归遍历'), 'b:BV1UD4y1Y769'], '递归栈是怎么回事': ['b:BV1UD4y1Y769'], '前序遍历': [carl_named('二叉树的递归遍历')],
        '中序和后序': [carl_named('二叉树的迭代遍历')], '层序遍历用队列': ['b:BV1hG4y1277i'], '自底向上': ['b:BV18M411z7bb'], '自顶向下': ['b:BV18M411z7bb'],
        '改树结构：翻转二叉树': [C('invert-binary-tree')]}),
    'backtracking': ([carl_named('回溯算法理论基础'), 'b:BV1mG4y1A7Gu', 'b:BV1xG4y1F7nC', 'b:BV1mY411D7f6'], {
        '回溯就是': [carl_named('回溯算法理论基础')], '子集、组合、排列': ['b:BV1mG4y1A7Gu', 'b:BV1xG4y1F7nC', 'b:BV1mY411D7f6'],
        '排列：为什么要 used': [C('permutations'), 'b:BV1mY411D7f6'], '去重写法一': [C('combination-sum-ii')], '去重写法二': [C('subsets-ii')],
        '剪枝': [carl_named('0077.组合优化'), 'b:BV1xG4y1F7nC']}),
    'dp': ([carl_named('动态规划理论基础'), 'b:BV1Xj411K7oF', 'b:BV16Y411v7Y6'], {
        '五步法': [carl_named('动态规划理论基础')], '从「递归 + 记忆化」过渡': ['b:BV1Xj411K7oF'], '爬楼梯': [C('climbing-stairs')], '打家劫舍': [C('house-robber')],
        '二维 DP：网格里的路径数': [C('unique-paths')], '背包问题': [carl_named('背包理论基础01背包-1'), carl_named('背包理论基础01背包-2'), 'b:BV16Y411v7Y6'],
        '组合还是排列': [C('coin-change-ii'), C('combination-sum-iv')], '滚动数组': [carl_named('背包理论基础01背包-2')]}),
    'graph-greedy-heap': ([carl_named('图论理论基础'), carl_named('贪心算法理论基础'), C('top-k-frequent-elements')], {
        'DFS：一条路走到底': [carl_named('图论深搜理论基础')], 'BFS：一层一层往外扩': [carl_named('图论广搜理论基础')],
        '网格题其实就是图': [carl_named('岛屿的数量深搜')], '并查集': [carl_named('图论并查集理论基础')], '贪心是什么': [carl_named('贪心算法理论基础')],
        '堆：heapq 的基本用法': [C('top-k-frequent-elements')], 'Top K 为什么用堆': [C('top-k-frequent-elements')]}),
    'how-to-practice': (['b:BV17K411J7yR'], {}),
    'roadmap': (['s:carl', 's:0x3f'], {}),
}
# the roadmap points at the first video of each series, under the series' name (a separate key, so the video keeps its own
# title everywhere else)
for key, src, label in [('s:carl', C('binary-search'), '代码随想录算法公开课（140 期，从这一期开始按顺序看）'),
                        ('s:0x3f', 'b:BV1bP411c7oJ', '灵茶山艾府《基础算法精讲》系列（按套路讲，从第 01 期开始）')]:
    V[key] = dict(V[src], t=label, series=True)

# ---- per problem: its own 中文 video (代码随想录), else NeetCode (英文); a Bilibili search when there is no 中文 one
used_yt = set()
PROB = {}
for p in data:
    s, src = slug_of(p), p.get('src', 'nc')
    own = list(carl_by_slug.get(s, []))
    entry = {}
    if own:
        entry['v'] = own
    else:
        x = nc_by_slug.get(s)
        if x:
            entry['v'] = ['y:' + x['video']]
            used_yt.add(x['video'])
        entry['q'] = 'LeetCode ' + str(p.get('n')) + ' ' + (p.get('cn') or p['name'])
    entry['t'] = CAT[src].get(p['cat'], 'other')
    PROB[p['id']] = entry

# ---- check every YouTube id with oEmbed (a deleted / private video is dropped, never shown)
def oembed(vid):
    url = 'https://www.youtube.com/oembed?format=json&url=' + urllib.parse.quote('https://www.youtube.com/watch?v=' + vid, safe='')
    for _ in range(3):
        try:
            j = json.loads(urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'}), timeout=20).read())
            return vid, j.get('title'), j.get('author_name')
        except urllib.error.HTTPError as e:
            if e.code in (400, 401, 403, 404):
                return vid, None, None
        except Exception:
            pass
    return vid, None, 'ERR'
with cf.ThreadPoolExecutor(10) as ex:
    checked = list(ex.map(oembed, sorted(used_yt)))
bad = [c for c in checked if not c[1]]
for vid, title, author in checked:
    if title:
        V['y:' + vid] = {'u': 'https://www.youtube.com/watch?v=' + vid, 't': title, 'by': author or 'NeetCode', 'zh': False}
for e in PROB.values():
    if 'v' in e:
        e['v'] = [k for k in e['v'] if k in V]
        if not e['v']:
            del e['v']

# ---- sections: match by the start of each section heading
def sec_title(s):
    return s.get('h') or s.get('title') or ''
MODS = {}
for m in basics:
    if m['id'] not in MOD:
        continue
    vids, secs = MOD[m['id']]
    out = {}
    for i, s in enumerate(m.get('sections') or []):
        for frag, keys in secs.items():
            if frag in sec_title(s):
                out[str(i)] = keys
                break
    missing = [f for f in secs if not any(f in sec_title(s) for s in (m.get('sections') or []))]
    if missing:
        print('!! section text not found in', m['id'], missing)
    MODS[m['id']] = {'v': vids, 'sec': out}

used = set()
for e in PROB.values(): used.update(e.get('v', []))
for t in T.values(): used.update(t[1])
for m in MODS.values():
    used.update(m['v']); [used.update(k) for k in m['sec'].values()]
missing = [k for k in used if k not in V]
if missing:
    sys.exit('unknown video keys: ' + ', '.join(missing))
# the 小学生 notes (videos/notes/<key with ':' -> '_'>.json), with the material each one was written from
NOTE_SRC = {'carl': '根据代码随想录这一期的文字版整理', 'neetcode': '根据 NeetCode 这题公开的代码整理（视频是英文）',
            'lingcha': '根据这一集在系列目录里的标题和例题整理', 'other': '根据视频页面上的简介整理', 'series': '根据视频页面上的介绍整理'}
def note_kind(k):
    x = V[k]
    if k.startswith('s:'): return 'series'
    if k.startswith('y:'): return 'neetcode'
    if x['by'] == '灵茶山艾府': return 'lingcha'
    if x['by'] == '代码随想录' and k != 'b:BV1HigNz8Emt': return 'carl'
    return 'other'
notes_n = 0
for k in used:
    f = os.path.join(HERE, 'notes', k.replace(':', '_') + '.json')
    if os.path.exists(f):
        j = json.load(open(f, encoding='utf-8'))
        src = NOTE_SRC[note_kind(k)]
        if note_kind(k) == 'neetcode':
            code = sorted(glob.glob(os.path.join(HERE, 'nc_py', nc_by_video[k[2:]]['code'] + '.*')))
            ext = os.path.splitext(code[0])[1][1:] if code else ''
            if ext != 'py':     # the repo has no Python for it: the note follows another language's code, which may differ from the video
                src = '根据 NeetCode 仓库里这题的 ' + {'kt': 'Kotlin', 'cpp': 'C++', 'js': 'JavaScript', 'java': 'Java'}.get(ext, ext) + ' 代码整理（仓库里没有 Python 版，视频讲的可能是别的写法）'
        V[k]['n'] = {'s': j['sum'], 'p': j['pts'], 'x': j.get('ex') or '', 't': j.get('tip') or '', 'from': src}
        notes_n += 1
print('notes attached', notes_n, 'of', len(used))
out = {
    'v': {k: V[k] for k in sorted(used)},
    'topic': {k: {'name': n, 'v': vs, 'q': TOPIC_SEARCH.get(k)} for k, (n, vs) in T.items()},
    'prob': PROB,
    'mod': MODS,
}
json.dump(out, open(os.path.join(HERE, 'videos.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
import collections
kind = collections.Counter()
for pid, e in PROB.items():
    src = next(p.get('src', 'nc') for p in data if p['id'] == pid)
    vs = e.get('v', [])
    kind[(src, 'zh' if vs and V[vs[0]]['zh'] else ('en' if vs else 'search'))] += 1
print('videos used', len(used), '| youtube checked', len(checked), 'bad', len(bad), bad[:5])
for k in sorted(kind): print(' ', k, kind[k])
print('sections with a video', sum(len(m['sec']) for m in MODS.values()), '| bytes', os.path.getsize(os.path.join(HERE, 'videos.json')))
