"""v124 🏢 大厂面试追问 3 (the user: 「给我 neetcode 150，代码随想录跟接着刷继续加一条没有的大厂级别的变形题」, +1 per problem):
p.vary[5] = 🏢 大厂面试追问 3 (lv v5, like v2 / v3: folded, with 面试官追问 and 面试时这样说) — harder than the other five.
Order in 🔀 一题多变: 🏢 追问, 追问 2, 追问 3, then 变式 1, 2, 3 (隐藏 hides only the three 变式). Run after patch_vary4."""
t = open('template.html', encoding='utf-8').read()

def sub(a, b, n=1):
    global t
    assert t.count(a) == n, (t.count(a), a[:90])
    t = t.replace(a, b)

sub("  v4: {name: '变式 3', icon: '🔀', sub: '再换一个条件，又是一道新题', pad: 'varyPad4', key: 'vary4.', bridge: '🔗 和原题的解法比', vary: true}\n};",
    "  v4: {name: '变式 3', icon: '🔀', sub: '再换一个条件，又是一道新题', pad: 'varyPad4', key: 'vary4.', bridge: '🔗 和原题的解法比', vary: true},\n"
    "  // 🏢 v124: the hard one — what an interviewer asks once the easy follow-ups are done\n"
    "  v5: {name: '大厂面试追问 3', icon: '🏢', sub: '更难一档：大厂面试里最后常会这样追问', pad: 'varyPad5', key: 'vary5.', bridge: '🔗 和原题的解法比', vary: true}\n};")
sub("  v4: {name: 'Variant 3', sub: 'Change one more condition for another new problem'}\n};",
    "  v4: {name: 'Variant 3', sub: 'Change one more condition for another new problem'},\n"
    "  v5: {name: 'Interview Follow-up 3', sub: 'One level harder: what interviewers often ask last'}\n};")
sub("    (p.vary.length > 3 ? miniHTML(p, 'v3') : '') +\n", "    (p.vary.length > 3 ? miniHTML(p, 'v3') : '') +\n    (p.vary.length > 5 ? miniHTML(p, 'v5') : '') +\n")
# folded like the other two follow-ups
sub("(lv === 'v2' || lv === 'v3' ? ' v2-fold' : '')", "(lv === 'v2' || lv === 'v3' || lv === 'v5' ? ' v2-fold' : '')")
sub("    (lv === 'v2' || lv === 'v3' ? '<button type=\"button\" class=\"v2-open\">", "    (lv === 'v2' || lv === 'v3' || lv === 'v5' ? '<button type=\"button\" class=\"v2-open\">")
sub(".mini.lv-v3.v2-fold>:not(.mini-h):not(.vary-q):not(.v2-open){display:none}",
    ".mini.lv-v3.v2-fold>:not(.mini-h):not(.vary-q):not(.v2-open),.mini.lv-v5.v2-fold>:not(.mini-h):not(.vary-q):not(.v2-open){display:none}")
sub(".mini.lv-v3:not(.v2-fold)>.v2-open{display:none}", ".mini.lv-v3:not(.v2-fold)>.v2-open,.mini.lv-v5:not(.v2-fold)>.v2-open{display:none}")
sub(".mini.lv-v2,.mini.lv-v3{border-color:", ".mini.lv-v2,.mini.lv-v3,.mini.lv-v5{border-color:")
sub("if (el.matches('.lv-v2')) el.classList.remove('v2-fold');", "if (el.matches('.lv-v2,.lv-v3,.lv-v5')) el.classList.remove('v2-fold');")
open('template.html', 'w', encoding='utf-8').write(t)
print('patched 大厂面试追问 3')
