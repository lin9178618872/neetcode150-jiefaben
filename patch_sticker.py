"""🏷️ 记忆贴纸: a stand-in object + a little motion + a slogan per problem, beside the title and (small) in the list
(code: vivid_sticker.js + vivid_sticker.css, data: p.stk from tiyi/sticker/<id>.json). Run after patch_exhl.py."""
t = open('template.html', encoding='utf-8').read()

def sub(a, b):
    global t
    assert t.count(a) == 1, a[:80]
    t = t.replace(a, b)

sub("function buildSteps(s){", open('vivid_sticker.js', encoding='utf-8').read() + "function buildSteps(s){")
sub("      '<h2>' + esc(p.name) + '</h2>' +", "      '<div class=\"title-row\"><h2>' + esc(p.name) + '</h2>' + stkHTML(p) + '</div>' +")
sub("""        '<span class="nm">' + hlName(p.name) + (p.cn""", """        '<span class="nm">' + stkMini(p) + hlName(p.name) + (p.cn""")
# it plays when the problem opens
sub("  if (ls.get('tyAnim', false) === true && taSteps()) taShow(true);\n",
    "  if (ls.get('tyAnim', false) === true && taSteps()) taShow(true);\n  stkPlay(document.querySelector('#detail .stk-tile'));\n")
sub("/* ---------- 右边的解析：荧光笔底色 ---------- */\n", open('vivid_sticker.css', encoding='utf-8').read() + "/* ---------- 右边的解析：荧光笔底色 ---------- */\n")
open('template.html', 'w', encoding='utf-8').write(t)
print('patched 记忆贴纸; template bytes', len(t.encode('utf-8')))
