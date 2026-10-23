"""v101: 🎬 逐句动画 on the cards too — the user asked for the same per-line 🎬 button as the original problem beside every
line of the 🍼 宝宝题, 🧩 热身小题 and the 🏢/🔀 变形题 answers. The same window (lvOpen), fed the card's own code, recorded
example (m.tr) and line explanations. Run after patch_nocomment.py (last)."""
t = open('template.html', encoding='utf-8').read()

def sub(a, b):
    global t
    assert t.count(a) == 1, (t.count(a), a[:80])
    t = t.replace(a, b)

# the window takes a solution-like {c, l, tr, ex}: a card's answer, or (by default) the solution shown
sub("function lvOpen(n, opener){\n  taStop();\n  maStop();\n  const p = curP(), s = p && solsFor(p)[S.sol];",
    "function lvOpen(n, opener, card){\n  taStop();\n  maStop();\n  const p = curP(), s = card || (p && solsFor(p)[S.sol]);")
sub("'<div class=\"lv-in\">' + inputLine('例子', s.tr.args, s.tr.ret, '用页面「▶ 运行动画」的同一个例子') + '</div>'",
    "'<div class=\"lv-in\">' + inputLine('例子', s.tr.args, s.tr.ret, card ? '用这张卡「🎬 答案动画」的同一个例子' : '用页面「▶ 运行动画」的同一个例子') + '</div>'")
# a 🎬 inside a card opens that card's line
sub("    if (b) { e.preventDefault(); lvOpen(+b.dataset.line, b); }",
    "    if (b) { e.preventDefault(); lvOpen(+b.dataset.line, b, b.closest('.mini') ? lvCard(miniOf(curP(), b)) : null); }")
sub("/** pictures: run j is pos 2j (before)",
    "/** a card's answer as the window wants it */\n"
    "function lvCard(m){ return m && m.tr && m.code ? {c: m.code, l: 'py', tr: m.tr, ex: m.ex || []} : null; }\n"
    "/** pictures: run j is pos 2j (before)")
# the button, after each card line's 🔊 (only lines that ran in the card's example)
sub("'<div class=\"xl-ex\">' + (ex ? '<span class=\"ex-text\">' + fmtEx(ex) + '</span>' + say(i + 1, '朗读第 ' + (i + 1) + ' 行的解析') : '') + '</div></div>';",
    "'<div class=\"xl-ex\">' + (ex ? '<span class=\"ex-text\">' + fmtEx(ex) + '</span>' + say(i + 1, '朗读第 ' + (i + 1) + ' 行的解析') : '') +\n"
    "        (lvRuns(lvCard(m), i + 1).length ? lvBtn(i + 1) : '') + '</div></div>';")
open('template.html', 'w', encoding='utf-8').write(t)
print('patched 🎬 逐句动画 on the cards')
