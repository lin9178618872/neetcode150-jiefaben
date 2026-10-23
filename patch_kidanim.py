"""v118 🧒 动画小学生版 (vivid_kidanim.js): every animation shows each variable's Chinese nickname (card.nick, from
tiyi/vnick via build.rb) and asks each if / while as a question with the real numbers. Run after patch_newbie."""
t = open('template.html', encoding='utf-8').read()

def sub(a, b, n=1):
    global t
    assert t.count(a) == n, (t.count(a), a[:80])
    t = t.replace(a, b)

sub("/* ---------- 🍼 宝宝题：比热身小题还简单的一小步。", open('vivid_kidanim.js', encoding='utf-8').read() + "/* ---------- 🍼 宝宝题：比热身小题还简单的一小步。")
# names, in sentences and on the boxes
sub("  const nm = '<b>' + esc(name) + '</b>', I = x => '<i>' + esc(x) + '</i>', S = x => '<s>' + esc(x) + '</s>';\n  const kind = vkind(",
    "  const nm = vnB(name), I = x => '<i>' + esc(x) + '</i>', S = x => '<s>' + esc(x) + '</s>';\n  const kind = vkind(")
sub("out.push('👋 <b>' + esc(k) + '</b> 用完了'", "out.push('👋 ' + vnB(k) + ' 用完了'")
sub("'<span class=\"vr-n\">' + esc(n) + '</span><span class=\"sc-eq\">=</span>", "'<span class=\"vr-n\">' + vnLab(n) + '</span><span class=\"sc-eq\">=</span>")
sub("'<div class=\"vr-n\">' + esc(n) + (isAns ? '<span class=\"badge\">答案</span>' : '') + '</div>'", "'<div class=\"vr-n\">' + vnLab(n) + (isAns ? '<span class=\"badge\">答案</span>' : '') + '</div>'")
sub("'<div class=\"vr-n\">' + esc(n) + '<small>不在这一层</small></div>", "'<div class=\"vr-n\">' + vnLab(n) + '<small>不在这一层</small></div>")
sub("vars.map(n => '<code>' + esc(n) + ' = ' + esc(itemLabel(state[n])) + '</code>').join('，')", "vars.map(n => vnCode(n, ' = ' + esc(itemLabel(state[n])))).join('，')")
sub("if (addK.length) parts.push('记事本上写下 ' + ", "if (addK.length) parts.push((vnNick(name) ? '写下 ' : '记事本上写下 ') + ")
# if / while as a question: the old wording stays for what is too tangled to say simply
sub("function flowNote(lines, P, L, state, fns){\n", "function flowNote0(lines, P, L, state, fns){\n")
sub("/* ---------- 动起来 (FLIP)", """function flowNote(lines, P, L, state, fns){
  const f = flowNote0(lines, P, L, state, fns);
  if (!f || (f.cls !== 'ok' && f.cls !== 'no')) return f;
  const h = headerOf(lines[P - 1]);
  if (!h || h.kw === 'for') return f;
  const kid = kidAsk(h.cond, state, f.cls === 'ok', h.kw);
  return kid ? Object.assign({}, f, {text: kid}) : f;
}
/* ---------- 动起来 (FLIP)""")
# each animation says whose nicknames it uses
sub("function animPic(tr, sol, i){\n", "function animPic(tr, sol, i){\n  VNICK = sol.nick || null;\n")
sub("function maPic(i){\n", "function maPic(i){\n  VNICK = (miniOf(curP(), MA.lv) || {}).nick || null;\n")
sub("function lvPic(pos){\n", "function lvPic(pos){\n  VNICK = (LV.sol && LV.sol.nick) || null;\n")
sub("function scenePic(sol, tr, k){\n", "function scenePic(sol, tr, k){\n  VNICK = sol.nick || null;\n")
sub("function bpPaint(){\n", "function bpPaint(){\n  VNICK = null;\n")
sub("function lvCard(m){ return m && m.tr && m.code ? {c: m.code, l: 'py', tr: m.tr, ex: m.ex || []} : null; }",
    "function lvCard(m){ return m && m.tr && m.code ? {c: m.code, l: 'py', tr: m.tr, ex: m.ex || [], nick: m.nick} : null; }")
# ⭐ 的代码例子
sub("KFA.set(box, {steps: k.st.steps, cut: k.st.cut, lines: k.hx.split('\\n'), pos: 0, timer: null, rate: 1});",
    "KFA.set(box, {steps: k.st.steps, cut: k.st.cut, lines: k.hx.split('\\n'), pos: 0, timer: null, rate: 1, nick: k.nick});")
