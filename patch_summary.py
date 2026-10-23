"""📝 解题总结 under the code and its line explanations (code: vivid_summary.js + vivid_summary.css, data: p.sum). Run after patch_sticker.py."""
t = open('template.html', encoding='utf-8').read()

def sub(a, b):
    global t
    assert t.count(a) == 1, a[:80]
    t = t.replace(a, b)

sub("function buildSteps(s){", open('vivid_summary.js', encoding='utf-8').read() + "function buildSteps(s){")
sub("      '</div>' +\n    '</section>' +\nnextHTML(p) +", "      '</div>' +\n    '</section>' +\nsumHTML(p) +\nnextHTML(p) +")
sub("  if (kind === 'lv') {", "  if (kind === 'sum') return sumParts(btn);\n  if (kind === 'lv') {")
sub("/* ---------- 右边的解析：荧光笔底色 ---------- */\n", open('vivid_summary.css', encoding='utf-8').read() + "/* ---------- 右边的解析：荧光笔底色 ---------- */\n")
open('template.html', 'w', encoding='utf-8').write(t)
print('patched 解题总结; template bytes', len(t.encode('utf-8')))
