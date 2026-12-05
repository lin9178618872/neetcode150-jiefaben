"""v198 ▶ 运行动画「简单版 / 详细版」 (the user: 「你把前三个主题的原题的动画设置多一个简单解析版吧，太长的动画解析我不习惯看」,
chose 每行一句短白话). On nc / carl / ext originals the run animation's 「▶ 马上要跑」 text (and 边播边读) uses one short 白话 per line
(tiyi/lineshort → zt/lshort.js window.NC_LSHORT, keyed by the stripped line code) instead of the line's long note; with 「显示说明」
on, the simple version leaves out 「为什么这行关键」 and shows at most 2 lines of 「刚刚发生了什么」. Two buttons 「简单 | 详细」 in the
animation bar (only where there is data), ls 'animSimple' (default simple). Runs before patch_fontsize."""
t = open('template.html', encoding='utf-8').read()

def sub(a, b, n=1):
    global t
    assert t.count(a) == n, (t.count(a), a[:90])
    t = t.replace(a, b)

sub("/* ---------- 入门基础 ---------- */\n.bs{display:none;",
    """/* ---------- v198 运行动画 简单 | 详细 ---------- */
.an-seg{display:inline-flex;border:1px solid var(--line);border-radius:8px;overflow:hidden}
.an-seg button{border:0!important;border-radius:0!important;margin:0!important;background:var(--surface);color:var(--muted);padding:2px 10px;font:600 12.5px/1.6 var(--sans);cursor:pointer}
.an-seg button+button{border-left:1px solid var(--line)!important}
.an-seg button[aria-pressed="true"]{background:var(--accent);color:var(--surface)}
/* ---------- 入门基础 ---------- */
.bs{display:none;""")

