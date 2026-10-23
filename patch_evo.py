"""🪜 从热身小题到原题 for every 热身小题: a button beside 💡 / 👀 / 🎬 opens the warm-up answer's way, step by step, to the
original solution (code: vivid_evo.js + vivid_evo.css, data: p.mini.evo from tiyi/evo; build.rb marks the solution s.m).
Run after patch_miniex.py."""
t = open('template.html', encoding='utf-8').read()

def sub(a, b):
    global t
    assert t.count(a) == 1, a[:80]
    t = t.replace(a, b)

sub("function buildSteps(s){", open('vivid_evo.js', encoding='utf-8').read() + "function buildSteps(s){")
a = """      (m.tr ? '<button type="button" class="mini-b" data-mini="run" aria-expanded="false" title="看答案代码在例子上一步一步怎么跑">🎬 答案动画</button>' : '') +"""
sub(a, a + """\n      (m.evo && evoSol(p) ? '<button type="button" class="mini-b" data-mini="evo" aria-expanded="false" title="热身小题的答案，一步一步怎么长成原题的解法">🪜 怎么变成原题</button>' : '') +""")
sub("""    '<div class="ma-host" hidden></div>' +""", """    evoHTML(p) +\n    '<div class="ma-host" hidden></div>' +""")
sub("  if (kind === 'mini-idea' || kind === 'mini-ln') return miniExParts(btn);", "  if (kind === 'mini-idea' || kind === 'mini-ln') return miniExParts(btn);\n  if (kind === 'mini-evo') return evoParts(btn);")
sub("/* ---------- 右边的解析：荧光笔底色 ---------- */\n", open('vivid_evo.css', encoding='utf-8').read() + "/* ---------- 右边的解析：荧光笔底色 ---------- */\n")
open('template.html', 'w', encoding='utf-8').write(t)
print('patched 演变; template bytes', len(t.encode('utf-8')))
