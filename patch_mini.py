"""🧩 热身小题 between the problem's header and its solutions (code: vivid_mini.js + vivid_mini.css, data: p.mini). Run after patch_histback.py."""
t = open('template.html', encoding='utf-8').read()

def sub(a, b):
    global t
    assert t.count(a) == 1, a[:80]
    t = t.replace(a, b)

sub("function buildSteps(s){", open('vivid_mini.js', encoding='utf-8').read() + "function buildSteps(s){")
sub("      preHTML(p) +\n    '</div>' +\n    '<section class=\"sols\" aria-label=\"我的解法\">' +",
    "      preHTML(p) +\n    '</div>' +\n    miniHTML(p) +\n    '<section class=\"sols\" aria-label=\"我的解法\">' +")
sub("  if (kind === 'sum') return sumParts(btn);", "  if (kind === 'sum') return sumParts(btn);\n  if (kind === 'mini') return miniParts(btn);")
sub("/* ---------- 右边的解析：荧光笔底色 ---------- */\n", open('vivid_mini.css', encoding='utf-8').read() + "/* ---------- 右边的解析：荧光笔底色 ---------- */\n")
open('template.html', 'w', encoding='utf-8').write(t)
print('patched 热身小题; template bytes', len(t.encode('utf-8')))
