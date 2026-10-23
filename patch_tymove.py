"""v87: the user asked to move 📖 题目在说什么（小学生版） from the title block to just above 「我的解法」: the problem page now reads
题目 → 🍼 宝宝题 → 🧩 热身小题 (its 隐藏/显示 row) → 📖 题目在说什么 → 我的解法. Same card, same buttons. Run after patch_hide.py (last)."""
t = open('template.html', encoding='utf-8').read()

def sub(a, b):
    global t
    assert t.count(a) == 1, (t.count(a), a[:80])
    t = t.replace(a, b)

sub("      kpuHTML(p) +\n      tiyiHTML(p) +\n      vidsHTML(p) +\n", "      kpuHTML(p) +\n      vidsHTML(p) +\n")
sub("""    (m => m ? hideBar('mini', '已隐藏（整张卡片）') + m : '')(miniHTML(p)) +
    '<section class="sols" aria-label="我的解法">' +""", """    (m => m ? hideBar('mini', '已隐藏（整张卡片）') + m : '')(miniHTML(p)) +
    tiyiHTML(p) +
    '<section class="sols" aria-label="我的解法">' +""")
open('template.html', 'w', encoding='utf-8').write(t)
print('moved 📖 题目在说什么 above 我的解法; template bytes', len(t.encode('utf-8')))
