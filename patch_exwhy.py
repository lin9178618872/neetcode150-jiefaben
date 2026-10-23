"""v89: 🤔 为什么？ — the user could not see why a card's example gives its answer and chose explanations written on demand: a
button after each example of the 🍼 宝宝题 / 🧩 热身小题 / 🔀 变形题 / 🏢 面试追问 cards asks Claude (callModel, like 💬 问 Claude) and
shows the answer under the example, kept in this browser. Code: vivid_exwhy.js + vivid_exwhy.css. Run after patch_side.py (last)."""
t = open('template.html', encoding='utf-8').read()

def sub(a, b):
    global t
    assert t.count(a) == 1, (t.count(a), a[:80])
    t = t.replace(a, b)

sub("function buildSteps(s){", open('vivid_exwhy.js', encoding='utf-8').read() + "function buildSteps(s){")
sub("/* ---------- 右边的解析：荧光笔底色 ---------- */\n", open('vivid_exwhy.css', encoding='utf-8').read() + "/* ---------- 右边的解析：荧光笔底色 ---------- */\n")
sub("""'</code><span class="arr">→</span><code>' + esc(pyRepr(t.out)) + '</code></div>').join('');""",
    """'</code><span class="arr">→</span><code>' + esc(pyRepr(t.out)) + '</code>' + exWhyBtn() + '</div><div class="exwhy" hidden></div>').join('');""")
open('template.html', 'w', encoding='utf-8').write(t)
print('patched 🤔 为什么？ after every card example; template bytes', len(t.encode('utf-8')))
