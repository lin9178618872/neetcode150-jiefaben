"""📖 答案解析 for every 热身小题: the answer's idea and one explanation per code line, beside the line (code:
vivid_miniex.js + vivid_miniex.css, data: p.mini.idea / p.mini.ex from tiyi/mini_ex). Run after patch_minianim.py."""
t = open('template.html', encoding='utf-8').read()

def sub(a, b):
    global t
    assert t.count(a) == 1, a[:80]
    t = t.replace(a, b)

sub("function buildSteps(s){", open('vivid_miniex.js', encoding='utf-8').read() + "function buildSteps(s){")
sub("""    '<div class="mini-ans" hidden><pre><code>' + highlight({c: m.code, l: 'py'}) + '</code></pre>' +""",
    """    '<div class="mini-ans" hidden>' + miniExHTML(m) +""")
sub("  if (kind === 'mini') return miniParts(btn);", "  if (kind === 'mini') return miniParts(btn);\n  if (kind === 'mini-idea' || kind === 'mini-ln') return miniExParts(btn);")
# 🎬 答案动画: hovering a line of its code shows that line's explanation
sub("""        '<div class="ma-ln" data-l="' + (j + 1) + '"><span class="n">' + (j + 1) + '</span><code>'""",
    """        '<div class="ma-ln" data-l="' + (j + 1) + '"' + (m.ex && m.ex[j] ? ' title="' + esc(plainText(m.ex[j])) + '"' : '') + '><span class="n">' + (j + 1) + '</span><code>'""")
# the answer comes with its explanations now: say so on the button
sub("""'<button type="button" class="mini-b" data-mini="ans" aria-expanded="false">👀 看答案</button>' +""",
    """'<button type="button" class="mini-b" data-mini="ans" aria-expanded="false">👀 看答案和解析</button>' +""")
sub("b.textContent = part.hidden ? '👀 看答案' : '🙈 收起答案';", "b.textContent = part.hidden ? '👀 看答案和解析' : '🙈 收起答案';")
sub("/* ---------- 右边的解析：荧光笔底色 ---------- */\n", open('vivid_miniex.css', encoding='utf-8').read() + "/* ---------- 右边的解析：荧光笔底色 ---------- */\n")
open('template.html', 'w', encoding='utf-8').write(t)
print('patched 答案解析; template bytes', len(t.encode('utf-8')))
