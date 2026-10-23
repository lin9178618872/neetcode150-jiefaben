"""Batches for writing 小学生 notes for every linked video -> videos/note_in/batch_N.{json,txt}
Each note must stand on written material only (we cannot watch the videos):
  代码随想录 -> the matching article in his repo; NeetCode -> his code for that problem; 灵茶山艾府 -> the episode's title and
  example problems (from the series list); others -> the description we read from the video page."""
import json, os, re, glob, collections

HERE = os.path.dirname(os.path.abspath(__file__))
v = json.load(open(os.path.join(HERE, 'videos.json'), encoding='utf-8'))
carl = json.load(open(os.path.join(HERE, 'carl_videos.json'), encoding='utf-8'))
site = json.load(open(os.path.join(HERE, 'neetcode_site.json'), encoding='utf-8'))
data = json.load(open(os.path.join(os.environ.get('TMPDIR', '/tmp'), 'vt', 'data.json'), encoding='utf-8'))

def slug_of(p):
    m = re.search(r'problems/([^/?#]+)', p.get('lc') or '')
    return m.group(1) if m else p.get('slug')
by_slug, by_n = {}, {}
for p in data:
    by_slug.setdefault(slug_of(p), p)
    if str(p.get('n', '')).isdigit():
        by_n.setdefault(int(p['n']), p)
def kid_idea(p):
    pys = [s for s in p['sols'] if s['l'] == 'py' and s.get('idea')]
    if not pys: return ''
    s = max(pys, key=lambda s: (str(s.get('d2')), str(s.get('d')))) if p.get('src', 'nc') == 'nc' else pys[0]
    return s['idea']
def prob_line(p):
    return 'LeetCode %s %s%s' % (p.get('n'), p['name'], '（' + p['cn'] + '）' if p.get('cn') else '') + (('：' + p['brief']) if p.get('brief') else '')

# ---- 代码随想录: BV -> article text
def clean_md(s):
    s = re.split(r'\n#+\s*其他语言版本', s)[0]
    s = re.sub(r'```.*?```', '', s, flags=re.S)
    s = re.sub(r'!\[[^\]]*\]\([^)]*\)', '', s)
    s = re.sub(r'<[^>]+>', '', s)
    s = re.sub(r'\[([^\]]+)\]\([^)]*\)', r'\1', s)
    s = re.sub(r'\n{3,}', '\n\n', s)
    return s.strip()
carl_text = {}
for f in glob.glob(os.path.join(HERE, 'carl', '*.md')):
    raw = open(f, encoding='utf-8').read()
    for bv in re.findall(r'bilibili\.com/video/(BV[0-9A-Za-z]{10})', raw):
        carl_text.setdefault(bv, (os.path.basename(f)[:-3], clean_md(raw)))

# ---- 灵茶山艾府《基础算法精讲》: the series list as the video page shows it (episode: title with LeetCode numbers)
SERIES_0X3F = """01 相向双指针 两数之和 三数之和 167 15
02 相向双指针 接雨水 前后缀分解 11 42
03 滑动窗口 最短 最长 方案数 209 713 3
04 二分查找 红蓝染色法 34
05 二分查找 搜索旋转排序数组 162 153 33
06 反转链表 K个一组翻转 206 92 25
07 快慢指针 环形链表 重排链表 876 141 142 143
08 前后指针 链表删除 链表去重 237 19 83 82
09 二叉树 递归 数学归纳法 栈 104
10 二叉树 相同 对称 平衡 右视图 100 101 110 199
11 二叉搜索树 前序 中序 后序 98
12 二叉树 最近公共祖先 236 235
13 二叉树 层序遍历 BFS 队列 102 103 513
14 回溯 子集型 分割回文串 17 78 131
15 回溯 组合型 剪枝 77 216 22
16 回溯 排列型 N皇后 46 51
17 动态规划 从记忆化搜索到递推 打家劫舍 198
18 0-1背包 完全背包 目标和 零钱兑换 494 322
19 线性DP 最长公共子序列 编辑距离 1143 72
20 线性DP 最长递增子序列 300
21 状态机DP 买卖股票系列 122 309 188
22 区间DP 最长回文子序列 最优三角剖分 516 1039
23 树形DP① 树的直径 543 124 2246
24 树形DP② 打家劫舍III 树上最大独立集 337
25 树形DP③ 监控二叉树 树上最小支配集 968
26 单调栈 每日温度 接雨水 739 42
27 单调队列 滑动窗口最大值 239"""
EP = {}
for ln in SERIES_0X3F.splitlines():
    num, rest = ln.split(' ', 1)
    EP[num] = (rest, [int(x) for x in re.findall(r'\b\d+\b', rest)])
