"""v169/v170 🧠 逻辑清单 inside the site (the user: 「把逻辑清单融进去 neetcode 150，代码随想录，接着刷，然后加一个新的小标题出来吧。
保留逻辑清单不要删」, then 「把…其他宝宝题1，过渡题，热身小题都加了吧」 — the standalone page docs/bb2_logic.html stays). Data: zt/logic.js
window.NC_LOGIC = {id: {baby|bb2|brg|mini: [tag, how, title, one]}} (tiyi/make_bb2_logic_page.py → tiyi/clogic.json → build.rb).
  · the problem list of NeetCode 150 / 代码随想录 / 接着刷 gets a section heading 「🧠 逻辑清单」 on top, its row opens #/logic
  · #/logic (or #/logic/<lv>): the list for the current 题单 (tabs for the three) and step (① 宝宝题 ② 宝宝题 2 ③ 过渡题 ④ 热身小题),
    13 logic cards that filter, search, one row per problem → opens it
  · every 🍼 宝宝题 / 🍼 宝宝题 2 / 🌉 过渡题 / 🧩 热身小题 card's answer says 「🧠 用了什么逻辑」 with its tag and sentence"""
t = open('template.html', encoding='utf-8').read()

def sub(a, b, n=1):
    global t
    assert t.count(a) == n, (t.count(a), a[:90])
    t = t.replace(a, b)

# v173 a button in the top bar too (the user couldn't find the list: 「把卡片逻辑清单的内容全部加回去我的这个neetcode 150解法本里面去」)
sub('<a class="bs-link" href="#/basics" id="bsLink">入门基础</a>',
    '<a class="bs-link" href="#/basics" id="bsLink">入门基础</a>\n      <a class="bs-link lg-link" href="#/logic" id="lgLink" title="宝宝题、宝宝题 2、过渡题、热身小题、原题、高频变形题各用了什么逻辑">🧠 逻辑清单</a>')
sub('<main class="bs" id="bs" aria-label="入门基础"></main>',
    '<main class="bs" id="bs" aria-label="入门基础"></main>\n  <main class="lg" id="lg" aria-label="逻辑清单"></main>')
sub("    '<a class=\"mm-row\" href=\"#/basics\">📚 入门基础</a>' +",
    "    '<a class=\"mm-row\" href=\"#/basics\">📚 入门基础</a>' +\n    '<a class=\"mm-row\" href=\"#/logic\">🧠 逻辑清单</a>' +")

