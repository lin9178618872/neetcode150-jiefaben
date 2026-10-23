# One-off patch: two lists (NeetCode 150 + 代码随想录 extras), LeetCode numbers in the list, number search
t = File.read("template.html", encoding: "utf-8")
def rep!(t, a, b)
  raise "not found: #{a[0, 90]}" unless t.include?(a)
  t.sub!(a) { b }
end

CSS = <<~'CSS'
.listsw{display:flex;gap:6px;padding:12px 16px 0}
.listsw button{flex:1;border:1px solid var(--line);background:var(--surface);border-radius:9px;padding:7px 8px;font-size:12.5px;line-height:1.35;color:var(--muted);display:grid;gap:2px;text-align:center}
.listsw button b{font-weight:600;font-size:13px;color:var(--ink)}
.listsw button span{font:500 11px/1 var(--mono);color:var(--faint)}
.listsw button[aria-pressed="true"]{border-color:var(--accent);background:var(--accent-soft)}
.listsw button[aria-pressed="true"] b,.listsw button[aria-pressed="true"] span{color:var(--accent)}
.row .num{font:500 10.5px/1 var(--mono);color:var(--faint);flex:none;min-width:26px}
.row .cn{color:var(--faint);font-size:12.5px}
.ref-note{font-size:12px;color:var(--fuzzy)}
.carl-link{color:var(--accent);text-decoration:none;font-weight:500}
.carl-link:hover{text-decoration:underline}
CSS
rep!(t, ".filters{padding:14px 16px 12px;", CSS + ".filters{padding:14px 16px 12px;")

rep!(t, %q{      <div class="filters">},
        %q{      <div class="listsw" id="listSw" role="group" aria-label="选择题单"></div>
      <div class="filters">})

# ---- data prep: per-list categories, richer search text ----
rep!(t, "const byId = new Map(), CATS = [];", "const byId = new Map(), ALL_CATS = {nc: [], carl: []};\nlet CATS = ALL_CATS.nc;")
rep!(t, "  p.hay = (p.name + ' ' + p.id + ' ' + p.cat + ' ' + p.topics.join(' ')).toLowerCase();\n  byId.set(p.id, p);\n  let c = CATS.find(c => c.name === p.cat);\n  if (!c) { c = {name: p.cat, items: []}; CATS.push(c); }\n  c.items.push(p);",
        "  p.src = p.src || 'nc';\n" \
        "  p.hay = (p.name + ' ' + (p.cn || '') + ' ' + p.id + ' ' + p.cat + ' ' + (p.n ? '#' + p.n + ' ' + p.n : '') + ' ' + p.topics.join(' ')).toLowerCase();\n" \
        "  byId.set(p.id, p);\n" \
        "  const list = ALL_CATS[p.src];\n" \
        "  let c = list.find(c => c.name === p.cat);\n" \
        "  if (!c) { c = {name: p.cat, items: []}; list.push(c); }\n" \
        "  c.items.push(p);")
rep!(t, "$('#brandSub').textContent = DATA.length + ' 题 · ' + totalSols + ' 份通过解法 · ' + minD.slice(0,7) + ' → ' + maxD.slice(0,7);",
        "const LISTS = {\n" \
        "  nc: {key: 'nc', label: 'NeetCode 150', items: DATA.filter(p => p.src === 'nc')},\n" \
        "  carl: {key: 'carl', label: '代码随想录', items: DATA.filter(p => p.src === 'carl')}\n" \
        "};\n" \
        "function listItems(){ return LISTS[S.list].items; }\n" \
        "function renderBrandSub(){\n" \
        "  const n = listItems().length;\n" \
        "  $('#brandSub').textContent = S.list === 'nc'\n" \
        "    ? n + ' 题 · ' + totalSols + ' 份通过解法 · ' + minD.slice(0, 7) + ' → ' + maxD.slice(0, 7)\n" \
        "    : n + ' 题 · 代码随想录题单里你没做过的 · 参考解法由 Claude 写';\n" \
        "}\n" \
        "function renderListSw(){\n" \
        "  $('#listSw').innerHTML = ['nc', 'carl'].map(k => {\n" \
        "    const L = LISTS[k], got = L.items.filter(p => statusOf(p.id) === 'got').length;\n" \
        "    return '<button type=\"button\" data-list=\"' + k + '\" aria-pressed=\"' + (S.list === k) + '\">' +\n" \
        "      '<b>' + L.label + '</b><span>' + got + ' / ' + L.items.length + ' 掌握</span></button>';\n" \
        "  }).join('');\n" \
        "}\n" \
        "function setList(k){\n" \
        "  if (!LISTS[k] || S.list === k) return;\n" \
        "  S.list = k; ls.set('list', k); CATS = ALL_CATS[k];\n" \
        "  stopPlay(); stopAnim();\n" \
        "  const first = listItems()[0];\n" \
        "  renderBrandSub(); renderProgress();\n" \
        "  if (first) location.hash = '#/' + first.id;\n" \
        "}")

