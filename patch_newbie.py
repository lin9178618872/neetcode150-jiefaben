"""v117 🌱 新手友好版 (vivid_newbie.js): 新手模式 switch (on by default) hiding the advanced parts, 📅 今天学什么 and
📘 怎么学 in one panel (header buttons; phone: the ☰ menu). Run after patch_kfseen."""
t = open('template.html', encoding='utf-8').read()

def sub(a, b, n=1):
    global t
    assert t.count(a) == n, (t.count(a), a[:80])
    t = t.replace(a, b)

sub("/* ---------- 🍼 宝宝题：比热身小题还简单的一小步。", open('vivid_newbie.js', encoding='utf-8').read() + "/* ---------- 🍼 宝宝题：比热身小题还简单的一小步。")
sub('      <label class="switch" for="recall"><input type="checkbox" id="recall"> 先遮住代码</label>\n',
    '      <button type="button" class="bs-link nb-btn" id="nbTodayBtn" title="今天该复习哪几题、学哪几道新题">📅 今天学什么 <b class="nb-n" id="nbTodayN" hidden>0</b></button>\n'
    '      <button type="button" class="bs-link nb-btn" id="nbHowBtn" title="新手怎么用这个网站学">📘 怎么学</button>\n'
    '      <label class="switch nb-sw" for="nbSw" title="只留主线：题意 → 口诀 → 宝宝题 → 热身小题 → 原题 → 打分；进阶内容先藏起来"><input type="checkbox" id="nbSw" checked> 🌱 新手模式</label>\n'
    '      <label class="switch" for="recall"><input type="checkbox" id="recall"> 先遮住代码</label>\n')
# 🔀 一题多变 stands aside while 新手模式 is on
sub("varyHTML(p) +\nnextHTML(p) +\n", "nbLaterHTML(p) +\nvaryHTML(p) +\nnextHTML(p) +\n")
# section chips skip what is hidden
sub("MOB_SECS.filter(x => document.querySelector(x[1]))", "MOB_SECS.filter(x => { const el = document.querySelector(x[1]); return el && el.getClientRects().length; })", 2)
sub("function renderProgress(){\n", "function renderProgress(){\n  setTimeout(() => { if (typeof nbBadge === 'function') nbBadge(); }, 0);\n")
# phone: the ☰ menu
sub("    (recall ? '<label class=\"mm-row\"><input type=\"checkbox\" data-mm=\"recall\"",
    "    '<button type=\"button\" class=\"mm-row\" data-mm=\"today\">📅 今天学什么</button>' +\n"
    "    '<button type=\"button\" class=\"mm-row\" data-mm=\"how\">📘 怎么学</button>' +\n"
    "    '<label class=\"mm-row\"><input type=\"checkbox\" data-mm=\"newbie\"' + (NBM.on ? ' checked' : '') + '> 🌱 新手模式</label>' +\n"
    "    (recall ? '<label class=\"mm-row\"><input type=\"checkbox\" data-mm=\"recall\"")
sub("    else if (k.dataset.mm === 'desk') mobSet(false, true);\n",
    "    else if (k.dataset.mm === 'desk') mobSet(false, true);\n"
    "    else if (k.dataset.mm === 'today' || k.dataset.mm === 'how') { mobMenu(false); nbOpen(k.dataset.mm); }\n")
sub("    if (e.target.dataset.mm !== 'recall') return;\n",
    "    if (e.target.dataset.mm === 'newbie') { nbSet(e.target.checked); return; }\n    if (e.target.dataset.mm !== 'recall') return;\n")
