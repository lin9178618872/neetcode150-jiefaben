"""v191 the 3 🧗 进阶小题 (tiyi/ladderfix/<id>.json mid) that still used one-line tricks, rewritten by hand into plain if / for /
append (the user: 「好，先改最优解117题和进阶小题3张」). Each edit replaces some old lines by new ones; every line number that points
into the mid code (mid.ex, mid.m2d.rows[].d, mid.m2s.rows[].d, mini.evo.steps[].lines) is moved along. Backups tiyi/simp_old_v190/.
Then: python verify_ladderfix.py <ids>; python trace_ladderfix.py (the recordings)."""
import json, os, shutil
HERE = os.path.dirname(os.path.abspath(__file__))
BAK = os.path.join(HERE, 'simp_old_v190'); os.makedirs(BAK, exist_ok=True)

# id: {old line: [(new line, its 逐行解析 or None = keep the old one)]}
EDITS = {
 'median-of-two-sorted-arrays': {   # same order and quotes as the 🧩 热身小题 (v188): four 先设成, then four if
  11: [('        nums1_left = float("-inf")', "`nums1_left` 先设成无限小 `float(\"-inf\")`：先当第一排刀口左边没有数，它比谁都小。"),
       ('        nums1_right = float("inf")', "`nums1_right` 先设成无限大 `float(\"inf\")`：先当第一排刀口右边没有数。"),
       ('        nums2_left = float("-inf")', "`nums2_left` 也先设成无限小。"),
       ('        nums2_right = float("inf")', "`nums2_right` 也先设成无限大。"),
       ("        if i > 0:", "`i` 大于 0，说明第一排刀口左边有数……"),
       ("            nums1_left = nums1[i - 1]", "……就把 `nums1[i - 1]` 记进 `nums1_left`。例子里 i=1，是 1。"),
       ("        if i < m:", "`i` 小于 `m`，说明第一排刀口右边有数……"),
       ("            nums1_right = nums1[i]", "……就把 `nums1[i]` 记进 `nums1_right`。例子里是 2。"),
       ("        if j > 0:", "`j` 大于 0，说明第二排刀口左边有数……"),
       ("            nums2_left = nums2[j - 1]", "……就把 `nums2[j - 1]` 记进 `nums2_left`。例子里 j=1，是 3。"),
       ("        if j < n:", "`j` 小于 `n`，说明第二排刀口右边有数……"),
       ("            nums2_right = nums2[j]", "……就把 `nums2[j]` 记进 `nums2_right`。例子里是 4。")],
  12: [], 13: [], 14: []},
 'lru-cache': {
  27: [("    nodes = []", "`nodes` 先是一排空的，等一下用来放车厢。"),
       ("    for k in range(n):", "`range(n)` 是 0、1……n-1，`for` 把编号一个一个拿出来，叫 `k`……"),
       ("        nodes.append(Node(k))", "……`Node(k)` 造出 `k` 号车厢，`append` 放到 `nodes` 最后，`nodes[k]` 就是 `k` 号车厢。例子里造出 0、1、2 号。")]},
 'set-zeroes-in-matrix': {
  2: [("    m = len(matrix)", "`len` 是数有几个：`m` 是有几行。例子里是 3。"),
      ("    n = len(matrix[0])", "`n` 是有几列：第 0 行有几格就有几列。例子里是 3。")],
  4: [("    col0 = False", "小旗 `col0` 先写 False：还没看到第 0 列有 0。"),
      ("    for i in range(m):", "行号 `i` 从 0 走到 m - 1，一行一行看……"),
      ("        if matrix[i][0] == 0:", "……这一行最左边的格子 `matrix[i][0]` 是 0 吗？"),
      ("            col0 = True", "是 0，就把小旗 `col0` 改成 True。例子里第 0 列是 1、1、1，`col0` 一直是 False。")]},
}
TEXT = {   # (where, old text, new text)
 'set-zeroes-in-matrix': [
  ('hint', "`col0` 用 `any(matrix[i][0] == 0 for i in range(m))`。", "`col0` 先写 False，再 `for i in range(m)` 看每行最左边的 `matrix[i][0]`，是 0 就改成 True。"),
  ('en.hint', "and for `col0` use `any(matrix[i][0] == 0 for i in range(m))`.", "and set `col0 = False`, then `for i in range(m)` look at the leftmost cell `matrix[i][0]` of each row and set it to True on a 0."),
  ('evo0', "`col0 = any(matrix[i][0] == 0 for i in range(m))`（第 0 列有 0 吗）。", "`col0` 先写 False，再一行一行看最左边的格子 `matrix[i][0]`，是 0 就改成 True（第 0 列有 0 吗）。"),
  ('m2s', "名字从 `m`、`n` 换成 `rows`、`cols`，分成两行写。", "名字从 `m`、`n` 换成 `rows`、`cols`。")],
 'lru-cache': [
  ('evo3', "`nodes = [Node(k) for k in range(n)]` 造出 0 到 n-1 号车厢", "`nodes` 先是空的，`for k in range(n)` 一个个 `nodes.append(Node(k))`，造出 0 到 n-1 号车厢")],
}