# ---- state ----
rep!(t, "S.recall = ls.get('recall2', false) === true;",
        "S.list = LISTS[ls.get('list', 'nc')] ? ls.get('list', 'nc') : 'nc';\nCATS = ALL_CATS[S.list];\nS.recall = ls.get('recall2', false) === true;")

# ---- filtering is per list ----
rep!(t, "function matches(p){\n  const f = S.f;", "function matches(p){\n  const f = S.f;\n  if (p.src !== S.list) return false;")
rep!(t, "  DATA.forEach(p => counts[statusOf(p.id)]++);", "  listItems().forEach(p => counts[statusOf(p.id)]++);")
rep!(t, "  const counts = {all: DATA.length, new: 0, forgot: 0, fuzzy: 0, got: 0};",
        "  const counts = {all: listItems().length, new: 0, forgot: 0, fuzzy: 0, got: 0};")
rep!(t, "  const c = {new: 0, forgot: 0, fuzzy: 0, got: 0};\n  DATA.forEach(p => c[statusOf(p.id)]++);\n  const n = DATA.length, bar = $('#pbar').children;",
        "  const c = {new: 0, forgot: 0, fuzzy: 0, got: 0};\n  listItems().forEach(p => c[statusOf(p.id)]++);\n  const n = listItems().length || 1, bar = $('#pbar').children;")
rep!(t, "  refreshList();\n  if (S.cur) renderRate();\n}", "  renderListSw();\n  refreshList();\n  if (S.cur) renderRate();\n}")
rep!(t, "  $('#count').textContent = '显示 ' + visible.length + ' / ' + DATA.length + ' 题';",
        "  $('#count').textContent = '显示 ' + visible.length + ' / ' + listItems().length + ' 题';")

# ---- list rows: LeetCode number + Chinese title ----
rep!(t, "        '<span class=\"dot s-' + statusOf(p.id) + '\" title=\"' + ST_CN[statusOf(p.id)] + '\"></span>' +",
        "        '<span class=\"dot s-' + statusOf(p.id) + '\" title=\"' + ST_CN[statusOf(p.id)] + '\"></span>' +\n" \
        "        (p.n ? '<span class=\"num\">' + esc(p.n) + '</span>' : '') +")
rep!(t, "        '<span class=\"nm\">' + hlName(p.name) + '</span>' +",
        "        '<span class=\"nm\">' + hlName(p.name) + (p.cn ? ' <span class=\"cn\">' + esc(p.cn) + '</span>' : '') + '</span>' +")

# ---- detail header, links, solution card wording ----
rep!(t, "  const catItems = CATS.find(c => c.name === p.cat).items;",
        "  const cats = ALL_CATS[p.src] || CATS;\n  const catItems = (cats.find(c => c.name === p.cat) || {items: [p]}).items;")
rep!(t, "      '<h2>' + esc(p.name) + '</h2>' +",
        "      '<h2>' + esc(p.name) + '</h2>' +\n" \
        "      (p.cn ? '<p class=\"target\"><span class=\"tag\">中文</span><span>' + esc(p.cn) + '</span></p>' : '') +")
rep!(t, "        '<span class=\"links\"><a href=\"https://neetcode.io/problems/' + p.id + '/question\" target=\"_blank\" rel=\"noopener\">NeetCode ↗</a>' +",
        "        '<span class=\"links\">' +\n" \
        "        (p.src === 'nc' ? '<a href=\"https://neetcode.io/problems/' + p.id + '/question\" target=\"_blank\" rel=\"noopener\">NeetCode ↗</a>' : '') +\n" \
        "        (p.carl ? '<a class=\"carl-link\" href=\"' + esc(p.carl) + '\" target=\"_blank\" rel=\"noopener\">代码随想录讲解 ↗</a>' : '') +")
