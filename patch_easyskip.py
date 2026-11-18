"""v192 🍃 简单题先收起台阶卡 (the user: 「你帮我把前面三个主题简单题全部默认隐藏宝宝题，过渡题，热身小题跟进阶小题隐藏吧」).
On every Easy problem of NeetCode 150 / 代码随想录 / 接着刷 (p.src nc / carl / ext, p.diff Easy) the ① 🍼 宝宝题, ② 宝宝题 2,
③ 🌉 过渡题, 💡 热身小题要不要做, ④ 🧩 热身小题 (+ its 「显示」 bar) and 🧗 进阶小题 start hidden, and ONE row stands where they were:
「🍃 简单题：…先收起来了，直接做下面的原题。 [卡住了？显示台阶卡]」 — opens them for this problem only (the 🧩 热身小题 then follows its
own default, hidden since v174), the next problem starts collapsed again. 👁 显示设置 gets a row 「🍃 简单题先收起台阶卡」 (ls secVis.easy,
default hidden = collapsed). The ⭐ 口诀 line says 「直接做下面的原题」 on these problems instead of 「先做下面的宝宝题」.
Runs after patch_secvis (uses SV / svHid / svPlace / svApply), before patch_fontsize."""
t = open('template.html', encoding='utf-8').read()

def sub(a, b, n=1):
    global t
    assert t.count(a) == n, (t.count(a), a[:90])
    t = t.replace(a, b)

EZ_SELS = "['.mini.lv-baby', '.mini.lv-bb2', '.mini.lv-brg', '.skip-hint', '.hide-bar.hb-mini', '.mini.lv-mini', '.mini.lv-mid']"

CSS = """/* ---------- v192 🍃 简单题先收起台阶卡 ---------- */
html.sv-h-easy #detail .sheet>:is(.mini.lv-baby,.mini.lv-bb2,.mini.lv-brg,.skip-hint,.hide-bar.hb-mini,.mini.lv-mini,.mini.lv-mid,.sv-ph[data-k="baby"],.sv-ph[data-k="bb2"],.sv-ph[data-k="brg"],.sv-ph[data-k="skip"],.sv-ph[data-k="mid"]){display:none!important}
html.sv-h-easy #detail .sheet>.sv-ph[data-k="easy"]{display:flex}
.sv-ez{border-style:solid;border-color:var(--accent);background:var(--accent-soft,var(--surface))}
.sv-ez-t{flex:1 1 260px;min-width:0;font:600 14px/1.6 var(--sans);color:var(--ink)}
"""
sub('/* ---------- 入门基础 ---------- */\n.bs{display:none;', CSS + '/* ---------- 入门基础 ---------- */\n.bs{display:none;')

JS = """/* ---------- 🍃 v192 简单题先收起台阶卡 (patch_easyskip.py) ---------- */
const SV_EZ = ['baby', 'bb2', 'brg', 'skip', 'mini', 'mid'], SV_EZ_SELS = __SELS__;
function svIsEasy(p){ return !!p && (p.src === 'nc' || p.src === 'carl' || p.src === 'ext') && p.diff === 'Easy'; }
function svEasyNow(){
  if (SV.def.easy === 'show' || SV.open.has('easy')) return false;
  return svIsEasy(byId.get(SV.pend || S.cur));
}
function svEasyPlace(){
  const sh = document.querySelector('#detail .sheet');
  document.documentElement.classList.toggle('sv-h-easy', svEasyNow());   // also when the page opened on S.cur without the 「new problem」 branch
  if (!sh) return;
  const ph = sh.querySelector(':scope>.sv-ph[data-k="easy"]');
  if (!svEasyNow()) { if (ph) ph.remove(); return; }
  let first = null;
  for (const s of SV_EZ_SELS) { first = svEl(sh, s); if (first) break; }
  if (!first) { if (ph) ph.remove(); return; }
  if (ph && ph.nextElementSibling === first) return;
  if (ph) ph.remove();
  const has = s => !!svEl(sh, s), names = [];
  if (has('.mini.lv-baby')) names.push('宝宝题');
  if (has('.mini.lv-bb2')) names.push('宝宝题 2');
  if (has('.mini.lv-brg')) names.push('过渡题');
  names.push('热身小题');
  if (has('.mini.lv-mid')) names.push('进阶小题');
  first.insertAdjacentHTML('beforebegin', '<div class="sv-ph sv-ez" data-k="easy"><span class="sv-ez-t">🍃 这是简单题：' + names.join('、') +
    '先收起来了，直接做下面的原题。</span><button type="button" class="sv-ph-b sv-ez-b" data-k="easy">卡住了？显示台阶卡</button>' +
    '<span class="sv-ph-n">点一下只在这一题展开 · 改默认：顶部「👁 显示设置」</span></div>');
}
if (typeof document !== 'undefined') {
  // capture: before patch_secvis's 「显示 …」 handler (which only knows blocks with a selector)
  document.addEventListener('click', e => {
    const b = e.target.closest && e.target.closest('.sv-ez-b');
    if (!b) return;
    e.stopPropagation();
    SV.open.add('easy'); HIDE.mini = svHid('mini'); hideApply();
    if (typeof dtocFill === 'function') dtocFill();
    const sh = document.querySelector('#detail .sheet');
    let el = null;
    for (const s of SV_EZ_SELS) { el = sh && svEl(sh, s); if (el && el.getClientRects().length) break; el = null; }
    if (el) el.scrollIntoView({block: 'start'});
  }, true);
  // place the row right after each redraw, before the next paint (patch_secvis's own rows wait for a frame)
  let svEzQ = false;
  const svEzDet = document.getElementById('detail');
  if (svEzDet) new MutationObserver(() => { if (!svEzQ) { svEzQ = true; queueMicrotask(() => { svEzQ = false; svEasyPlace(); }); } }).observe(svEzDet, {childList: true, subtree: true});
}
""".replace('__SELS__', EZ_SELS)