CSS = r"""/* ---------- v169 🧠 宝宝题 2 逻辑清单 ---------- */
:root{--lg-count:#C2410C;--lg-loop:#2563EB;--lg-dict:#7C3AED;--lg-best:#B45309;--lg-table:#0F766E;--lg-stack:#BE185D;--lg-heap:#4D7C0F;--lg-split:#0369A1;--lg-back:#9333EA;--lg-case:#B91C1C;--lg-ptr:#0891B2;--lg-rec:#A16207;--lg-find:#15803D}
@media (prefers-color-scheme: dark){:root:not([data-theme="light"]){--lg-count:#FB923C;--lg-loop:#60A5FA;--lg-dict:#A78BFA;--lg-best:#FBBF24;--lg-table:#2DD4BF;--lg-stack:#F472B6;--lg-heap:#A3E635;--lg-split:#38BDF8;--lg-back:#C084FC;--lg-case:#F87171;--lg-ptr:#22D3EE;--lg-rec:#FACC15;--lg-find:#4ADE80}}
:root[data-theme="dark"]{--lg-count:#FB923C;--lg-loop:#60A5FA;--lg-dict:#A78BFA;--lg-best:#FBBF24;--lg-table:#2DD4BF;--lg-stack:#F472B6;--lg-heap:#A3E635;--lg-split:#38BDF8;--lg-back:#C084FC;--lg-case:#F87171;--lg-ptr:#22D3EE;--lg-rec:#FACC15;--lg-find:#4ADE80}
:root{--lo-hash:#7C3AED;--lo-twoptr:#0891B2;--lo-window:#0D9488;--lo-prefix:#4F46E5;--lo-stack:#BE185D;--lo-bsearch:#2563EB;--lo-linked:#0369A1;--lo-tree:#15803D;--lo-graph:#A16207;--lo-graph2:#9A3412;--lo-heap:#4D7C0F;--lo-back:#9333EA;--lo-trie:#6D28D9;--lo-dp:#0F766E;--lo-greedy:#B45309;--lo-sort:#C2410C;--lo-math:#475569;--lo-bit:#B91C1C}
@media (prefers-color-scheme: dark){:root:not([data-theme="light"]){--lo-hash:#A78BFA;--lo-twoptr:#22D3EE;--lo-window:#2DD4BF;--lo-prefix:#818CF8;--lo-stack:#F472B6;--lo-bsearch:#60A5FA;--lo-linked:#38BDF8;--lo-tree:#4ADE80;--lo-graph:#FACC15;--lo-graph2:#FB923C;--lo-heap:#A3E635;--lo-back:#C084FC;--lo-trie:#C4B5FD;--lo-dp:#5EEAD4;--lo-greedy:#FBBF24;--lo-sort:#FDBA74;--lo-math:#CBD5E1;--lo-bit:#F87171}}
:root[data-theme="dark"]{--lo-hash:#A78BFA;--lo-twoptr:#22D3EE;--lo-window:#2DD4BF;--lo-prefix:#818CF8;--lo-stack:#F472B6;--lo-bsearch:#60A5FA;--lo-linked:#38BDF8;--lo-tree:#4ADE80;--lo-graph:#FACC15;--lo-graph2:#FB923C;--lo-heap:#A3E635;--lo-back:#C084FC;--lo-trie:#C4B5FD;--lo-dp:#5EEAD4;--lo-greedy:#FBBF24;--lo-sort:#FDBA74;--lo-math:#CBD5E1;--lo-bit:#F87171}
.lg{display:none;overflow:auto;min-height:0}
.app[data-view="logic"] .lg-link{border-color:var(--accent);background:var(--accent-soft)}
.app[data-view="logic"] .main{display:none}
.app[data-view="logic"] .lg{display:block}
.lg-wrap{max-width:1080px;margin:0 auto;padding:24px 20px 64px;display:grid;gap:28px}
.lg-head{display:grid;gap:10px}
.lg-head h2{margin:0;font-size:26px;line-height:1.3}
.lg-head p{margin:0;max-width:46em;color:var(--muted);font-size:14.5px;line-height:1.75}
.lg-head p b{color:var(--ink)}
.lg-tabs{display:flex;flex-wrap:wrap;gap:8px}
.lg-tabs button{display:inline-flex;align-items:baseline;gap:8px;padding:7px 16px;border:1px solid var(--line);border-radius:8px;background:var(--surface);color:var(--muted);font:700 15px/1.4 var(--sans);cursor:pointer}
.lg-tabs button span{font:400 12.5px/1 var(--mono)}
.lg-tabs button:hover{color:var(--ink);border-color:var(--accent)}
.lg-tabs button[aria-selected="true"]{background:var(--accent);border-color:var(--accent);color:var(--accent-ink)}
.lg-lvs{display:flex;flex-wrap:wrap;gap:6px}
.lg-lvs button{padding:4px 13px;border:1px solid var(--line);border-radius:99px;background:var(--surface);color:var(--muted);font:600 13.5px/1.5 var(--sans);cursor:pointer}
.lg-lvs button:hover{color:var(--ink);border-color:var(--accent)}
.lg-lvs button[aria-selected="true"]{border-color:var(--accent);background:var(--accent-soft);color:var(--accent)}
.lg-lvs button:focus-visible{outline:2px solid var(--accent);outline-offset:2px}
.lg-sec{display:grid;gap:12px}
.lg-sec h3,.lg-topic h3{margin:0;font-size:19px;line-height:1.4}
.lg-sec h3 small,.lg-topic h3 small{margin-left:10px;font-size:13px;font-weight:400;color:var(--muted)}
.lg-cards{display:grid;grid-template-columns:repeat(auto-fill,minmax(196px,1fr));gap:10px}
.lg-c{display:grid;gap:4px;align-content:start;min-width:0;padding:11px 13px;border:1px solid var(--line);border-radius:10px;background:var(--surface);color:var(--ink);font:400 13px/1.55 var(--sans);text-align:left;cursor:pointer}
.lg-c:hover:not(:disabled){border-color:var(--tc)}
.lg-c[aria-pressed="true"]{border-color:var(--tc);box-shadow:inset 0 0 0 1px var(--tc)}
.lg-c:disabled{opacity:.45;cursor:default}
.lg-c.all{--tc:var(--accent);background:var(--accent-soft)}
.lg-ct{display:flex;align-items:baseline;gap:8px}
.lg-ct b{min-width:0;font-size:14.5px}
.lg-ct em{margin-left:auto;white-space:nowrap;font:400 12.5px/1 var(--mono);font-style:normal;color:var(--muted)}
.lg-c .lg-say{color:var(--muted)}
.lg-dot{flex:none;align-self:center;width:9px;height:9px;border-radius:50%;background:var(--tc)}
.lg code,.blg code{font:500 12.5px/1.4 var(--mono);background:var(--code-line);padding:1px 5px;border-radius:4px;overflow-wrap:anywhere}
.lg-tools{display:flex;flex-wrap:wrap;gap:10px;align-items:center}
.lg-tools input{flex:1 1 260px;min-width:0;padding:8px 12px;border:1px solid var(--line);border-radius:8px;background:var(--surface);color:var(--ink);font:400 14.5px/1.5 var(--sans)}
.lg-tools input:focus-visible,.lg-c:focus-visible,.lg-tabs button:focus-visible,.lg-row:focus-visible{outline:2px solid var(--accent);outline-offset:2px}
.lg-st{font-size:13px;color:var(--muted)}
.lg-tools button{padding:5px 12px;border:1px solid var(--line);border-radius:99px;background:transparent;color:var(--muted);font:400 13px/1.4 var(--sans);cursor:pointer}
.lg-topics{display:grid;gap:30px}
.lg-topic{display:grid;gap:10px}
.lg-list{border:1px solid var(--line);border-radius:12px;background:var(--surface);overflow:hidden}
.lg-row{display:grid;grid-template-columns:minmax(140px,1fr) minmax(0,1.45fr) minmax(0,2fr);gap:6px 18px;padding:12px 16px;border-top:1px solid var(--line);color:var(--ink);text-decoration:none}
.lg-row:first-child{border-top:0}
.lg-row:hover{background:var(--surface-2)}
.lg-o,.lg-t,.lg-h{display:grid;gap:2px;align-content:start;min-width:0}
.lg-no{font:400 12.5px/1.5 var(--mono);color:var(--muted)}
.lg-o b{font-size:14.5px}
.lg-t b{font-size:14px;font-weight:600}
.lg-t span{font-size:13px;line-height:1.6;color:var(--muted)}
.lg-h>span:last-child{font-size:14px;line-height:1.7}
.lg-tag{display:inline-flex;align-items:center;gap:6px;justify-self:start;color:var(--tc);font:700 12.5px/1.5 var(--sans)}
.lg-empty{margin:0;padding:24px;text-align:center;color:var(--muted);border:1px dashed var(--line);border-radius:12px}
@media (max-width:760px){.lg-wrap{padding:16px 14px 48px}.lg-row{grid-template-columns:1fr;padding:12px 14px}}
.blg{margin:12px 0 0;padding:9px 13px;border-left:3px solid var(--tc);border-radius:8px;background:color-mix(in srgb,var(--tc) 8%,var(--surface))}
.blg-h{display:flex;flex-wrap:wrap;align-items:center;gap:6px 12px;margin:0}
.blg-h b{font-size:14px}
.blg-how{margin:4px 0 0;font-size:14px;line-height:1.75;color:var(--ink);overflow-wrap:anywhere}
.blg-more{display:inline-block;margin-top:4px;font-size:12.5px;color:var(--accent);text-decoration:none}
.blg-more:hover{text-decoration:underline}
.cat.lg-side .row .nm{font-weight:600}
.cat.lg-side .row .cn{display:block;font-weight:400}
"""
sub('/* ---------- 入门基础 ---------- */\n.bs{display:none;', CSS + '/* ---------- 入门基础 ---------- */\n.bs{display:none;')

