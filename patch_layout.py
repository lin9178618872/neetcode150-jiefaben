"""v113 版面 (vivid_layout.js): sticky section chips on wide screens, the title's 资料 folded into one row, 我的解法's
★ 这题的关键 points up to ⭐ instead of repeating it, and the 🏢 追问 card starts folded. Run LAST."""
t = open('template.html', encoding='utf-8').read()

def sub(a, b):
    global t
    assert t.count(a) == 1, (t.count(a), a[:80])
    t = t.replace(a, b)

sub("/* ---------- 🍼 宝宝题：比热身小题还简单的一小步。", open('vivid_layout.js', encoding='utf-8').read() + "/* ---------- 🍼 宝宝题：比热身小题还简单的一小步。")
# (a) the chips row, filled after each problem is drawn
sub("  '<article class=\"sheet\">' +\n", "  '<article class=\"sheet\">' + '<nav class=\"dtoc\" id=\"dtoc\" aria-label=\"这一题的目录\"></nav>' +\n")
sub("function renderDetail(){\n", "function renderDetail(){\n  setTimeout(dtocFill, 0);\n")
# (b) 资料 folded
sub("      fqHTML(p) +\n      kpuHTML(p) +\n      vidsHTML(p) +\n      (p.rec ? '<p class=\"target\"><span class=\"tag\">目标</span><span>' + esc(p.rec) + '</span></p>' : '') +\n      preHTML(p) +\n",
    "      tinfoHTML(p, fqHTML(p) + kpuHTML(p) + vidsHTML(p) + (p.rec ? '<p class=\"target\"><span class=\"tag\">目标</span><span>' + esc(p.rec) + '</span></p>' : '') + preHTML(p)) +\n")
# (c) ★ 这题的关键 points up
sub("(S.drill ? '默写中，答案先藏着' : '点开看这题最关键的 ' + s.key.length + ' 行')", "(S.drill ? '默写中，答案先藏着' : '最关键的 ' + s.key.length + ' 行在页面最上面 ⭐；点开看怎么学')")
sub("    '<div class=\"keyc-body\">' + items + how + keyCatHTML(p) + '</div></details>';",
    "    '<div class=\"keyc-body\">' + (S.drill ? items : '<p class=\"keyc-why\">这 ' + s.key.length + ' 行关键代码，连同讲解、公式、用法和例子，都在页面最上面的「⭐ 先看关键的几行」。 <button type=\"button\" class=\"kc-go\">⭐ 跳上去看</button></p>') + how + keyCatHTML(p) + '</div></details>';")
# (d) 🏢 追问 folded
sub("  return '<section class=\"mini lv-' + lv + '\" data-lv=\"' + lv + '\"", "  return '<section class=\"mini lv-' + lv + (lv === 'v2' ? ' v2-fold' : '') + '\" data-lv=\"' + lv + '\"")
sub("    (L.vary ? varyChgHTML(m) : '') +\n", "    (L.vary ? varyChgHTML(m) : '') +\n    (lv === 'v2' ? '<button type=\"button\" class=\"v2-open\">展开这道追问：题目、例子和答题框 ▾</button>' : '') +\n")
sub("function ladderGo(k){\n", "function ladderGo(k){\n  if (k === 'v2') { const s = $('#detail .mini.lv-v2'); if (s) s.classList.remove('v2-fold'); }\n")
css = (".dtoc{position:sticky;top:0;z-index:6;display:flex;flex-wrap:wrap;gap:6px;margin:-4px 0 10px;padding:8px 0;background:var(--bg);border-bottom:1px solid var(--line)}"
  ".dtoc:empty{display:none}html.m .dtoc{display:none}"
  ".dtoc button{padding:4px 12px;border:1px solid var(--line);border-radius:99px;background:var(--surface);color:var(--ink);font:500 13px/1.4 var(--sans);cursor:pointer}"
  ".dtoc button:hover{border-color:var(--accent)}.dtoc button.on{background:var(--accent);border-color:var(--accent);color:var(--accent-ink)}"
  ".sheet>*{scroll-margin-top:56px}html.m .sheet>*{scroll-margin-top:104px}"
  ".tinfo>summary{display:flex;flex-wrap:wrap;align-items:baseline;gap:6px 10px;cursor:pointer;list-style:none;padding:4px 0}.tinfo>summary::-webkit-details-marker{display:none}"
  ".tinfo>summary::after{content:'▸ 展开';font-size:12px;color:var(--accent)}.tinfo[open]>summary::after{content:'▾ 收起'}"
  ".tinfo-sub{font-size:12.5px;color:var(--muted)}.tinfo-body{display:grid;gap:8px;margin-top:6px}"
  ".kc-go{margin-left:6px;padding:2px 10px;border:1px solid var(--key-line);border-radius:99px;background:var(--surface);color:var(--key);font:600 12.5px/1.5 var(--sans);cursor:pointer}"
  ".mini.lv-v2.v2-fold>:not(.mini-h):not(.vary-q):not(.v2-open){display:none}.mini.lv-v2:not(.v2-fold)>.v2-open{display:none}"
  ".v2-open{justify-self:start;padding:6px 14px;border:1px solid var(--accent);border-radius:99px;background:var(--surface);color:var(--accent);font:600 13.5px/1.4 var(--sans);cursor:pointer}")
sub(".mini-evo[hidden]{display:none}", ".mini-evo[hidden]{display:none}" + css)
open('template.html', 'w', encoding='utf-8').write(t)
print('patched 版面')
