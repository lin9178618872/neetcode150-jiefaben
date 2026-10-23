"""🆕 新知识点 on every card: under the question of 🍼 宝宝题 / 🧩 热身小题 / 🔀 变式 / 🏢 面试追问, and at the top of 我的解法, the
knowledge points this card is the first in its 题单 to use (chips; one opens its explanation), the ones seen before folded under
复习 (code: vivid_kp.js + vivid_kp.css, data: p.kp from tiyi/kp_out, the explanations in #nc-kp from tiyi/kp_dict.json —
tiyi/kp_build.py makes both). Run after patch_en.py."""
t = open('template.html', encoding='utf-8').read()

def sub(a, b):
    global t
    assert t.count(a) == 1, (t.count(a), a[:80])
    t = t.replace(a, b)

sub("function buildSteps(s){", open('vivid_kp.js', encoding='utf-8').read() + "function buildSteps(s){")
sub('<script type="application/json" id="nc-videos">__VIDEOS__</script>', '<script type="application/json" id="nc-videos">__VIDEOS__</script>\n<script type="application/json" id="nc-kp">__KP__</script>')
sub("""    '<p class="mini-ask" data-k="ask">' + bi(fmtEx(m.ask), m.en && fmtEx(m.en.ask)) + '</p>' + ex +""",
    """    '<p class="mini-ask" data-k="ask">' + bi(fmtEx(m.ask), m.en && fmtEx(m.en.ask)) + '</p>' + ex + kpHTML(p, lv) +""")
sub("""          : '<h3>参考解法<span>Claude 写的，不是你提交的</span></h3><span class="ref-note">这题你还没做过，建议先自己写一遍再看</span>') +
      '</div>' +""", """          : '<h3>参考解法<span>Claude 写的，不是你提交的</span></h3><span class="ref-note">这题你还没做过，建议先自己写一遍再看</span>') +
      '</div>' + (evoSol(p) ? kpHTML(p, 'sol', '📘 「' + esc(evoSolName(p, evoSol(p))) + '」里') : '') +""")
sub("  if (kind === 'mini-b2m') return b2mParts(btn);", "  if (kind === 'mini-b2m') return b2mParts(btn);\n  if (kind === 'kp') return kpParts(btn);")
sub("/* ---------- 右边的解析：荧光笔底色 ---------- */\n", open('vivid_kp.css', encoding='utf-8').read() + "/* ---------- 右边的解析：荧光笔底色 ---------- */\n")
open('template.html', 'w', encoding='utf-8').write(t)
print('patched 🆕 新知识点; template bytes', len(t.encode('utf-8')))
