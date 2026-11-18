"""v193 🍃 中等题先收起宝宝题和宝宝题 2 (the user agreed to 「中等题只藏 ① 宝宝题、② 宝宝题 2，过渡题、进阶小题留着，热身小题照旧」:
「好，照这样改中等题吧」). On every Medium problem of NeetCode 150 / 代码随想录 / 接着刷 (359) the ① 🍼 宝宝题 and ② 宝宝题 2 start
hidden behind ONE row 「🍃 这是中等题：宝宝题、宝宝题 2 先收起来了，从下面的 ③ 过渡题开始做。 [卡住了？显示宝宝题]」 — opens them for
this problem only; ③ 过渡题, 💡 热身小题要不要做, ④ 🧩 热身小题 (its own v174 default) and 🧗 进阶小题 are untouched. 👁 显示设置 gets a row
「🍃 中等题先收起宝宝题」 (ls secVis.med, default collapsed). The ⭐ 口诀 line points at the 过渡题 on these problems.
Same machinery as patch_easyskip (runs right after it, before patch_fontsize)."""
t = open('template.html', encoding='utf-8').read()

def sub(a, b, n=1):
    global t
    assert t.count(a) == n, (t.count(a), a[:90])
    t = t.replace(a, b)

CSS = """/* ---------- v193 🍃 中等题先收起宝宝题 ---------- */
html.sv-h-med #detail .sheet>:is(.mini.lv-baby,.mini.lv-bb2,.sv-ph[data-k="baby"],.sv-ph[data-k="bb2"]){display:none!important}
html.sv-h-med #detail .sheet>.sv-ph[data-k="med"]{display:flex}
"""
sub('/* ---------- 入门基础 ---------- */\n.bs{display:none;', CSS + '/* ---------- 入门基础 ---------- */\n.bs{display:none;')

JS = """/* ---------- 🍃 v193 中等题先收起宝宝题 (patch_medskip.py) ---------- */
const SV_MD = ['baby', 'bb2'], SV_MD_SELS = ['.mini.lv-baby', '.mini.lv-bb2'];
function svIsMed(p){ return !!p && (p.src === 'nc' || p.src === 'carl' || p.src === 'ext') && p.diff === 'Medium'; }
function svKfMed(p){ try { return SV.def.med !== 'show' && svIsMed(p); } catch (e) { return false; } }
function svMedNow(){
  if (SV.def.med === 'show' || SV.open.has('med')) return false;
  return svIsMed(byId.get(SV.pend || S.cur));
}
function svMedPlace(){
  const sh = document.querySelector('#detail .sheet');
  document.documentElement.classList.toggle('sv-h-med', svMedNow());
  if (!sh) return;
  const ph = sh.querySelector(':scope>.sv-ph[data-k="med"]');
  if (!svMedNow()) { if (ph) ph.remove(); return; }
  let first = null;
  for (const s of SV_MD_SELS) { first = svEl(sh, s); if (first) break; }
  if (!first) { if (ph) ph.remove(); return; }
  if (ph && ph.nextElementSibling === first) return;
  if (ph) ph.remove();
  const names = [];
  if (svEl(sh, '.mini.lv-baby')) names.push('宝宝题');
  if (svEl(sh, '.mini.lv-bb2')) names.push('宝宝题 2');
  const brg = !!svEl(sh, '.mini.lv-brg');
  first.insertAdjacentHTML('beforebegin', '<div class="sv-ph sv-ez" data-k="med"><span class="sv-ez-t">🍃 这是中等题：' + names.join('、') +
    ' 先收起来了，' + (brg ? '从下面的 ③ 过渡题开始做。' : '直接做下面的题。') + '</span><button type="button" class="sv-ph-b sv-md-b" data-k="med">卡住了？显示宝宝题</button>' +
    '<span class="sv-ph-n">点一下只在这一题展开 · 改默认：顶部「👁 显示设置」</span></div>');
}
if (typeof document !== 'undefined') {
  document.addEventListener('click', e => {
    const b = e.target.closest && e.target.closest('.sv-md-b');
    if (!b) return;
    e.stopPropagation();
    SV.open.add('med'); hideApply();
    if (typeof dtocFill === 'function') dtocFill();
    const sh = document.querySelector('#detail .sheet'), el = sh && svEl(sh, '.mini.lv-baby');
    if (el) el.scrollIntoView({block: 'start'});
  }, true);
}
"""
sub("SV_SECS.unshift(['easy', ", "SV_SECS.unshift(['med', '🍃 中等题先收起宝宝题（NeetCode / 随想录 / 接着刷的中等题：宝宝题、宝宝题 2 先藏起来，从过渡题开始）', null]);\nSV_SECS.unshift(['easy', ")
sub("/* ---------- 🍃 v192 简单题先收起台阶卡 (patch_easyskip.py) ---------- */", JS + "/* ---------- 🍃 v192 简单题先收起台阶卡 (patch_easyskip.py) ---------- */")
sub("  if (k === 'easy') return SV.def.easy !== 'show';\n",
    "  if (k === 'easy') return SV.def.easy !== 'show';\n  if (k === 'med') return SV.def.med !== 'show';\n  if (SV_MD.includes(k) && svMedNow()) return true;\n")
sub("  r.classList.toggle('sv-h-easy', svEasyNow());\n", "  r.classList.toggle('sv-h-easy', svEasyNow());\n  r.classList.toggle('sv-h-med', svMedNow());\n")
sub("  if (!sh) return;\n  svEasyPlace();\n", "  if (!sh) return;\n  svEasyPlace();\n  svMedPlace();\n")
sub("queueMicrotask(() => { svEzQ = false; svEasyPlace(); });", "queueMicrotask(() => { svEzQ = false; svEasyPlace(); svMedPlace(); });")

# ⭐ 口诀 line: on these problems start from the 过渡题
MD = "(typeof svKfMed === 'function' && svKfMed(p))"
sub("'简单题：先直接做下面的原题，卡住了再打开台阶卡；做完再点开对答案（' : '第一次学：",
    "'简单题：先直接做下面的原题，卡住了再打开台阶卡；做完再点开对答案（' : " + MD + " ? '中等题：从下面的 ③ 过渡题开始做，卡住了再打开宝宝题；做完再点开对答案（' : '第一次学：")
sub("'直接做下面的原题' : '直接做下面的宝宝题'", "'直接做下面的原题' : " + MD + " ? '直接做下面的过渡题' : '直接做下面的宝宝题'")
sub("'，先看懂它们，再直接做下面的原题；每行的「🛠️ 用法和例子」点开看' : '，先看懂它们，再从下面的宝宝题",
    "'，先看懂它们，再直接做下面的原题；每行的「🛠️ 用法和例子」点开看' : " + MD + " ? '，先看懂它们，再从下面的过渡题开始做；每行的「🛠️ 用法和例子」点开看' : '，先看懂它们，再从下面的宝宝题")

open('template.html', 'w', encoding='utf-8').write(t)
print('patch_medskip: 🍃 中等题先收起宝宝题 (nc / carl / ext Medium)')
