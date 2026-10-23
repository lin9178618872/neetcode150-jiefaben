# One-off patch: a third problem list, 「接着刷」 (the unsolved 「做完这题，接着刷」 problems with reference solutions)
t = File.read("template.html", encoding: "utf-8")
def rep!(t, a, b)
  raise "not found: #{a[0, 90]}" unless t.include?(a)
  t.sub!(a) { b }
end
def repfn!(t, from, upto, b)
  i = t.index(from) or raise "no start: #{from}"
  j = t.index(upto, i) or raise "no end: #{upto}"
  t[i...j] = b
end

# data prep: third list; only your own NeetCode submissions count toward the header stats
rep!(t, "const byId = new Map(), ALL_CATS = {nc: [], carl: []};", "const byId = new Map(), ALL_CATS = {nc: [], carl: [], ext: []};")
rep!(t, "  p.sols.forEach(s => { totalSols++; if (s.d < minD) minD = s.d; if (s.d2 > maxD) maxD = s.d2; s.lc = s.c.toLowerCase(); });\n  p.src = p.src || 'nc';\n",
        "  p.src = p.src || 'nc';\n  p.sols.forEach(s => { if (p.src === 'nc') { totalSols++; if (s.d < minD) minD = s.d; if (s.d2 > maxD) maxD = s.d2; } s.lc = s.c.toLowerCase(); });\n")
rep!(t, "  carl: {key: 'carl', label: '代码随想录', items: DATA.filter(p => p.src === 'carl')}\n};",
        "  carl: {key: 'carl', label: '代码随想录', items: DATA.filter(p => p.src === 'carl')},\n  ext: {key: 'ext', label: '接着刷', items: DATA.filter(p => p.src === 'ext')}\n};")
rep!(t, "    : n + ' 题 · 代码随想录题单里你没做过的 · 参考解法由 Claude 写';",
        "    : S.list === 'carl' ? n + ' 题 · 代码随想录题单里你没做过的 · 参考解法由 Claude 写'\n    : n + ' 题 · 「做完这题，接着刷」里你还没做过的免费题 · 参考解法由 Claude 写';")
rep!(t, "  $('#listSw').innerHTML = ['nc', 'carl'].map(k => {", "  $('#listSw').innerHTML = ['nc', 'carl', 'ext'].map(k => {")
rep!(t, ".listsw button b{font-weight:600;font-size:13px;color:var(--ink)}", ".listsw button b{font-weight:600;font-size:12.5px;color:var(--ink);white-space:nowrap}")

# search that finds nothing here: show matches in the other two lists
repfn!(t, "function otherHits(){", "\nfunction renderList(){", <<'JS'.chomp)
function otherHits(){
  const saved = S.list, out = [];
  Object.keys(LISTS).forEach(k => {
    if (k === saved) return;
    S.list = k;
    const hits = LISTS[k].items.filter(matches);
    if (hits.length) out.push({other: k, hits: hits});
  });
  S.list = saved;
  return out;
}
function emptyHTML(){
  const os = otherHits();
  if (!os.length) return '<p class="empty">没有符合条件的题目。换个筛选条件试试。</p>';
  return '<p class="empty">这个题单里没有匹配的题。' + os.map(o => '<br>「' + esc(LISTS[o.other].label) + '」里有 ' + o.hits.length + ' 道：<br>' +
    o.hits.slice(0, 6).map(p => '<a href="#/' + p.id + '">' + (p.n ? '#' + esc(p.n) + ' ' : '') + esc(p.name) + '</a>').join('<br>') +
    (o.hits.length > 6 ? '<br>……' : '')).join('<br>') + '</p>';
}
JS

# problem page: 题意, where it comes from, Chinese LeetCode link
rep!(t, "      (p.cn ? '<p class=\"target\"><span class=\"tag\">中文</span><span>' + esc(p.cn) + '</span></p>' : '') +\n",
        "      (p.cn ? '<p class=\"target\"><span class=\"tag\">中文</span><span>' + esc(p.cn) + '</span></p>' : '') +\n" \
        "      (p.brief ? '<p class=\"target\"><span class=\"tag\">题意</span><span>' + esc(p.brief) + '</span></p>' : '') +\n" \
        "      (p.from && p.from.length ? '<p class=\"target\"><span class=\"tag\">来自</span><span>' + p.from.map(f => '<a class=\"from-link\" href=\"#/' + esc(f.id) + '\">' + (f.n ? esc(f.n) + '. ' : '') + esc(f.name) + '</a>').join('、') + ' 的「做完这题，接着刷」</span></p>' : '') +\n")