sub("function kfaRender(box){\n  const A = KFA.get(box);\n  if (!A) return;\n", "function kfaRender(box){\n  const A = KFA.get(box);\n  if (!A) return;\n  VNICK = A.nick || null;\n")
sub("<span class=\"kfa-n\">' + esc(v) + '</span>'", "<span class=\"kfa-n\">' + vnLab(v) + '</span>'")
sub("chg.map(v => '<code>' + esc(v) + '</code> 变成 <code>' + esc(last[1][v]) + '</code>')", "chg.map(v => vnCode(v) + ' 变成 <code>' + esc(last[1][v]) + '</code>')")
# a picture that would have to shrink below half size (big graphs and trees): its boxes drop their nicknames and keep the
# code names, the sentences keep theirs — tried first, before the other layouts
sub("AF.key = tr; AF.card = card; AF.w = w; AF.room = room; AF.cols = false; AF.colsQ = undefined;",
    "AF.key = tr; AF.card = card; AF.w = w; AF.room = room; AF.cols = false; AF.colsQ = undefined; AF.tight = false; { const e0 = $('#anim'); if (e0) e0.classList.remove('vn-tight'); }")
sub("      if (AF.colsQ === undefined) { if (q >= 0.42) return false; AF.colsQ = q; AF.cols = true; animFitApply(); return true; }\n",
    "      if (!AF.tight && q < 0.5 && VNICK) { AF.tight = true; const e1 = $('#anim'); if (e1) e1.classList.add('vn-tight'); animFitApply(); return true; }\n"
    "      if (AF.colsQ === undefined) { if (q >= 0.42) return false; AF.colsQ = q; AF.cols = true; animFitApply(); return true; }\n")
sub("PF.key = steps; PF.tr = tr; PF.w = w; PF.room = room; PF.cols = false; PF.colsQ = undefined;",
    "PF.key = steps; PF.tr = tr; PF.w = w; PF.room = room; PF.cols = false; PF.colsQ = undefined; PF.tight = false; { const e0 = $('#anim'); if (e0) e0.classList.remove('vn-tight'); }")
sub("      if (PF.colsQ === undefined) { if (q >= 0.42) return false; PF.colsQ = q; PF.cols = true; playFitApply(); return true; }\n",
    "      if (!PF.tight && q < 0.5 && VNICK) { PF.tight = true; const e1 = $('#anim'); if (e1) e1.classList.add('vn-tight'); playFitApply(); return true; }\n"
    "      if (PF.colsQ === undefined) { if (q >= 0.42) return false; PF.colsQ = q; PF.cols = true; playFitApply(); return true; }\n")
sub("      if (q < 0.42 && !box.classList.contains('long') && code && code.offsetHeight) { box.classList.add('long'); redo = true; }\n",
    "      if (q < 0.5 && VNICK && !box.classList.contains('vn-tight')) { box.classList.add('vn-tight'); redo = true; }\n"
    "      else if (q < 0.42 && !box.classList.contains('long') && code && code.offsetHeight) { box.classList.add('long'); redo = true; }\n")
# 新手模式: the 运行动画 shows its 「即将执行 + 刚刚做了什么」 card unless it was turned off
sub("  ANIM.card = MOB.on || ls.get('animCard', false) === true;", "  ANIM.card = MOB.on || ls.get('animCard', NBM.on) === true;")
sub("NCZ_S = ['ex', 'tr', 'sk', 'idea', 'kx'];", "NCZ_S = ['ex', 'tr', 'sk', 'idea', 'kx', 'nick'];")
css = (".vn{color:var(--accent)}.vn-c{font:500 11px/1.3 var(--mono);color:var(--faint)}b.vn-c{font-weight:500}"
       ".vr-n .vn-k,.kfa-n .vn-k{display:block;font:700 12.5px/1.3 var(--sans);color:var(--ink);white-space:nowrap}.vr-n .vn-c,.kfa-n .vn-c{display:block}"
       ".vr.sc .vr-n .vn-k{display:inline}.vr.sc .vr-n .vn-c{display:inline;margin-left:3px}"
       ".vn-tight .vr-n .vn-k{display:none!important}.vn-tight .vr-n .vn-c{display:inline!important;margin:0!important;font:inherit!important;color:inherit!important}"
       ".kid-yes{color:var(--got)}.kid-no{color:var(--forgot)}")
sub(".kf-1st{color:var(--key)}", ".kf-1st{color:var(--key)}" + css)
open('template.html', 'w', encoding='utf-8').write(t)
print('patched 🧒 动画小学生版')
