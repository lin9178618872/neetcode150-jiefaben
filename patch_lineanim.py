"""🎬 逐句动画: a button beside every line's 解析 that opens that line alone, played on the recorded example
(code: vivid_line.js + vivid_line.css). Run after patch_say.py."""
t = open('template.html', encoding='utf-8').read()

def sub(a, b):
    global t
    assert t.count(a) == 1, a[:80]
    t = t.replace(a, b)

js = open('vivid_line.js', encoding='utf-8').read()
css = open('vivid_line.css', encoding='utf-8').read()
sub("function buildSteps(s){", js + "function buildSteps(s){")
# the button, after the 🔊 of each explained line (only lines that ran in the example)
sub("""(s.ex[i] ? sayBtn('line', '朗读第 ' + (i + 1) + ' 行的解析', i + 1) : '')""",
    """(s.ex[i] ? sayBtn('line', '朗读第 ' + (i + 1) + ' 行的解析', i + 1) : '') + (lvRuns(s, i + 1).length ? lvBtn(i + 1) : '')""")
# 🔊 inside the window reads that line's 解析
sub("  const s = solsFor(p)[S.sol];\n  if (kind === 'idea')",
    "  if (kind === 'lv') {\n    const ex = LV.sol && LV.sol.ex && LV.sol.ex[LV.line - 1];\n    return ex ? [{el: document.querySelector('.lv-back .lv-ex-text'), text: ex, sweep: true}] : [];\n  }\n  const s = solsFor(p)[S.sol];\n  if (kind === 'idea')")
# a new problem closes the window
sub("function renderDetail(){\n  if (SAY.btn) sayStop();\n", "function renderDetail(){\n  if (SAY.btn) sayStop();\n  lvClose();\n")
sub("/* ---------- 🔊 点一下朗读 ---------- */\n", css + "/* ---------- 🔊 点一下朗读 ---------- */\n")
open('template.html', 'w', encoding='utf-8').write(t)
print('patched 逐句动画; template bytes', len(t.encode('utf-8')))