JS = r"""/* ---------- v169 🧠 宝宝题 2 逻辑清单 (patch_blogic.py) ---------- */
var LG = {src: null, lv: 'baby', pick: null, q: ''};
var LG_LVS = {baby: ['① 🍼 宝宝题', '🍼', '宝宝题'], bb2: ['② 🍼 宝宝题 2', '🍼', '宝宝题 2'], brg: ['③ 🌉 过渡题', '🌉', '过渡题'], mini: ['④ 🧩 热身小题', '🧩', '热身小题'], orig: ['⑤ 📌 原题', '⭐', '原题'], star: ['⑥ ⭐ 高频变形题', '⭐', '高频变形题']};
var LG_SRCS = {nc: 'NeetCode 150', carl: '代码随想录', ext: '接着刷'};
var LG_TAGS = {
  count: ['数个数 / 累加', '碰到符合条件的就加 1，或者一路把数加起来。', '`count += 1`'],
  loop: ['控制循环怎么走', '倒着走、两层循环、`while` 走到条件满足才停、上下左右四个方向。', '`range(n - 1, -1, -1)`'],
  dict: ['用字典、集合记东西', '字典分组、查位置、记邻居；集合记下走过哪里。', '`d[key] = value`'],
  best: ['打擂台记最大', '一路比下去，碰到更大的就换掉记录。', '`best = max(best, x)`'],
  table: ['造表填格子', '先造一排或一张方格表，再一格一格填。', '`dp = [0] * (n + 1)`'],
  stack: ['叠盘子和排队', '栈：后放的先拿；队伍：先来的先走。', '`append` / `pop()` / `pop(0)`'],
  heap: ['堆：随时拿最小', '放进堆里，每次拿出来的都是最小的。', '`heappush` / `heappop`'],
  split: ['拆开与拼起来', '数字一位位摘下来、字符串拆开或拼起来、取二进制位。', '`n % 10`、`n // 10`'],
  back: ['拿起 · 记下 · 放回', '回溯三步：放进去，抄一份答案，再拿出来。', '`append` → `copy()` → `pop()`'],
  case: ['先判断特殊情况', '空的、出界的、没有数的地方，先单独处理。', '`if not strs:`'],
  ptr: ['两根手指', '左右两根往中间走，或者快慢两根一起走。', '`left += 1`、`right -= 1`'],
  rec: ['请更小的自己（递归）', '函数自己调用自己，先写好「空了就停」。', '`1 + f(左) + f(右)`'],
  find: ['找到就马上交出', '一个个看，找到就 `return`，看完都没有才交出「没有」。', '`return True`']
};
function lgData(){ return window.NC_LOGIC || {}; }
function lgMd(s){ return esc(s).replace(/`([^`]+)`/g, '<code>$1</code>'); }
var LG_TAGS_O = {
  hash: ['字典 / 集合（哈希表）', '把见过的东西记进本子，下次一查就知道。', '`seen = {}`'],
  twoptr: ['双指针', '两根手指从两头往中间走，或者一快一慢一起走。', '`left, right = 0, n - 1`'],
  window: ['滑动窗口', '右边一格格扩，不合格了就从左边缩，守住一段连续的区间。', '`while 不合格: left += 1`'],
  prefix: ['前缀和 / 前后缀', '先把「从头加到这里」的和算好，之后一减就得到一段。', '`pre[i + 1] = pre[i] + x`'],
  stack: ['栈 / 单调栈 / 队列', '后放的先拿；单调栈帮你找「下一个更大的」。', '`stack.append(i)` / `stack.pop()`'],
  bsearch: ['二分查找', '每次看中间，砍掉一半；也可以二分「答案」。', '`mid = (left + right) // 2`'],
  linked: ['链表指针', '改 `next` 把节点接来接去，常用一个假的头节点。', '`cur.next = prev`'],
  tree: ['树的递归 / 遍历', '左右子树交给更小的自己去算，再合起来。', '`f(root.left)`、`f(root.right)`'],
  graph: ['图和网格搜索', 'DFS / BFS 走遍格子或图，数连通块，也用并查集。', '`for dr, dc in dirs:`'],
  graph2: ['图的进阶算法', '拓扑排序、最短路、最小生成树。', '`heappop` + `dist`'],
  heap: ['堆 / 优先队列', '随时拿出最小（或最大）的那个。', '`heappush` / `heappop`'],
  back: ['回溯', '拿起 · 记下 · 放回，把所有组合试一遍。', '`append` → 递归 → `pop`'],
  trie: ['字典树', '每个字母一层，单词沿着字母往下走。', '`node = node.children[c]`'],
  dp: ['动态规划', '造一张表，每一格用前面的格子算出来。', '`dp[i] = … dp[i - 1] …`'],
  greedy: ['贪心', '每一步都选眼前最好的，最后整体也最好。', '`farthest = max(farthest, i + x)`'],
  sort: ['排序 / 区间', '先排好序再扫一遍；区间按开头排好再合并。', '`intervals.sort()`'],
  math: ['数学 / 模拟', '照规则一步步算，或者用一个公式。', '`n % 10`、`n // 10`'],
  bit: ['位运算', '异或、与、移位，直接在二进制上做事。', '`x ^ y`、`n & 1`']
};
/** v171 ⭐ 高频变形题 cards (keys v0…, u0…) use the 18 types of the 原题逻辑清单; the other steps the 13 card types */
function lgStarKey(k){ return /^[vu]\d+$/.test(k); }
function lgTags(lv){ return lv === 'star' || lv === 'orig' || lgStarKey(lv) ? LG_TAGS_O : LG_TAGS; }
function lgCol(lv, t){ return 'var(' + (lv === 'star' || lv === 'orig' || lgStarKey(lv) ? '--lo-' : '--lg-') + t + ')'; }
/** the [tag, how, title, one] entries of one problem for one step (⭐: one per card) */
function lgEntries(e, lv){ if (!e) return []; return lv === 'star' ? Object.keys(e).filter(lgStarKey).map(k => e[k]) : (e[lv] ? [e[lv]] : []); }
function lgCount(s, lv){ const d = lgData(); return LISTS[s] ? LISTS[s].items.filter(p => d[p.id] && (!lv || lgEntries(d[p.id], lv).length)).length : 0; }
/** the new heading on top of the problem list of NeetCode 150 / 代码随想录 / 接着刷 */
function lgSideHTML(){
  if (!LG_SRCS[S.list]) return '';
  const n = lgCount(S.list); if (!n) return '';
  return '<section class="cat lg-side"><div class="cat-h"><h2>🧠 逻辑清单</h2><span class="cnt">13 种逻辑</span></div><ol>' +
    '<li><a class="row" href="#/logic"><span class="nm">宝宝题、宝宝题 2、过渡题、热身小题、原题、高频变形题各用了什么逻辑<span class="cn">' + n + ' 题 · 每张卡一句大白话，按种类分好</span></span></a></li></ol></section>';
}
/** on a 🍼 宝宝题 / 🍼 宝宝题 2 / 🌉 过渡题 / 🧩 热身小题 / ⭐ 高频变形题 card's answer */
function blogicCardHTML(p, lv){
  const v = (lgData()[p.id] || {})[lv], T = lgTags(lv); if (!v || !T[v[0]]) return '';
  const step = lgStarKey(lv) ? 'star' : lv;
  return '<div class="blg" style="--tc:' + lgCol(lv, v[0]) + '"><p class="blg-h"><b>🧠 用了什么逻辑</b><span class="lg-tag"><i class="lg-dot"></i>' + esc(T[v[0]][0]) + '</span></p>' +
    '<p class="blg-how">' + lgMd(v[1]) + '</p><a class="blg-more" href="#/logic/' + step + '">看这个题单所有' + LG_LVS[step][2] + '的逻辑清单 →</a></div>';
}
function renderLogic(){
  const el = document.getElementById('lg'); if (!el) return;
  if (!LG_SRCS[LG.src] || !lgCount(LG.src)) LG.src = LG_SRCS[S.list] && lgCount(S.list) ? S.list : 'nc';
  if (!LG_LVS[LG.lv] || !lgCount(LG.src, LG.lv)) LG.lv = 'baby';
  const D = lgData(), src = LG.src, lv = LG.lv, T = lgTags(lv), unit = lv === 'star' ? '张' : '题';
  const cats = (ALL_CATS[src] || []).map(c => ({name: c.name, items: c.items.filter(p => lgEntries(D[p.id], lv).length)})).filter(c => c.items.length);
  const counts = {}; let total = 0;
  cats.forEach(c => c.items.forEach(p => lgEntries(D[p.id], lv).forEach(v => { counts[v[0]] = (counts[v[0]] || 0) + 1; total++; })));
  const order = Object.keys(T).sort((a, b) => (counts[b] || 0) - (counts[a] || 0));
  const top = order.slice(0, 4).map(t => T[t][0].split(/[ /（]/)[0]).join('、');
  const row = (p, v) => '<a class="lg-row" href="#/' + p.id + '" data-tag="' + v[0] + '" data-key="' + esc(((p.n || '') + ' ' + (p.cn || '') + ' ' + p.name + ' ' + v[2]).toLowerCase()) + '">' +
    '<span class="lg-o"><span class="lg-no">' + (p.n ? '#' + esc(String(p.n)) : '') + '</span><b>' + esc(p.cn || p.name) + '</b></span>' +
    '<span class="lg-t"><b>' + LG_LVS[lv][1] + ' ' + esc(v[2]) + '</b><span>' + esc(v[3]) + '</span></span>' +
    '<span class="lg-h" style="--tc:' + lgCol(lv, v[0]) + '"><span class="lg-tag"><i class="lg-dot"></i>' + esc(T[v[0]] ? T[v[0]][0] : v[0]) + '</span><span>' + lgMd(v[1]) + '</span></span></a>';
  el.innerHTML = '<div class="lg-wrap">' +
    '<header class="lg-head"><h2>🧠 逻辑清单</h2>' +
      '<p>每道原题前面有四级练习卡：🍼 宝宝题 → 🍼 宝宝题 2 → 🌉 过渡题 → 🧩 热身小题，接着是 📌 原题，后面还有 ⭐ 高频变形题。这里把<b>每张卡的答案用了什么逻辑</b>，一张一句大白话写出来，再分好类（练习卡 13 种，原题和高频变形题 18 种；原题那一级配上它的 ⭐ 口诀）。先选题单，再选哪一级；点一行就打开那道题。</p>' +
      '<div class="lg-tabs" role="tablist" aria-label="选题单">' + Object.keys(LG_SRCS).filter(s => lgCount(s)).map(s =>
        '<button type="button" role="tab" data-lgsrc="' + s + '" aria-selected="' + (s === src) + '">' + esc(LG_SRCS[s]) + '<span>' + lgCount(s) + '</span></button>').join('') + '</div>' +
      '<div class="lg-lvs" role="tablist" aria-label="选哪一级">' + Object.keys(LG_LVS).filter(k => lgCount(src, k)).map(k =>
        '<button type="button" role="tab" data-lglv="' + k + '" aria-selected="' + (k === lv) + '">' + LG_LVS[k][0] + '</button>').join('') + '</div>' +
    '</header>' +
    '<section class="lg-sec"><h3>' + Object.keys(T).length + ' 种逻辑<small>点一张卡，下面只看用这种逻辑的' + (lv === 'star' ? '卡' : '题') + '</small></h3><div class="lg-cards">' +
      '<button type="button" class="lg-c all" data-lgtag="all" aria-pressed="true"><span class="lg-ct"><i class="lg-dot"></i><b>全部逻辑</b><em>' + total + ' ' + unit + '</em></span>' +
        '<span class="lg-say">按主题看全部 ' + total + ' ' + unit + '。用得最多的是' + esc(top) + '。</span></button>' +
      order.map(t => '<button type="button" class="lg-c" data-lgtag="' + t + '" aria-pressed="false" style="--tc:' + lgCol(lv, t) + '"' + (counts[t] ? '' : ' disabled') + '>' +
        '<span class="lg-ct"><i class="lg-dot"></i><b>' + esc(T[t][0]) + '</b><em>' + (counts[t] || 0) + ' ' + unit + '</em></span>' +
        '<span class="lg-say">' + lgMd(T[t][1]) + '</span><span>' + lgMd(T[t][2]) + '</span></button>').join('') +
    '</div></section>' +
    '<div class="lg-tools"><input type="search" id="lgQ" placeholder="搜题号或题名，比如 1、两数之和、括号" autocomplete="off" aria-label="搜题号或题名">' +
      '<button type="button" id="lgClear" hidden>看全部</button><span class="lg-st" id="lgSt"></span></div>' +
    '<div class="lg-topics" id="lgTopics">' + cats.map(c => '<section class="lg-topic"><h3>' + esc(c.name) + '<small><span class="lg-cnt"></span> ' + unit + '</small></h3><div class="lg-list">' +
      c.items.map(p => lgEntries(D[p.id], lv).map(v => row(p, v)).join('')).join('') +
      '</div></section>').join('') + '<p class="lg-empty" id="lgEmpty" hidden>没有找到，换个词试试。</p></div>' +
  '</div>';
  LG.total = total; LG.unit = unit;
  document.getElementById('lgQ').value = LG.q;
  lgApply();
}
function lgApply(){
  const el = document.getElementById('lg'), words = LG.q.trim().toLowerCase();
  let shown = 0;
  el.querySelectorAll('.lg-topic').forEach(tp => {
    let n = 0;
    tp.querySelectorAll('.lg-row').forEach(r => { const ok = (!LG.pick || r.dataset.tag === LG.pick) && (!words || r.dataset.key.includes(words)); r.hidden = !ok; if (ok) n++; });
    tp.hidden = !n; tp.querySelector('.lg-cnt').textContent = n; shown += n;
  });
  document.getElementById('lgEmpty').hidden = shown > 0;
  el.querySelectorAll('.lg-c').forEach(b => b.setAttribute('aria-pressed', String(b.dataset.lgtag === (LG.pick || 'all'))));
  const filtered = LG.pick || words, T = lgTags(LG.lv);
  document.getElementById('lgClear').hidden = !filtered;
  document.getElementById('lgClear').textContent = '看全部 ' + LG.total + ' ' + LG.unit;
  document.getElementById('lgSt').textContent = filtered ? '找到 ' + shown + ' ' + LG.unit + (LG.pick ? '（' + T[LG.pick][0] + '）' : '') : '共 ' + LG.total + ' ' + LG.unit;
}
document.addEventListener('click', e => {
  const lg = e.target.closest && e.target.closest('#lg'); if (!lg) return;
  const tab = e.target.closest('[data-lgsrc]');
  if (tab) { LG.src = tab.dataset.lgsrc; LG.pick = null; LG.q = ''; renderLogic(); return; }
  const lvb = e.target.closest('[data-lglv]');
  if (lvb) { LG.lv = lvb.dataset.lglv; LG.pick = null; LG.q = ''; renderLogic(); return; }
  const c = e.target.closest('.lg-c');
  if (c && !c.disabled) {
    LG.pick = (c.dataset.lgtag === 'all' || LG.pick === c.dataset.lgtag) ? null : c.dataset.lgtag;
    lgApply();
    if (LG.pick) document.getElementById('lgQ').scrollIntoView({block: 'start'});
    return;
  }
  if (e.target.closest('#lgClear')) { LG.pick = null; LG.q = ''; document.getElementById('lgQ').value = ''; lgApply(); }
});
document.addEventListener('input', e => { if (e.target && e.target.id === 'lgQ') { LG.q = e.target.value; lgApply(); } });
if (window.ncReady && window.ncReady.then) window.ncReady.then(() => { if (document.getElementById('app').dataset.view === 'logic') renderLogic(); }, () => {});
"""
sub('function route(){', JS + 'function route(){')
sub("  if (id === 'notebook') {\n",
    "  if (id === 'logic' || id.startsWith('logic/')) {\n"
    "    app.dataset.view = 'logic';\n"
    "    LG.lv = LG_LVS[id.split('/')[1]] ? id.split('/')[1] : 'baby';\n"
    "    if (!S.cur) { const last = ls.get('last', null); S.cur = byId.has(last) ? last : DATA[0].id; }\n"
    "    LG.src = LG_SRCS[S.list] ? S.list : (LG.src || 'nc'); LG.pick = null; LG.q = '';\n"
    "    renderLogic();\n"
    "    $('#lg').scrollTop = 0; window.scrollTo(0, 0);\n"
    "    mobBars();\n"
    "    return;\n"
    "  }\n"
    "  if (id === 'notebook') {\n")
# the new heading on top of the problem list
sub("$('#list').innerHTML = html || emptyHTML();",
    "$('#list').innerHTML = (typeof lgSideHTML === 'function' ? lgSideHTML() : '') + (html || emptyHTML());")
# on the 🍼 宝宝题 2 card's answer, after its 🎯 line
sub("(/^(baby|bb2|brg)$/.test(lv) && m.link && m.link.text ? '<p class=\"mini-bridge baby-link-a\"><span>🎯 原题里的这一步</span>' + fmtEx(m.link.text) + '</p>' : '') +",
    "(/^(baby|bb2|brg)$/.test(lv) && m.link && m.link.text ? '<p class=\"mini-bridge baby-link-a\"><span>🎯 原题里的这一步</span>' + fmtEx(m.link.text) + '</p>' : '') +\n      (/^(baby|bb2|brg|mini|[vu]\\d+)$/.test(lv) ? blogicCardHTML(p, lv) : '') +")
open('template.html', 'w', encoding='utf-8').write(t)
print('patch_blogic: 🧠 逻辑清单 (list heading, #/logic with 4 steps, card line on 宝宝题 / 宝宝题 2 / 过渡题 / 热身小题)')
