"""🎬 题意动画: a stage inside the 「题目在说什么」 card that acts out the card's example step by step
(code: vivid_tyanim.js + vivid_tyanim.css, data: p.ti.anim from tiyi/anim/<id>.json). Run after patch_lineanim.py."""
t = open('template.html', encoding='utf-8').read()

def sub(a, b):
    global t
    assert t.count(a) == 1, a[:80]
    t = t.replace(a, b)

sub("function buildSteps(s){", open('vivid_tyanim.js', encoding='utf-8').read() + "function buildSteps(s){")
# the button in the card's header, and the place for the stage under the one-line summary
sub("    sayBtn('ti', '朗读题意') +", "    (c.anim && c.anim.length ? '<button type=\"button\" class=\"ty-anim\" aria-expanded=\"false\">🎬 看动画</button>' : '') +\n    sayBtn('ti', '朗读题意') +")
sub("      '<p class=\"ty-one\" data-k=\"one\">' + fmtEx(c.one) + '</p>' +",
    "      '<p class=\"ty-one\" data-k=\"one\">' + fmtEx(c.one) + '</p>' +\n      (c.anim && c.anim.length ? '<div class=\"ty-stage\" hidden></div>' : '') +")
# one voice at a time; a new problem stops it; an open stage stays open (paused on step 1) on the next problem
sub("function renderDetail(){\n  if (SAY.btn) sayStop();\n  lvClose();\n", "function renderDetail(){\n  if (SAY.btn) sayStop();\n  lvClose();\n  taStop();\n")
sub("  wireAsk();\n  renderAsk();\n  $('#note').addEventListener", "  wireAsk();\n  renderAsk();\n  if (ls.get('tyAnim', false) === true && taSteps()) taShow(true);\n  $('#note').addEventListener")
sub("function startPlay(){\n  const p = curP(); if (!p) return;\n  sayStop();\n", "function startPlay(){\n  const p = curP(); if (!p) return;\n  sayStop();\n  taStop();\n")
sub("function sayStart(btn){\n", "function sayStart(btn){\n  if (TA.playing || TA.utter) taStop();\n")
sub("function lvOpen(n, opener){\n", "function lvOpen(n, opener){\n  taStop();\n")
sub("/* ---------- 🎬 逐句动画 ---------- */\n", open('vivid_tyanim.css', encoding='utf-8').read() + "/* ---------- 🎬 逐句动画 ---------- */\n")
open('template.html', 'w', encoding='utf-8').write(t)
print('patched 题意动画; template bytes', len(t.encode('utf-8')))
