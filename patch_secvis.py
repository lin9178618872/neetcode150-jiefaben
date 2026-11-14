"""v182 👁 显示设置 (the user: 「帮我设置一个全局的按钮，能够把默认某个功能显示或者隐藏」). A top-bar button (and a row in the phone
menu) opens a panel listing every block of a problem page — ⭐ 口诀, ① 宝宝题, ② 宝宝题 2, ③ 过渡题, ④ 热身小题, 🧗 进阶小题, 📖 题意,
📄 原题题目, 🤔 原因, 💻 我的解法, 🏆 最优解, 🧭 方向, 📝 总结, 🧠 导图, 🔀 一题多变, ➡️ 接着刷, 💬 问 Claude, ✅ 打分, ✏️ 笔记, ⌨️ 快捷键 —
each 「显示 / 隐藏」 by default, remembered in ls 'secVis' {key: 'show'|'hide'}. A block hidden by default leaves a slim row
「显示 …」 where it was; that row, the ladder buttons ①②③④ and the 「显示」 rows open it for the problem in front of you only, and
the next problem starts with the defaults again (like v174's 🧩 热身小题). ④ 热身小题 and 🔀 一题多变 keep their own switches
(HIDE.mini / HIDE.vary + their hide-bar rows); the panel sets their defaults: ls secVis.mini (v174 default hidden) and ls
'hideVary'. Runs after patch_minihide, before patch_fontsize (so its px sizes get scaled)."""
t = open('template.html', encoding='utf-8').read()

def sub(a, b, n=1):
    global t
    assert t.count(a) == n, (t.count(a), a[:90])
    t = t.replace(a, b)

# [key, name, selector of the block (a child of #detail .sheet), CSS selector of what is hidden (default = selector)]
SECS = [
    ('keyfirst', '⭐ 这题的口诀', '.keyfirst', None),
    ('baby', '① 🍼 宝宝题', '.mini.lv-baby', None),
    ('bb2', '② 🍼 宝宝题 2', '.mini.lv-bb2', None),
    ('brg', '③ 🌉 过渡题', '.mini.lv-brg', None),
    ('mini', '④ 🧩 热身小题', None, None),
    ('skip', '💡 热身小题要不要做（提示）', '.skip-hint', None),
    ('mid', '🧗 进阶小题', '.mini.lv-mid', None),
    ('tiyi', '📖 题目在说什么', '.tiyi', None),
    ('ostmt', '📄 原题题目', '.ostmt', None),
    ('whyc', '🤔 代码为什么这样写', '.whyc', None),
    ('sols', '💻 我的解法', '.sols', None),
    ('best', '🏆 最优解', '.best', None),
    ('dirs', '🧭 这题会往哪几个方向变', '.dirs', None),
    ('sum', '📝 解题总结', '.sum-box', None),
    ('mmap', '🧠 思维导图', '.mmap', None),
    ('vary', '🔀 一题多变 / 🏢 面试追问', None, None),
    ('next', '➡️ 做完这题，接着刷', '.next', None),
    ('ask', '💬 问 Claude', '.ask-open', ':is(.ask-open,.ask)'),
    ('rate', '✅ 这题掌握得怎么样（打分）', '.rate', None),
    ('notes', '✏️ 我的思路笔记', '.notes', None),
    ('keys', '⌨️ 快捷键', '.keys', None),
]
import json
js_secs = json.dumps([[k, n, s] for k, n, s, _ in SECS], ensure_ascii=False)
css_rules = ''.join('html.sv-h-%s #detail .sheet>%s{display:none!important}html.sv-h-%s #detail .sheet>.sv-ph[data-k="%s"]{display:flex}' % (k, c or s, k, k)
                    for k, n, s, c in SECS if s)