rep!(t, "        (p.lc ? '<a href=\"' + esc(p.lc) + '\" target=\"_blank\" rel=\"noopener\">LeetCode' + (p.n ? ' #' + esc(p.n) : '') + ' ↗</a>' : '') + '</span>' +",
        "        (p.lc ? '<a href=\"' + esc(p.lc) + '\" target=\"_blank\" rel=\"noopener\">LeetCode' + (p.n ? ' #' + esc(p.n) : '') + ' ↗</a>' : '') +\n" \
        "        (p.slug ? '<a href=\"https://leetcode.cn/problems/' + esc(p.slug) + '/\" target=\"_blank\" rel=\"noopener\">力扣中文 ↗</a>' : '') + '</span>' +")
rep!(t, ".carl-link:hover{text-decoration:underline}", ".carl-link:hover{text-decoration:underline}\n.from-link{color:var(--accent);text-decoration:none}\n.from-link:hover{text-decoration:underline}")

# 「做完这题，接着刷」: open our own solution when we have one; mark Premium problems
repfn!(t, "function nextHTML(p){", "\n\n/* ---------- 运行动画", <<'JS'.chomp)
function nextHTML(p){
  if (p.src === 'ext') return '';
  const list = (p.ext || []).slice(0, 10);
  const rows = list.map(x => {
    const d = x.d || 'Medium', q = !x.done && x.go ? byId.get(x.go) : null;
    const lcUrl = 'https://leetcode.com/problems/' + esc(x.s) + '/';
    return '<li><span class="d d-' + d + '" title="' + (DIFF_EN[d] || d) + '">' + d[0] + '</span>' +
      (q ? '<a class="t" href="#/' + esc(q.id) + '">' + esc(x.t) + (q.cn ? ' <span class="cn">' + esc(q.cn) + '</span>' : '') + '</a>'
         : '<a class="t" href="' + lcUrl + '" target="_blank" rel="noopener">' + esc(x.t) + '</a>') +
      (x.done ? '<a class="done" href="#/' + esc(x.done) + '">✓ 你在 150 里做过</a>'
        : q ? '<a class="done" href="#/' + esc(q.id) + '">看解法 · ' + esc(LISTS[q.src].label) + '</a>'
        : x.paid ? '<span class="lc paid" title="LeetCode 会员才能打开">会员题</span>'
        : '<a class="lc" href="' + lcUrl + '" target="_blank" rel="noopener">去 LeetCode ↗</a>') +
      '</li>';
  }).join('');
  const fresh = list.filter(x => !x.done).length;
  return '<section class="next" aria-label="扩展练习">' +
    '<div class="next-h"><h3>做完这题，接着刷</h3><span class="sub">' +
      (list.length ? 'LeetCode 上的相似题 · ' + fresh + ' 道还没做过' : '') + '</span></div>' +
    (rows ? '<ol>' + rows + '</ol>'
          : '<p class="empty">LeetCode 没有给这题推荐相似题。可以从同一分类里挑一道没掌握的接着练。</p>') +
    '</section>';
}
JS
rep!(t, ".next .done:hover{text-decoration:underline}", ".next .done:hover{text-decoration:underline}\n.next .paid{margin-left:auto;font-size:12px;color:var(--faint);white-space:nowrap}\n.next .t .cn{color:var(--muted);font-size:12px}")

# 入门基础 lists stay about your two main lists; the 问答本 table of contents includes all three
rep!(t, "DATA.forEach(p => (PRE_BY_CAT[p.cat] || []).forEach(id => { (MOD_PROBS[id] = MOD_PROBS[id] || []).push(p); }));",
        "DATA.forEach(p => { if (p.src === 'ext') return; (PRE_BY_CAT[p.cat] || []).forEach(id => { (MOD_PROBS[id] = MOD_PROBS[id] || []).push(p); }); });")
rep!(t, "  ALL_CATS.nc.concat(ALL_CATS.carl).forEach(c => {", "  ALL_CATS.nc.concat(ALL_CATS.carl, ALL_CATS.ext).forEach(c => {")
rep!(t, "  '位运算': ['py-basics'], '数学': ['py-basics'], '其他': ['py-basics']",
        "  '位运算': ['py-basics'], '数学': ['py-basics'], '其他': ['py-basics'],\n" \
        "  '数组与哈希': ['py-collections', 'hash-stack-queue'], '双指针': ['two-pointers-window'], '栈': ['hash-stack-queue'],\n" \
        "  '字典树': ['hash-stack-queue'], '堆': ['graph-greedy-heap'], '回溯': ['backtracking'], '图': ['graph-greedy-heap'],\n" \
        "  '图（进阶）': ['graph-greedy-heap'], '动态规划（二维）': ['dp'], '贪心': ['graph-greedy-heap'], '区间': ['arrays-strings'],\n" \
        "  '数学与几何': ['py-basics']")
File.write("template.html", t)
puts "patched: #{t.bytesize} bytes"