HOMEWORK = {  # read from the video pages' descriptions
    '04': '课后作业：2529 2300 1385 2080 2563 875 2187 275 2861 2439 2517（作者提示：先做完本节作业再学下一节）',
    '05': '课后作业：74 搜索二维矩阵、1901 寻找峰值 II、154 寻找旋转排序数组中的最小值 II',
    '06': '课后作业：24 两两交换链表中的节点、445 两数相加 II、2816 翻倍以链表形式表示的数字',
}

# ---- other videos: what their pages say
OTHER = {
    'b:BV1qW4y1a7fU': '黑马程序员的零基础 Python 全套课，164 集，分三个阶段。简介：从环境安装、IDE 使用、基础语法、代码规范、调试讲起，再到第三方库做数据可视化，课程配练习。前几集：初识 Python、什么是编程语言、安装 Python（Windows / MacOS / Linux）、第一个程序 HelloWorld、Python 解释器……后面还有数据容器、函数、面向对象、SQL、PySpark、装饰器、多线程、正则、递归等。',
    'b:BV1sy4y1q79M': '爱学习的饲养员「手把手带你刷 LeetCode」，82 集，用 Python3 和 Java 讲。目录：复杂度（时间、空间）→ 数据结构：数组（485、283、27）、链表（203、206）、队列（933）、栈（20、496）、哈希表（217、389、496）、集合（217、705）、树、堆（215、692）、图 → 算法：双指针（141、881）、二分查找（704、35、162、74）、滑动窗口（209、1456）、递归（509、206、344）、分治（169、53）、回溯（22、78）、DFS（938、200）、BFS（102、107）、并查集、贪心、记忆化搜索、动态规划（509、62）、前缀树（720），最后是刷题建议。每个数据结构都先讲知识点，再讲 Python3 常用操作，再做力扣题。',
    'b:BV1Az4y1S7c7': '爱学习的饲养员「【数据结构 10】Trie｜前缀树｜字典树」，是上面那套系列里讲前缀树的一集（系列里接着用力扣 720 练习）。页面没有写更多简介。',
    'b:BV14j411f7DJ': '图灵星球 TuringPlanet「时间复杂度和空间复杂度，大O表示法【数据结构和算法入门2】」。时间轴：00:45 时间复杂度、大O表示法；05:02 时间复杂度常用量级分析；09:07 空间复杂度。',
    'b:BV17K411J7yR': '力扣官方账号「算法新手如何刷力扣（LeetCode）？【干货分享】」，2020 年发布，力扣讲师李威威主讲，讲刷题前的准备、刷力扣的技巧、会遇到的困难、怎么坚持下去，给算法和数据结构入门的建议。',
    'b:BV1uT4y1p7Jy': '蓝不过海呀「图-最短路径-Dijkstra(迪杰斯特拉)算法」，6 分 10 秒，属于作者的「数据结构（精美动画演示讲解）」合集，用动画演示 Dijkstra 找最短路径的过程（合集里前后还有图的定义、邻接矩阵、Floyd、拓扑排序）。',
    'b:BV1HigNz8Emt': '代码随想录「图论：最短路算法之Dijkstra（堆优化版）」，24 分 33 秒，属于代码随想录算法公开课，讲 Dijkstra 的堆优化写法（用堆每次快速拿出离起点最近的点）。代码随想录网站有对应文字版：先讲朴素版（minDist 数组记录每个点到起点的最短距离，每次选最近的未访问点、更新邻居），再用小顶堆优化。',
}
SERIES_TEXT = {
    's:carl': '代码随想录算法公开课：作者 Carl 亲自录的 140 多期视频，免费放在 B 站，完全按《代码随想录》的顺序讲：数组 → 链表 → 哈希表 → 字符串 → 双指针 → 栈与队列 → 二叉树 → 回溯 → 贪心 → 动态规划 → 单调栈 → 图论。第一期是「二分查找」，视频播放页右边就是整套目录。作者说：每期都是先模拟算法运行、反复在板书上推演后才开拍。',
    's:0x3f': '灵茶山艾府《基础算法精讲》系列，27 期，副标题「带你理解算法的本质」。目录：\n' + SERIES_0X3F,
}