CSS = """/* ---------- v182 👁 显示设置 ---------- */
.sv-ph{display:none;flex-wrap:wrap;align-items:center;gap:6px 12px;padding:8px 14px;border:1px dashed var(--line);border-radius:12px;background:var(--surface)}
.sv-ph-b{padding:5px 14px;border:1px solid var(--accent);border-radius:99px;background:var(--surface);color:var(--accent);font:600 13.5px/1.4 var(--sans);cursor:pointer}
.sv-ph-b:hover{background:var(--accent);color:var(--accent-ink)}
.sv-ph-n{font-size:12px;color:var(--faint)}
""" + css_rules + """
.sv-list{display:grid;gap:6px;margin:0;padding:0;list-style:none}
.sv-row{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:6px 12px;padding:8px 12px;border:1px solid var(--line);border-radius:10px;background:var(--surface)}
.sv-row.off{background:var(--surface-2)}
.sv-name{flex:1 1 200px;min-width:0;font:600 14px/1.5 var(--sans);color:var(--ink)}
.sv-row.off .sv-name{color:var(--muted)}
.sv-seg{display:inline-flex;border:1px solid var(--line);border-radius:99px;overflow:hidden}
.sv-seg button{padding:4px 14px;border:0;background:var(--surface);color:var(--muted);font:600 13px/1.4 var(--sans);cursor:pointer}
.sv-seg button+button{border-left:1px solid var(--line)}
.sv-seg button[aria-pressed="true"]{background:var(--accent);color:var(--accent-ink)}
.sv-seg button[data-v="hide"][aria-pressed="true"]{background:var(--muted);color:var(--surface)}
.sv-tip{margin:0;font-size:12.5px;line-height:1.7;color:var(--muted)}
.sv-foot{display:flex;flex-wrap:wrap;gap:8px;padding:10px 16px;border-top:1px solid var(--line);background:var(--surface)}
.sv-foot button{padding:6px 14px;border:1px solid var(--line);border-radius:99px;background:var(--surface);color:var(--ink);font:600 13px/1.4 var(--sans);cursor:pointer}
.sv-foot button:hover{border-color:var(--accent);color:var(--accent)}
.sv-h{flex:1;min-width:0;font:700 16px/1.4 var(--sans);color:var(--ink)}
"""
sub('/* ---------- 入门基础 ---------- */\n.bs{display:none;', CSS + '/* ---------- 入门基础 ---------- */\n.bs{display:none;')

# the button: top bar (next to 🧠 逻辑清单) and the phone menu
sub('<a class="bs-link lg-link" href="#/logic" id="lgLink"',
    '<button type="button" class="bs-link nb-btn" id="svBtn" title="选每一块默认显示还是隐藏">👁 显示设置</button>\n      <a class="bs-link lg-link" href="#/logic" id="lgLink"')
sub("    '<a class=\"mm-row\" href=\"#/logic\">🧠 逻辑清单</a>' +",
    "    '<a class=\"mm-row\" href=\"#/logic\">🧠 逻辑清单</a>' +\n    '<button type=\"button\" class=\"mm-row sv-open\">👁 显示设置</button>' +")