JS = r"""/* ---------- v198 ▶ 运行动画「简单版」 (patch_animshort.py) ---------- */
function animSimple(){
  if (ANIM.simple === undefined) ANIM.simple = ls.get('animSimple', true) !== false;
  return ANIM.simple;
}
/** the short 白话 of line n of sol on the current problem, or '' */
function animShort(sol, n){
  try {
    const p = curP(), d = window.NC_LSHORT && p && NC_LSHORT[p.id];
    if (!d || !n) return '';
    return noteShortIn(d, String((sol.c || '').split('\n')[n - 1] || '').trim(), n - 1);
  } catch (e) { return ''; }
}
/** v198b the ③ 过渡题 card's 答案动画: its own short lines (tiyi/lineshort_brg → zt/lshortb.js window.NC_LSHORT_B) */
/* v200: ① 宝宝题 / ② 宝宝题 2 too (zt/lshortc.js window.NC_LSHORT_C = {baby: {id: …}, bb2: {id: …}}) */
function animShortMap(p){
  if (!p) return null;
  if (MA.lv === 'brg') return window.NC_LSHORT_B && NC_LSHORT_B[p.id];
  if (MA.lv === 'baby' || MA.lv === 'bb2') return window.NC_LSHORT_C && NC_LSHORT_C[MA.lv] && NC_LSHORT_C[MA.lv][p.id];
  return null;
}
function animShortB(m, n){
  try {
    const p = curP(), d = animShortMap(p);
    if (!d || !n) return '';
    return noteShortIn(d, String((m.code || '').split('\n')[n - 1] || '').trim(), n - 1);
  } catch (e) { return ''; }
}
function animHasShortB(){ try { return !!animShortMap(curP()); } catch (e) { return false; } }
/* v201: on nc / carl / ext the yellow 「▶ 马上要跑」 box is not shown at all (user: 「前面三个主题你帮我隐藏马上要跑」 → 整个黄框);
   the code line keeps its yellow highlight, the variables still change. The card animations then have nothing for 简单 | 详细 to switch. */
function animNoNext(){ try { const p = curP(); return !!p && (p.src === 'nc' || p.src === 'carl' || p.src === 'ext'); } catch (e) { return false; } }
/* v202 每一步只讲一行 (user: 「为什么不写这一步做了什么的」 → 「好，就按照你的改」): on nc / carl / ext the 原题 运行动画 lights
   the line that JUST ran (its effects are what the variables show), the 显示说明 box says 「这一步 · 第 N 行」 + 「这一行做了什么」;
   step 1 is 「一开始」, the last step adds 「接着第 N 行 return，交出答案」. Design problems (steps with op) keep the old way. */
function animRanMode(){ try { return animNoNext() && ANIM.tr && !ANIM.tr.steps.some(x => x.op); } catch (e) { return false; } }
function animHlLine(i){
  const steps = ANIM.tr.steps;
  if (!animRanMode()) return (steps[i] || {}).l || 0;
  return i > 0 ? ((steps[i - 1] || {}).l || 0) : 0;
}
function animRanCard(sol, codeLines, i, prevL, st, did, last, tr, hasRet){
  const short = animSimple() && animHasShort();
  const tail = last && !tr.trunc ? '<div><span class="flow info">↩️ 接着第 ' + st.l + ' 行' + (hasRet ? '：<code>return</code> 交出答案 <i>' + esc(shortVal(tr.ret)) + '</i>' : '，代码跑完了') + '</span></div>' : '';
  if (!(i > 0 && prevL > 0)) return '<div class="step-line"><span class="ln">一开始</span></div>' +
    '<div class="step-chg"><span class="lbl">例子的数据放进了这些名字</span>' + did.map(x => '<div>' + x + '</div>').join('') + tail + '</div>';
  const lineTxt = (codeLines[prevL - 1] || '').replace(/^\s+/, ''), kk = keyMap(sol).get(prevL);
  const sh = short ? animShort(sol, prevL) : '', ex = !short && Array.isArray(sol.ex) ? (sol.ex[prevL - 1] || '') : '';
  return '<div class="step-line"><span class="ln">这一步 · 第 ' + prevL + ' 行</span>' + (kk ? keyBadge(kk) : '') + '<pre><code>' + hlLine(lineTxt, sol.l) + '</code></pre></div>' +
    (sh || ex ? '<div class="step-ex">' + fmtEx(sh || ex) + '</div>' : '') +
    (kk && !short ? '<div class="step-key"><b>★ 为什么这行关键：</b>' + fmtEx(kk.why) + '</div>' : '') +
    '<div class="step-chg"><span class="lbl">这一行做了什么</span>' +
      (did.length ? did.slice(0, short ? 2 : 999).map(x => '<div>' + x + '</div>').join('') : '<div>没有改动任何东西（只是判断或跳转）</div>') + tail + '</div>';
}
function animHasShort(){ try { const p = curP(); return !!(window.NC_LSHORT && p && NC_LSHORT[p.id]); } catch (e) { return false; } }
function animSegHTML(card){
  if (card ? !animHasShortB() : !animHasShort()) return '';
  const s = animSimple();
  return '<span class="an-seg" title="简单：每一步一句短白话；详细：每一步完整的讲解"><button type="button" class="an-sv" data-v="1" aria-pressed="' + s + '">简单</button>' +
    '<button type="button" class="an-sv" data-v="0" aria-pressed="' + !s + '">详细</button></span>';
}
if (typeof document !== 'undefined') document.addEventListener('click', e => {
  const b = e.target.closest && e.target.closest('.an-sv');
  if (!b) return;
  ANIM.simple = b.dataset.v === '1'; ls.set('animSimple', ANIM.simple);
  document.querySelectorAll('.an-sv').forEach(x => x.setAttribute('aria-pressed', String((x.dataset.v === '1') === ANIM.simple)));
  if (b.closest('#maBox')) { if (typeof maRender === 'function') maRender(); }
  else if (typeof renderAnim === 'function') renderAnim();
});
"""
sub("/* ---------- 🔎 v196 讲解里的灰色字点一下就解析 (patch_chipex.py) ---------- */", JS + "/* ---------- 🔎 v196 讲解里的灰色字点一下就解析 (patch_chipex.py) ---------- */")
# the line about to run: the short one in the simple version
sub("const exs = Array.isArray(sol.ex) && sol.ex.some(Boolean) ? sol.ex : null, lex = exs && st.l > 0 ? (exs[st.l - 1] || '') : '';",
    "const exs = Array.isArray(sol.ex) && sol.ex.some(Boolean) ? sol.ex : null, lex0 = exs && st.l > 0 ? (exs[st.l - 1] || '') : '';\n"
    "  const lex = (lex0 && animSimple() && animShort(sol, st.l)) || lex0;")