M2D_WHY = {'set-zeroes-in-matrix': ([2], '量出几行、几列，分成两行写：`m` 是几行，`n` 是几列。')}

MP = {'median-of-two-sorted-arrays': {11: [11, 15, 16], 12: [12, 17, 18], 13: [13, 19, 20], 14: [14, 21, 22]}}
# the 热身小题 ↔ 进阶小题 tables written for the v120 warm-ups; the warm-ups were rewritten in v151 / v188 (rows by hand)
RC = "名字 `row`、`col` 写成 `i`、`j`。"
M2D = {
 'median-of-two-sorted-arrays': [
  {"m": [1], "d": [1], "why": "不再给刀口 `i`，要自己找出切对的那一刀，交出 `i`。"},
  {"m": [2], "d": [2, 3, 4, 5], "why": "循环里要一遍遍算 `j`，所以先量好 `m`、`n`，算好一共几个 `total` 和左边要几个 `half`。"},
  {"m": [], "d": [6, 7], "why": "刀口能在 0 到 `m` 之间，这就是猜的范围。"},
  {"m": [], "d": [8, 9], "why": "只要范围没空就一直猜，每次猜正中间那一刀 `i`。"},
  {"m": [3], "d": [10]}, {"m": [4], "d": [11]}, {"m": [5], "d": [12]}, {"m": [6], "d": [13]}, {"m": [7], "d": [14]},
  {"m": [8], "d": [15]}, {"m": [9], "d": [16]},
  {"m": [10], "d": [17], "why": "`len(nums1)` 换成量好的 `m`。"}, {"m": [11], "d": [18]}, {"m": [12], "d": [19]}, {"m": [13], "d": [20]},
  {"m": [14], "d": [21], "why": "`len(nums2)` 换成量好的 `n`。"}, {"m": [15], "d": [22]},
  {"m": [16], "d": [23, 24], "why": "条件一样；切对了不交出 True，交出这一刀 `i`。"},
  {"m": [], "d": [25, 26], "why": "第一排左边的数太大，放多了，刀往左挪。"},
  {"m": [], "d": [27, 28], "why": "剩下的情况是放少了，刀往右挪。"}],
 'set-zeroes-in-matrix': [
  {"m": [1], "d": [1], "why": "不再保证第 0 行、第 0 列没有 0，函数名换成 `set_zeroes_all`。"},
  {"m": [2], "d": [2, 3], "why": "量出几行、几列，分成两行写：`rows` 写成 `m`，`cols` 写成 `n`。"},
  {"m": [], "d": [4], "why": "做记号会往第 0 行写 0，所以先插小旗 `row0`，记下第 0 行原来有没有 0。"},
  {"m": [], "d": [5, 6, 7, 8], "why": "第 0 列也一样：先插小旗 `col0`，记下第 0 列原来有没有 0。"},
  {"m": [3], "d": [9], "why": "第一遍改从第 1 行开始：第 0 行已经交给小旗 `row0` 了。" + RC},
  {"m": [4], "d": [10], "why": "第一遍也从第 1 列开始：第 0 列已经交给小旗 `col0` 了。"},
  {"m": [5], "d": [11], "why": RC}, {"m": [7], "d": [12], "why": "还是在这一行最左边做记号，" + RC},
  {"m": [6], "d": [13], "why": "还是在这一列最上面做记号，" + RC},
  {"m": [8], "d": [14], "why": RC}, {"m": [9], "d": [15], "why": RC}, {"m": [10], "d": [16], "why": RC}, {"m": [11], "d": [17], "why": RC},
  {"m": [], "d": [18, 19, 20], "why": "记号用完了，再照小旗 `col0`：第 0 列原来有 0，就把第 0 列全变 0。"},
  {"m": [], "d": [21, 22, 23], "why": "照小旗 `row0`：第 0 行原来有 0，就把第 0 行全变 0。"},
  {"m": [12], "d": [24]}]}