JS = r"""/* ---------- 👁 v182 显示设置 (patch_secvis.py): every block of a problem page shown or hidden by default ---------- */
const SV_SECS = __SECS__;
const SV = {def: Object.assign({}, (ls.get('secVis', {}) || {})), open: new Set()};
function svHid(k){
  if (k === 'mini') return SV.def.mini !== 'show';                 // v174: hidden unless the panel says show
  if (k === 'vary') { try { return HIDE.vary; } catch (e) { return ls.get('hideVary', true) !== false; } }
  return SV.def[k] === 'hide';
}
function svEl(sh, sel){ for (const c of sh.children) if (c.matches(sel)) return c; return null; }
function svPlace(){
  const sh = document.querySelector('#detail .sheet');
  if (!sh) return;
  for (const [k, name, sel] of SV_SECS) {
    if (!sel) continue;
    const el = svEl(sh, sel), ph = sh.querySelector(':scope>.sv-ph[data-k="' + k + '"]');
    if (!el || !svHid(k)) { if (ph) ph.remove(); continue; }
    if (ph && ph.nextElementSibling === el) continue;
    if (ph) ph.remove();
    el.insertAdjacentHTML('beforebegin', '<div class="sv-ph" data-k="' + k + '"><button type="button" class="sv-ph-b" data-k="' + k + '">显示 ' + esc(name) + '</button>' +
      '<span class="sv-ph-n">默认隐藏 · 点一下只在这一题展开 · 改默认：顶部「👁 显示设置」</span></div>');
  }
}
function svApply(){
  const r = document.documentElement;
  for (const [k, , sel] of SV_SECS) if (sel) r.classList.toggle('sv-h-' + k, svHid(k) && !SV.open.has(k));
  svPlace();
}
function svOpen(k){
  if (k === 'mini' || k === 'vary') return false;
  if (!SV_SECS.some(x => x[0] === k && x[2]) || !svHid(k) || SV.open.has(k)) return false;
  SV.open.add(k); svApply(); if (typeof dtocFill === 'function') dtocFill();
  return true;
}
function svSet(k, v){
  if (k === 'mini') { SV.def.mini = v; HIDE.mini = v === 'hide'; }
  else if (k === 'vary') { HIDE.vary = v === 'hide'; ls.set('hideVary', HIDE.vary); }
  else { SV.def[k] = v; SV.open.delete(k); }
  ls.set('secVis', SV.def);
  hideApply(); svApply(); if (typeof dtocFill === 'function') dtocFill();
}
function svPanelHTML(){
  const rows = SV_SECS.map(([k, name]) => { const h = svHid(k);
    return '<li class="sv-row' + (h ? ' off' : '') + '"><span class="sv-name">' + esc(name) + '</span><span class="sv-seg" role="group" aria-label="' + esc(name) + '">' +
      '<button type="button" data-k="' + k + '" data-v="show" aria-pressed="' + String(!h) + '">显示</button>' +
      '<button type="button" data-k="' + k + '" data-v="hide" aria-pressed="' + String(h) + '">隐藏</button></span></li>'; }).join('');
  return '<p class="sv-tip">每一块选「显示」或「隐藏」，以后打开每道题都照这样。隐藏的那一块会留一行「显示 …」按钮，点一下只在这一题展开，换下一题又按这里的设置。' +
    '（🌱 新手模式开着时，一题多变、接着刷、快捷键本来就先藏起来。）</p><ul class="sv-list">' + rows + '</ul>';
}
function svPanel(on){
  let bk = document.getElementById('svPanel');
  if (!bk) {
    document.body.insertAdjacentHTML('beforeend', '<div class="nbp-back" id="svPanel" hidden><div class="nbp" role="dialog" aria-modal="true" aria-label="显示设置">' +
      '<div class="nbp-h"><span class="sv-h">👁 显示设置</span><button type="button" class="nbp-x" id="svX" aria-label="关闭">✕</button></div>' +
      '<div class="nbp-body" id="svBody"></div>' +
      '<div class="sv-foot"><button type="button" id="svAll">全部显示</button><button type="button" id="svReset">恢复原来的样子</button><button type="button" id="svDone">好了</button></div></div></div>');
    bk = document.getElementById('svPanel');
  }
  if (on) document.getElementById('svBody').innerHTML = svPanelHTML();
  bk.hidden = !on;
}
if (typeof document !== 'undefined') {
  document.addEventListener('click', e => {
    const t = e.target;
    if (!t.closest) return;
    if (t.closest('#svBtn, .sv-open')) { if (typeof mobMenu === 'function' && t.closest('.sv-open')) mobMenu(false); svPanel(true); return; }
    const seg = t.closest('#svPanel .sv-seg button');
    if (seg) { svSet(seg.dataset.k, seg.dataset.v); document.getElementById('svBody').innerHTML = svPanelHTML(); return; }
    if (t.closest('#svAll')) { SV_SECS.forEach(x => { if (x[0] !== 'mini' && x[0] !== 'vary') SV.def[x[0]] = 'show'; }); svSet('mini', 'show'); svSet('vary', 'show'); svPanel(true); return; }
    if (t.closest('#svReset')) { SV.def = {}; svSet('mini', 'hide'); svSet('vary', 'hide'); svPanel(true); return; }
    if (t.closest('#svX, #svDone') || t.id === 'svPanel') { svPanel(false); return; }
    const ph = t.closest('.sv-ph-b');
    if (ph) { const k = ph.dataset.k; svOpen(k); const x = SV_SECS.find(s => s[0] === k), sh = document.querySelector('#detail .sheet'), el = x && sh && svEl(sh, x[2]); if (el) el.scrollIntoView({block: 'start'}); }
  });
  // the ladder ①②③ and 🧗 open a block hidden by default before ladderGo scrolls to it
  document.addEventListener('click', e => { const b = e.target.closest && e.target.closest('.mini-steps button.ms'); if (b) svOpen(b.dataset.go); }, true);
  document.addEventListener('keydown', e => { if (e.key === 'Escape') { const p = document.getElementById('svPanel'); if (p && !p.hidden) svPanel(false); } });
  // the page redraws its blocks often (and late, when a problem's details arrive): keep the 「显示 …」 rows in place
  let svQ = 0;
  const svObs = new MutationObserver(() => { if (!svQ) svQ = requestAnimationFrame(() => { svQ = 0; svPlace(); }); });
  const svDet = document.getElementById('detail');
  if (svDet) svObs.observe(svDet, {childList: true, subtree: true});
}
""".replace('__SECS__', js_secs)
sub("const HIDE = {mini: true, vary:", JS + "const HIDE = {mini: svHid('mini'), vary:")
# hideApply also draws the blocks; a new problem starts with the defaults again
sub("  document.querySelectorAll('.hide-note').forEach(n => { n.hidden = !HIDE[n.dataset.hide]; });\n}",
    "  document.querySelectorAll('.hide-note').forEach(n => { n.hidden = !HIDE[n.dataset.hide]; });\n  svApply();\n}")
sub("if (id !== S.cur) { HIDE.mini = true; hideApply();",
    "if (id !== S.cur) { HIDE.mini = svHid('mini'); SV.open.clear(); hideApply();")
open('template.html', 'w', encoding='utf-8').write(t)
print('patch_secvis: 👁 显示设置 for %d blocks' % len(SECS))