css = (
  # what 新手模式 hides
  "html.nbm #fFreq,html.nbm .mini-en,html.nbm [data-mini=\"b2m\"],html.nbm [data-mini=\"m2s\"],html.nbm .kp-old,html.nbm #skelBtn,html.nbm #hideExBtn,html.nbm #keyBtn,"
  "html.nbm .keyc-cat,html.nbm #detail .vary,html.nbm .ms[data-go=\"v2\"],html.nbm .ms[data-go=\"vary\"],html.nbm .ms-arr:has(+ .ms[data-go=\"v2\"]),"
  "html.nbm .ms-arr:has(+ .ms[data-go=\"vary\"]),html.nbm #detail .next,html.nbm #detail .keys{display:none!important}"
  ".nb-later{display:none}html.nbm .nb-later{display:flex;flex-wrap:wrap;align-items:center;gap:6px 12px;padding:12px 16px;border:1px dashed var(--line);border-radius:12px;background:var(--surface);font-size:13.5px;color:var(--muted)}"
  ".nb-later b{flex:1 1 100%;color:var(--ink);font-size:14px}.nb-later span{flex:1 1 260px;min-width:0}"
  ".nb-off{padding:4px 12px;border:1px solid var(--accent);border-radius:99px;background:var(--surface);color:var(--accent);font:600 13px/1.4 var(--sans);cursor:pointer}"
  "button.nb-btn{cursor:pointer;font-family:var(--sans)}.nb-n{min-width:18px;padding:0 5px;border-radius:99px;background:var(--forgot);color:#fff;font:700 11px/1.6 var(--sans);text-align:center}.nb-n[hidden]{display:none}"
  # the panel
  ".nbp-back{position:fixed;inset:0;z-index:60;display:grid;place-items:center;padding:16px;background:color-mix(in srgb,var(--ink) 35%,transparent)}.nbp-back[hidden]{display:none}"
  ".nbp{display:flex;flex-direction:column;width:min(640px,100%);max-height:min(86vh,860px);border:1px solid var(--line);border-radius:16px;background:var(--bg);box-shadow:0 18px 50px rgba(0,0,0,.25);overflow:hidden}"
  ".nbp-h{display:flex;align-items:center;gap:8px;padding:10px 12px;border-bottom:1px solid var(--line);background:var(--surface)}"
  ".nbp-tabs{display:flex;gap:6px;flex:1;min-width:0;flex-wrap:wrap}.nbp-tabs button{padding:6px 14px;border:1px solid var(--line);border-radius:99px;background:var(--surface);color:var(--ink);font:600 14px/1.4 var(--sans);cursor:pointer}"
  ".nbp-tabs button[aria-selected=\"true\"]{background:var(--accent);border-color:var(--accent);color:var(--accent-ink)}"
  ".nbp-x{width:34px;height:34px;border:0;border-radius:8px;background:transparent;color:var(--muted);font-size:16px;cursor:pointer}.nbp-x:hover{background:var(--surface-2)}"
  ".nbp-body{display:grid;gap:14px;padding:14px 16px 16px;overflow-y:auto}"
  ".nbp-sum{display:flex;flex-wrap:wrap;align-items:baseline;gap:4px 12px}.nbp-sum b{font:700 17px/1.4 var(--sans);color:var(--ink)}.nbp-sum span{font-size:13px;color:var(--muted)}"
  ".nbp-sec{display:grid;gap:8px}.nbp-sec h4{margin:0;font:700 14.5px/1.4 var(--sans);color:var(--ink)}"
  ".nbp-list{display:grid;gap:6px;margin:0;padding:0;list-style:none}"
  ".nbp-q{display:flex;flex-wrap:wrap;align-items:baseline;gap:2px 10px;padding:8px 12px;border:1px solid var(--line);border-radius:10px;background:var(--surface);color:var(--ink);text-decoration:none}"
  ".nbp-q:hover{border-color:var(--accent)}.nbp-n{font-weight:600}.nbp-cn{font-size:13px;color:var(--muted)}.nbp-note{flex:1 1 100%;display:flex;flex-wrap:wrap;align-items:baseline;gap:6px;font-size:12px;color:var(--faint)}"
  ".nbp .st{font-style:normal;font-weight:700;font-size:12px}.nbp .st.forgot{color:var(--forgot)}.nbp .st.fuzzy{color:var(--fuzzy)}.nbp .st.got{color:var(--got)}"
  ".nbp-tip,.nbp-rule,.nbp-more{margin:0;font-size:12.5px;line-height:1.7;color:var(--muted)}.nbp-empty{margin:0;padding:10px 12px;border-radius:10px;background:var(--surface);font-size:13.5px;color:var(--muted)}"
  ".nbp-steps,.nbp-plain{display:grid;gap:8px;margin:0;padding:0;list-style:none}"
  ".nbp-steps li{display:grid;gap:2px;padding:8px 12px;border-radius:10px;background:var(--surface);border:1px solid var(--line)}.nbp-steps b{font-size:14px;color:var(--ink)}.nbp-steps span{font-size:13.5px;line-height:1.7;color:var(--muted)}"
  ".nbp-plain li{position:relative;padding-left:16px;font-size:13.5px;line-height:1.7;color:var(--ink)}.nbp-plain li::before{content:'•';position:absolute;left:2px;color:var(--accent)}"
  ".nbp-sw{display:flex;align-items:center;gap:8px;padding:10px 16px;border-top:1px solid var(--line);background:var(--surface);font-size:13px;color:var(--ink);cursor:pointer}"
  "@media (max-width:640px){.nbp-back{padding:8px;align-items:end}.nbp{max-height:92vh}}")
sub(".kf-1st{color:var(--key)}", ".kf-1st{color:var(--key)}" + css)
open('template.html', 'w', encoding='utf-8').write(t)
print('patched 🌱 新手友好版')
