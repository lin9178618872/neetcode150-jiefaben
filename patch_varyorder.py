"""v97: the user asked to put the two 🔀 变形题 under the 🏢 大厂面试追问: 一题多变 now shows the follow-up (vary[2], always shown)
first, then the 隐藏/显示 row and the two variants (vary[0], vary[1]). Same cards, same data. Run after patch_exo.py (last)."""
t = open('template.html', encoding='utf-8').read()

def sub(a, b):
    global t
    assert t.count(a) == 1, (t.count(a), a[:80])
    t = t.replace(a, b)

sub("(p.vary.length > 2 ? '，最后一道是大厂面试常见的追问' : '')", "(p.vary.length > 2 ? '，第一道是大厂面试常见的追问' : '')")
sub("""    hideBar('vary', '已隐藏（两张卡片）' + (p.vary.length > 2 ? '；下面的 🏢 大厂面试追问照常显示' : '')) +
    p.vary.map((v, k) => miniHTML(p, 'v' + k)).join('') +""",
    """    (p.vary.length > 2 ? miniHTML(p, 'v2') : '') +
    hideBar('vary', '已隐藏（两张卡片）' + (p.vary.length > 2 ? '；上面的 🏢 大厂面试追问照常显示' : '')) +
    p.vary.slice(0, 2).map((v, k) => miniHTML(p, 'v' + k)).join('') +""")
open('template.html', 'w', encoding='utf-8').write(t)
print('一题多变: 🏢 面试追问 first, the two 变形题 under it; template bytes', len(t.encode('utf-8')))
