"""v122 更多大厂变形题 (the user: 「给我的 neetcode 题目组每一题再加点不一样的大厂变形题」, +2 per NeetCode 150 problem): p.vary[3] =
🏢 大厂面试追问 2 (lv v3, like v2: folded, with 面试官追问 and 面试时这样说) and p.vary[4] = 🔀 变式 3 (lv v4, like v0 / v1).
Order in 🔀 一题多变: 🏢 追问, 🏢 追问 2, then 变式 1, 2, 3 (隐藏 hides the three 变式). Run after patch_copy."""
t = open('template.html', encoding='utf-8').read()

def sub(a, b, n=1):
    global t
    assert t.count(a) == n, (t.count(a), a[:90])
    t = t.replace(a, b)

sub("  v2: {name: '大厂面试追问', icon: '🏢', sub: '写完原题，面试官常会接着这样追问', pad: 'varyPad2', key: 'vary2.', bridge: '🔗 和原题的解法比', vary: true}\n};",
    "  v2: {name: '大厂面试追问', icon: '🏢', sub: '写完原题，面试官常会接着这样追问', pad: 'varyPad2', key: 'vary2.', bridge: '🔗 和原题的解法比', vary: true},\n"
    "  v3: {name: '大厂面试追问 2', icon: '🏢', sub: '面试官还常会这样追问', pad: 'varyPad3', key: 'vary3.', bridge: '🔗 和原题的解法比', vary: true},\n"
    "  v4: {name: '变式 3', icon: '🔀', sub: '再换一个条件，又是一道新题', pad: 'varyPad4', key: 'vary4.', bridge: '🔗 和原题的解法比', vary: true}\n};")
sub("  v2: {name: 'Interview Follow-up', sub: 'After you solve the original, interviewers often ask this next'}\n};",
    "  v2: {name: 'Interview Follow-up', sub: 'After you solve the original, interviewers often ask this next'},\n"
    "  v3: {name: 'Interview Follow-up 2', sub: 'Interviewers also often ask this'},\n"
    "  v4: {name: 'Variant 3', sub: 'Change one more condition for another new problem'}\n};")
# the 🔀 一题多变 section: 🏢 追问 ×2 first, then the 变式
sub("    (p.vary.length > 2 ? miniHTML(p, 'v2') : '') +\n", "    (p.vary.length > 2 ? miniHTML(p, 'v2') : '') +\n    (p.vary.length > 3 ? miniHTML(p, 'v3') : '') +\n")
sub("hideBar('vary', '已隐藏（两张卡片）'", "hideBar('vary', '已隐藏（' + (p.vary.length > 4 ? '三' : '两') + '张卡片）'")
sub("    p.vary.slice(0, 2).map((v, k) => miniHTML(p, 'v' + k)).join('') +\n", "    p.vary.slice(0, 2).map((v, k) => miniHTML(p, 'v' + k)).join('') +\n    (p.vary.length > 4 ? miniHTML(p, 'v4') : '') +\n")
# 🏢 追问 2 starts folded like the first one
sub("(lv === 'v2' ? ' v2-fold' : '')", "(lv === 'v2' || lv === 'v3' ? ' v2-fold' : '')")
sub("    (lv === 'v2' ? '<button type=\"button\" class=\"v2-open\">", "    (lv === 'v2' || lv === 'v3' ? '<button type=\"button\" class=\"v2-open\">")
sub(".mini.lv-v2.v2-fold>:not(.mini-h):not(.vary-q):not(.v2-open){display:none}.mini.lv-v2:not(.v2-fold)>.v2-open{display:none}",
    ".mini.lv-v2.v2-fold>:not(.mini-h):not(.vary-q):not(.v2-open),.mini.lv-v3.v2-fold>:not(.mini-h):not(.vary-q):not(.v2-open){display:none}"
    ".mini.lv-v2:not(.v2-fold)>.v2-open,.mini.lv-v3:not(.v2-fold)>.v2-open{display:none}")
sub(".mini.lv-v2{border-color:", ".mini.lv-v2,.mini.lv-v3{border-color:")
sub(".mini.lv-v0,.mini.lv-v1{border-color:", ".mini.lv-v0,.mini.lv-v1,.mini.lv-v4{border-color:")
sub("html.hide-vary #detail .mini.lv-v1{display:none}", "html.hide-vary #detail .mini.lv-v1,\nhtml.hide-vary #detail .mini.lv-v4{display:none}")
# the ladder says how many 变形题
sub("' 🔀 两道变形题</button>'", "' 🔀 ' + (p.vary.length > 4 ? '三' : '两') + '道变形题</button>'")
sub("function hideLabel(k){ return (HIDE[k] ? '显示 ' : '隐藏 ') + HIDE_NAME[k]; }",
    "function hideLabel(k){ const p = typeof curP === 'function' && curP(); return (HIDE[k] ? '显示 ' : '隐藏 ') + (k === 'vary' && p && (p.vary || []).length > 4 ? '🔀 三道变形题' : HIDE_NAME[k]); }")
sub("title=\"跳到 🔀 两道变形题（藏着的话先显示）\"", "title=\"跳到 🔀 变形题（藏着的话先显示）\"")
open('template.html', 'w', encoding='utf-8').write(t)
print('patched 更多大厂变形题')