rep!(t, "      '<div class=\"sols-h\"><h3>我的解法<span>' + sols.length + ' 份</span></h3></div>' +",
        "      '<div class=\"sols-h\">' +\n" \
        "        (p.src === 'nc'\n" \
        "          ? '<h3>我的解法<span>' + sols.length + ' 份</span></h3>'\n" \
        "          : '<h3>参考解法<span>Claude 写的，不是你提交的</span></h3><span class=\"ref-note\">这题你还没做过，建议先自己写一遍再看</span>') +\n" \
        "      '</div>' +")
rep!(t, "          '<span class=\"l1\"><span class=\"lang\">' + (s.l === 'py' ? 'PY' : 'JAVA') + '</span>' + (i === 0 ? '最新' : '第 ' + (sols.length - i) + ' 版') + '</span>' +\n          '<span class=\"l2\">' + s.d2 + (s.n > 1 ? ' ×' + s.n : '') + '</span>' +",
        "          '<span class=\"l1\"><span class=\"lang\">' + (s.l === 'py' ? 'PY' : 'JAVA') + '</span>' + (p.src === 'nc' ? (i === 0 ? '最新' : '第 ' + (sols.length - i) + ' 版') : '参考解法') + '</span>' +\n" \
        "          '<span class=\"l2\">' + (p.src === 'nc' ? s.d2 + (s.n > 1 ? ' ×' + s.n : '') : 'Python') + '</span>' +")
rep!(t, "    '<span>' + (s.d === s.d2 ? s.d + ' 提交' : s.d + ' 首次 · ' + s.d2 + ' 最近') + '</span>' +\n    (s.n > 1 ? '<span>同样的代码通过 ' + s.n + ' 次</span>' : '') +\n    (s.ms != null ? '<span>' + s.ms + ' ms</span>' : '') +",
        "    (s.d ? '<span>' + (s.d === s.d2 ? s.d + ' 提交' : s.d + ' 首次 · ' + s.d2 + ' 最近') + '</span>' : '<span>参考解法</span>') +\n" \
        "    (s.n > 1 && s.d ? '<span>同样的代码通过 ' + s.n + ' 次</span>' : '') +\n" \
        "    (s.ms != null ? '<span>' + s.ms + ' ms</span>' : '') +")

# ---- routing: opening a problem switches to its list ----
rep!(t, "  if (id && byId.has(id)) {\n    if (id !== S.cur) { stopPlay(); stopAnim();",
        "  if (id && byId.has(id)) {\n    const target = byId.get(id);\n" \
        "    if (target.src !== S.list) { S.list = target.src; ls.set('list', S.list); CATS = ALL_CATS[S.list]; renderBrandSub(); renderListSw(); renderFilters(); }\n" \
        "    if (id !== S.cur) { stopPlay(); stopAnim();")
rep!(t, "    if (!S.cur) { const last = ls.get('last', null); S.cur = byId.has(last) ? last : DATA[0].id; }\n    renderNotebook();",
        "    if (!S.cur) { const last = ls.get('last', null); S.cur = byId.has(last) ? last : DATA[0].id; }\n    renderNotebook();")
rep!(t, "    app.dataset.view = 'list';\n    if (!S.cur) { const last = ls.get('last', null); S.cur = byId.has(last) ? last : DATA[0].id; }",
        "    app.dataset.view = 'list';\n    if (!S.cur) { const last = ls.get('last', null); S.cur = byId.has(last) ? last : (listItems()[0] || DATA[0]).id; }")

# ---- switcher wiring + notebook covers both lists ----
rep!(t, "document.querySelector('.filters').addEventListener('click', e => {",
        "$('#listSw').addEventListener('click', e => { const b = e.target.closest('button[data-list]'); if (b) setList(b.dataset.list); });\n" \
        "document.querySelector('.filters').addEventListener('click', e => {")
rep!(t, "  CATS.forEach(c => {\n    const gs = groups.filter(g => g.p.cat === c.name);",
        "  ALL_CATS.nc.concat(ALL_CATS.carl).forEach(c => {\n    const gs = groups.filter(g => g.p.cat === c.name);")

# ---- boot ----
rep!(t, "updateNbCount();\nrenderProgress();", "updateNbCount();\nrenderBrandSub();\nrenderListSw();\nrenderProgress();")

File.write("template.html", t)
puts "patched"