EVO_START = {'set-zeroes-in-matrix': "热身小题的两遍都留着：第一遍看到 0 就在行头、列头写记号，第二遍照记号清里面的格子，最后交出表格。只是第一遍改从 [1][1] 开始，名字换短了：`rows`、`cols` 写成 `m`、`n`，`row`、`col` 写成 `i`、`j`。"}

def remap(ls, mp):
    return sorted({y for x in ls for y in mp.get(x, [x])})

for pid, ed in EDITS.items():
    f = os.path.join(HERE, 'ladderfix', pid + '.json')
    b = os.path.join(BAK, 'ladderfix__' + pid + '.json')
    if not os.path.exists(b): shutil.copy(f, b)
    d = json.load(open(b, encoding='utf-8')); m = d['mid']
    old = m['code'].split('\n'); new, ex, mp = [], [], {}
    for i, l in enumerate(old, 1):
        if i in ed:
            mp[i] = []
            for t, e in ed[i]: new.append(t); ex.append(e); mp[i].append(len(new))
        else:
            new.append(l); ex.append(m['ex'][i - 1]); mp[i] = [len(new)]
    mp.update(MP.get(pid, {}))
    m['code'], m['ex'] = '\n'.join(new), ex
    for r in m['m2d']['rows']: r['d'] = remap(r['d'], mp)
    for r in m['m2s']['rows']: r['d'] = remap(r['d'], mp)
    for s in d['mini']['evo']['steps']: s['lines'] = remap(s['lines'], mp)
    d['mini']['evo']['base'] = remap(d['mini']['evo']['base'], mp)
    for r in m['m2d']['rows']:
        if len(r['d']) > 1 and pid in M2D_WHY and r['m'] == M2D_WHY[pid][0] and not r.get('why'): r['why'] = M2D_WHY[pid][1]
    if pid in M2D: m['m2d'] = {'rows': M2D[pid]}
    if pid in EVO_START: d['mini']['evo']['start'] = EVO_START[pid]
    if pid == 'median-of-two-sorted-arrays':   # the warm-up's own 宝宝题 ↔ 热身小题 table (v188, mini2) instead of the v120 one
        d['mini']['b2m'] = json.load(open(os.path.join(HERE, 'mini2', pid + '.json'), encoding='utf-8'))['b2m']
    for where, a, c in TEXT.get(pid, []):
        if where == 'hint': obj, k = m, 'hint'
        elif where == 'en.hint': obj, k = m['en'], 'hint'
        elif where.startswith('evo'): obj, k = d['mini']['evo']['steps'][int(where[3:])], 'how'
        else: obj = next(r for r in m['m2s']['rows'] if a in (r.get('why') or '')); k = 'why'
        assert a in obj[k], (pid, where); obj[k] = obj[k].replace(a, c)
    json.dump(d, open(f, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(pid, len(old), '→', len(new), 'lines')
