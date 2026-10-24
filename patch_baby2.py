"""v149 🍼 新宝宝题 = 缩小版的原题 (the user: 「宝宝题能不能改既简单又能联系到原题的题目…很多都不联系到原题的」): a card from
tiyi/baby2 (build.rb puts it in place of the old one) says, before it is answered, that it is a step of the original and which
line of the solution (not the code: that would give the answer away), and in 👀 答案和解析 「🎯 原题里的这一步」 quotes that line and
says what the original does on top of it. Run after patch_cbest."""
t = open('template.html', encoding='utf-8').read()

def sub(a, b, n=1):
    global t
    assert t.count(a) == n, (t.count(a), a[:90])
    t = t.replace(a, b)

sub("""<span class="mini-sub">' + bi(lv === 'mini' && p.mid ?""", """<span class="mini-sub">' + bi(lv === 'baby' && m.link ? '第 ① 级：缩小版的原题，只做原题最关键的一步' : lv === 'mini' && p.mid ?""")
sub("""    (lv[0] === 'u' ? upFromHTML(p, m) : '') +""", """    (lv === 'baby' && m.link ? babyLinkTopHTML(p, m) : '') +
    (lv[0] === 'u' ? upFromHTML(p, m) : '') +""")
sub("""'<p class="mini-bridge"><span>' + (lv === 'mini' && p.mid ? '🔗 怎么用到进阶小题' : L.bridge) + '</span>' + fmtEx(m.bridge) + '</p>'""",
    """(lv === 'baby' && m.link && m.link.text ? '<p class="mini-bridge baby-link-a"><span>🎯 原题里的这一步</span>' + fmtEx(m.link.text) + '</p>' : '') +
      '<p class="mini-bridge"><span>' + (lv === 'mini' && p.mid ? '🔗 怎么用到进阶小题' : L.bridge) + '</span>' + fmtEx(m.bridge) + '</p>'""")
sub("/* ---------- 📝 解题总结：", """/** 🍼 v149: the new baby card is a step of the original — say so (and which line) before it is answered */
function babyLinkTopHTML(p, m){
  const ls = (m.link.lines || []).join('、');
  return '<p class="baby-link">🎯 这就是原题「' + esc(p.cn || p.name) + '」里的一小步' + (ls ? '：原题解法第 ' + ls + ' 行就靠它' : '') + '。做完点「👀 看答案和解析」，看它在原题里是哪一句</p>';
}
/* ---------- 📝 解题总结：""")
sub(".best-t{", ".baby-link{margin:0 0 8px;padding:6px 12px;border-radius:8px;background:color-mix(in srgb,var(--accent) 8%,var(--surface));font-size:13px;line-height:1.6;color:var(--ink);overflow-wrap:anywhere}"
    ".baby-link-a{border-left:3px solid var(--accent)}"
    ".best-t{")
open('template.html', 'w', encoding='utf-8').write(t)
print('patched 新宝宝题')