# the 👁 显示设置 panel: one more row on top
sub("const SV = {def: Object.assign({}, (ls.get('secVis', {}) || {})), open: new Set()};",
    "SV_SECS.unshift(['easy', '🍃 简单题先收起台阶卡（NeetCode / 随想录 / 接着刷的简单题：宝宝题～进阶小题先藏起来）', null]);\n"
    "const SV = {def: Object.assign({}, (ls.get('secVis', {}) || {})), open: new Set(), pend: null};\n" + JS)
sub("function svHid(k){\n",
    "function svHid(k){\n  if (k === 'easy') return SV.def.easy !== 'show';\n  if (SV_EZ.includes(k) && svEasyNow()) return true;\n")
sub("function svApply(){\n  const r = document.documentElement;\n",
    "function svApply(){\n  const r = document.documentElement;\n  r.classList.toggle('sv-h-easy', svEasyNow());\n")
# the one row goes in after the per-block rows are placed (svPlace runs from svApply and from the MutationObserver)
sub("function svPlace(){\n  const sh = document.querySelector('#detail .sheet');\n  if (!sh) return;\n",
    "function svPlace(){\n  const sh = document.querySelector('#detail .sheet');\n  if (!sh) return;\n  svEasyPlace();\n")
# changing the default in the panel (or 「全部显示」 / 「恢复」) re-decides the 🧩 热身小题 too
sub("  else { SV.def[k] = v; SV.open.delete(k); }\n  ls.set('secVis', SV.def);",
    "  else { SV.def[k] = v; SV.open.delete(k); if (k === 'easy') HIDE.mini = svHid('mini'); }\n  ls.set('secVis', SV.def);")
sub("if (k === 'mini') { SV.def.mini = v; HIDE.mini = v === 'hide'; }",
    "if (k === 'mini') { SV.def.mini = v; HIDE.mini = svHid('mini'); }")
# a new problem: decide with ITS id (S.cur is set later in the same line)
sub("if (id !== S.cur) { HIDE.mini = svHid('mini'); SV.open.clear(); hideApply();",
    "if (id !== S.cur) { SV.pend = id; SV.open.clear(); HIDE.mini = svHid('mini'); hideApply();")
sub("S.cur = id; S.sol = 0;", "S.cur = id; SV.pend = null; S.sol = 0;")

# ⭐ 口诀 line: on these problems point at the original, not the 宝宝题
EZ = "(typeof svKfEasy === 'function' && svKfEasy(p))"
sub("'<span class=\"kf-sub kf-1st\">第一次学：先自己做下面的宝宝题和热身小题，做完再点开对答案（'",
    "'<span class=\"kf-sub kf-1st\">' + (" + EZ + " ? '简单题：先直接做下面的原题，卡住了再打开台阶卡；做完再点开对答案（' : '第一次学：先自己做下面的宝宝题和热身小题，做完再点开对答案（')")
sub("' 行，用的招式前面都学过了 ✅，扫一眼就好，直接做下面的宝宝题'", "' 行，用的招式前面都学过了 ✅，扫一眼就好，' + (" + EZ + " ? '直接做下面的原题' : '直接做下面的宝宝题')")
sub("'，先看懂它们，再从下面的宝宝题一步一步做；每行的「🛠️ 用法和例子」点开看'",
    "(" + EZ + " ? '，先看懂它们，再直接做下面的原题；每行的「🛠️ 用法和例子」点开看' : '，先看懂它们，再从下面的宝宝题一步一步做；每行的「🛠️ 用法和例子」点开看')")
sub("function svIsEasy(p){", "function svKfEasy(p){ try { return SV.def.easy !== 'show' && svIsEasy(p); } catch (e) { return false; } }\nfunction svIsEasy(p){")

open('template.html', 'w', encoding='utf-8').write(t)
print('patch_easyskip: 🍃 简单题先收起台阶卡 (nc / carl / ext Easy)')
