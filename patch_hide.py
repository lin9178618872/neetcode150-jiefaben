"""v86: 隐藏 / 显示 — the user asked for two buttons that hide and show the 🧩 热身小题 and the two 🔀 变形题 of 一题多变, hidden by
default, the WHOLE card (「把他们的全部内容都隐藏」「不单单是动画」). A row with the button stands where each card was (the 热身小题 row
just before its card, the 变形题 row under the 一题多变 heading); the 🏢 大厂面试追问 stays. One choice for every problem,
remembered (ls 'hideMini' / 'hideVary'). The phone's 「热身」 chip goes to the row (the card may be hidden).
Code: vivid_hide.js + vivid_hide.css. Run after patch_wrapfix.py (last). Tests: testkit/mkbase.py shows both (as before) unless
HIDE=1; testkit/tests/hidetest.html (HIDE=1)."""
t = open('template.html', encoding='utf-8').read()

def sub(a, b):
    global t
    assert t.count(a) == 1, (t.count(a), a[:80])
    t = t.replace(a, b)

sub("function buildSteps(s){", open('vivid_hide.js', encoding='utf-8').read() + "function buildSteps(s){")
sub("/* ---------- 右边的解析：荧光笔底色 ---------- */\n", open('vivid_hide.css', encoding='utf-8').read() + "/* ---------- 右边的解析：荧光笔底色 ---------- */\n")
# the 热身小题 row, just before its card (only when the problem has one)
sub("\n    miniHTML(p) +\n", "\n    (m => m ? hideBar('mini', '已隐藏（整张卡片）') + m : '')(miniHTML(p)) +\n")
# the 变形题 row, under the 一题多变 heading
sub("    p.vary.map((v, k) => miniHTML(p, 'v' + k)).join('') +",
    "    hideBar('vary', '已隐藏（两张卡片）' + (p.vary.length > 2 ? '；下面的 🏢 大厂面试追问照常显示' : '')) +\n"
    "    p.vary.map((v, k) => miniHTML(p, 'v' + k)).join('') +")
sub("['热身', '#detail .mini.lv-mini']", "['热身', '#detail .hb-mini']")
open('template.html', 'w', encoding='utf-8').write(t)
print('patched 隐藏/显示 (热身小题, 两道变形题); template bytes', len(t.encode('utf-8')))