site_by_vid = {x['video']: x for x in site}
used_by = collections.defaultdict(list)          # key -> where it is shown
for pid, e in v['prob'].items():
    for k in e.get('v', []): used_by[k].append('题目 ' + pid)
for tk, t in v['topic'].items():
    for k in t['v']: used_by[k].append('知识点「' + t['name'] + '」')
for mid, m in v['mod'].items():
    for k in m['v']: used_by[k].append('入门基础章节 ' + mid)
    for si, ks in m['sec'].items():
        for k in ks: used_by[k].append('入门基础 ' + mid + ' 第 ' + si + ' 节')

items = []
for key, x in v['v'].items():
    it = {'key': key, 'title': x['t'], 'by': x['by'], 'platform': 'B站' if 'bilibili' in x['u'] else 'YouTube'}
    if key in SERIES_TEXT:
        it['kind'], it['source'] = 'series', SERIES_TEXT[key]
    elif key.startswith('y:'):
        s = site_by_vid[key[2:]]
        code_file = next(iter(sorted(glob.glob(os.path.join(HERE, 'nc_py', s['code'] + '.*')))), None)
        code = open(code_file, encoding='utf-8', errors='replace').read()[:2600] if code_file else ''
        p = by_slug.get(s['link'].strip('/'))
        it['kind'] = 'neetcode'
        it['source'] = ('题目：' + (prob_line(p) if p else s['problem'])) + '\n' + \
            ('本页这题的小学生版思路（只作用词参考，视频用的方法以代码为准）：' + kid_idea(p) + '\n' if p and kid_idea(p) else '') + \
            'NeetCode 这题公开的代码（' + os.path.splitext(code_file)[1][1:] + '），视频讲的就是这个做法：\n' + code
    elif x['by'] == '灵茶山艾府':
        num = re.search(r'基础算法精讲 (\d\d)', x['t']).group(1)
        rest, nums = EP[num]
        lines = []
        for n in nums:
            p = by_n.get(n)
            lines.append('  - LeetCode %d%s' % (n, ('：' + p['name'] + ('（' + p['cn'] + '）' if p.get('cn') else '') + ('；本页小学生版思路：' + kid_idea(p)[:220] if kid_idea(p) else '')) if p else ''))
        it['kind'] = 'lingcha'
        it['source'] = '这一集在系列目录里写着：' + num + ' ' + rest + '\n这集的例题：\n' + '\n'.join(lines) + ('\n' + HOMEWORK[num] if num in HOMEWORK else '') + \
            '\n（这个系列的简介：带你理解算法的本质。）'
    elif key in OTHER:
        it['kind'], it['source'] = 'other', OTHER[key]
    else:
        bv = key[2:]
        name, text = carl_text.get(bv, (None, ''))
        it['kind'] = 'carl'
        it['source'] = ('代码随想录这期视频对应的文字版（' + name + '）：\n' + text[:3600]) if name else ''
    it['shown'] = sorted(set(used_by[key]))[:6]
    if not it['source'].strip():
        raise SystemExit('no source for ' + key)
    items.append(it)

NB = 12
load = [0] * NB; batches = [[] for _ in range(NB)]
for it in sorted(items, key=lambda x: -len(x['source'])):
    b = load.index(min(load)); batches[b].append(it); load[b] += len(it['source']) + 400
os.makedirs(os.path.join(HERE, 'note_in'), exist_ok=True)
for b, rows in enumerate(batches, 1):
    json.dump([{'key': r['key'], 'kind': r['kind']} for r in rows], open(os.path.join(HERE, 'note_in', 'batch_%d.json' % b), 'w', encoding='utf-8'), ensure_ascii=False)
    out = []
    for r in rows:
        out += ['=== KEY: ' + r['key'], '平台：%s ｜ 作者：%s ｜ 标题：%s ｜ 类型：%s' % (r['platform'], r['by'], r['title'], r['kind']),
                '在网页里出现的位置：' + '；'.join(r['shown']), '依据材料：', r['source'], '']
    open(os.path.join(HERE, 'note_in', 'batch_%d.txt' % b), 'w', encoding='utf-8').write('\n'.join(out))
print('videos', len(items), collections.Counter(i['kind'] for i in items), '| items per batch', [len(b) for b in batches])