sub("    const changeTxt = stepNotes(flow, changed, prevState, state, ctx, false, frame);\n",
    "    const changeTxt = stepNotes(flow, changed, prevState, state, ctx, false, frame).slice(0, animSimple() && animHasShort() ? 2 : 999);\n")
sub("      (kk ? '<div class=\"step-key\"><b>★ 为什么这行关键：</b>' + fmtEx(kk.why) + '</div>' : '') +",
    "      (kk && !(animSimple() && animHasShort()) ? '<div class=\"step-key\"><b>★ 为什么这行关键：</b>' + fmtEx(kk.why) + '</div>' : '') +")
# the two buttons, before 显示说明
sub("        '<button type=\"button\" id=\"anCard\" aria-pressed=\"' + !!ANIM.card + '\"",
    "        animSegHTML() +\n        '<button type=\"button\" id=\"anCard\" aria-pressed=\"' + !!ANIM.card + '\"")
# the 过渡题 card's 答案动画 (maPic / the ma bar)
sub("  const ex = !end && st.l > 0 && m.ex ? (m.ex[st.l - 1] || '') : '';\n",
    "  const ex0 = !end && st.l > 0 && m.ex ? (m.ex[st.l - 1] || '') : '';\n  const ex = (ex0 && animSimple() && animShortB(m, st.l)) || ex0;\n")
sub("      '<label class=\"ta-opt\">速度 <select id=\"maRate\">' + rates + '</select></label>' +\n",
    "      '<label class=\"ta-opt\">速度 <select id=\"maRate\">' + rates + '</select></label>' + animSegHTML(true) +\n")
sub("  const next = !exs ? '' : '<span class=\"lbl\">'", "  const next = !exs || animNoNext() ? '' : '<span class=\"lbl\">'")
sub("  const next = m.ex ? '<div class=\"ma-next\">", "  const next = m.ex && !animNoNext() ? '<div class=\"ma-next\">")
sub("animSegHTML(true)", "(animNoNext() ? '' : animSegHTML(true))")
# v202: light the line that just ran
sub("""  if (st.l > 0) {
    const row = document.querySelector('#codeBody .xl-row[data-line="' + st.l + '"]');
    if (row) {
      row.classList.add('playing');
      if (S.hideEx) revealEx(st.l, false);
      followRow(row);
    }
  }
  moveCursor(st.l > 0 ? document.querySelector('#codeBody .xl-row[data-line="' + st.l + '"]') : null, animDur(ANIM.rate) * 0.8);""",
"""  const hl = animHlLine(i);
  if (hl > 0) {
    const row = document.querySelector('#codeBody .xl-row[data-line="' + hl + '"]');
    if (row) {
      row.classList.add('playing');
      if (S.hideEx) revealEx(hl, false);
      followRow(row);
    }
  }
  moveCursor(hl > 0 ? document.querySelector('#codeBody .xl-row[data-line="' + hl + '"]') : null, animDur(ANIM.rate) * 0.8);""")
sub("  const say = maPlain((lex && maFirstRun(tr, i) ?",
    "  const say = animRanMode() ? maPlain((i > 0 && prevL > 0 ? '第 ' + prevL + ' 行：' + fmtEx((animSimple() && animShort(sol, prevL)) || (exs && exs[prevL - 1]) || '') + '。' : head + '：') + did.join(' ')) : maPlain((lex && maFirstRun(tr, i) ?")
sub("  let card = '';\n  if (ANIM.card && st.l > 0) {",
    "  let card = '';\n  if (ANIM.card && animRanMode()) card = animRanCard(sol, codeLines, i, prevL, st, did, i >= steps.length - 1, tr, showRet);\n  else if (ANIM.card && st.l > 0) {")
open('template.html', 'w', encoding='utf-8').write(t)
print('patch_animshort: 运行动画 简单 | 详细')
