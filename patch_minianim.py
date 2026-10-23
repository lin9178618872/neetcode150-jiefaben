"""🎬 答案动画 for every 热身小题: a button next to 💡 提示 / 👀 看答案 opens a stage that runs the reference answer step by step
(code: vivid_minianim.js + vivid_minianim.css, data: p.mini.tr from tiyi/trace_mini.py). Run after patch_mini.py."""
t = open('template.html', encoding='utf-8').read()

def sub(a, b):
    global t
    assert t.count(a) == 1, a[:80]
    t = t.replace(a, b)

sub("function buildSteps(s){", open('vivid_minianim.js', encoding='utf-8').read() + "function buildSteps(s){")
# the button and the stage's place in the mini card
sub("""      '<button type="button" class="mini-b" data-mini="ans" aria-expanded="false">👀 看答案</button>' +""",
    """      '<button type="button" class="mini-b" data-mini="ans" aria-expanded="false">👀 看答案</button>' +
      (m.tr ? '<button type="button" class="mini-b" data-mini="run" aria-expanded="false" title="看答案代码在例子上一步一步怎么跑">🎬 答案动画</button>' : '') +""")
sub("""      '<p class="mini-bridge"><span>🔗 怎么用到原题</span>' + fmtEx(m.bridge) + '</p></div>' +
  '</section>';""",
    """      '<p class="mini-bridge"><span>🔗 怎么用到原题</span>' + fmtEx(m.bridge) + '</p></div>' +
    '<div class="ma-host" hidden></div>' +
  '</section>';""")
# 💡 / 👀 open their own part; 🎬 is handled by vivid_minianim.js
sub("""    const b = e.target.closest && e.target.closest('.mini-b');
    if (!b) return;""",
    """    const b = e.target.closest && e.target.closest('.mini-b');
    if (!b || (b.dataset.mini !== 'hint' && b.dataset.mini !== 'ans')) return;""")
# only one thing moves and talks at a time
sub("function renderDetail(){\n  if (SAY.btn) sayStop();\n  lvClose();\n  taStop();\n",
    "function renderDetail(){\n  if (SAY.btn) sayStop();\n  lvClose();\n  taStop();\n  maStop();\n")
sub("function startPlay(){\n  const p = curP(); if (!p) return;\n  sayStop();\n  taStop();\n",
    "function startPlay(){\n  const p = curP(); if (!p) return;\n  sayStop();\n  taStop();\n  maStop();\n")
sub("function sayStart(btn){\n  if (TA.playing || TA.utter) taStop();\n",
    "function sayStart(btn){\n  if (TA.playing || TA.utter) taStop();\n  if (MA.playing || MA.utter) maStop();\n")
sub("function lvOpen(n, opener){\n  taStop();\n", "function lvOpen(n, opener){\n  taStop();\n  maStop();\n")
sub("  if (PLAY.on) stopPlay();\n  if (TA.i >= steps.length - 1) { TA.i = 0; taRender(false); }",
    "  if (PLAY.on) stopPlay();\n  if (MA.playing || MA.utter) maStop();\n  if (TA.i >= steps.length - 1) { TA.i = 0; taRender(false); }")
# 题意动画: when the voice never starts, go on without it (it used to wait forever)
sub("  setTimeout(() => { if (!started && !done) { taStopVoice(); fin(false); } }, 2500);",
    "  setTimeout(() => { if (!started && !done) { fin(false); try { window.speechSynthesis.cancel(); } catch (e) {} } }, 2500);")
sub("/* ---------- 右边的解析：荧光笔底色 ---------- */\n", open('vivid_minianim.css', encoding='utf-8').read() + "/* ---------- 右边的解析：荧光笔底色 ---------- */\n")
open('template.html', 'w', encoding='utf-8').write(t)
print('patched 答案动画; template bytes', len(t.encode('utf-8')))
