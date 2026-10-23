"""v102: 🪜 原题怎么变成这道 on the 🏢 / 🔀 cards (vivid_s2v.js), built from each card's marks. Run after patch_b2evo.py (last)."""
t = open('template.html', encoding='utf-8').read()

def sub(a, b):
    global t
    assert t.count(a) == 1, (t.count(a), a[:80])
    t = t.replace(a, b)

sub("/* ---------- 🍼 宝宝题：比热身小题还简单的一小步。", open('vivid_s2v.js', encoding='utf-8').read() + "/* ---------- 🍼 宝宝题：比热身小题还简单的一小步。")
sub("      (lv === 'baby' && b2evoOf(p) ?",
    "      (L.vary && s2vOf(m) ? '<button type=\"button\" class=\"mini-b\" data-mini=\"s2v\" aria-expanded=\"false\" title=\"「我的解法」一步一步怎么改成这道题的答案\">🪜 原题怎么变成这道</button>' : '') +\n"
    "      (lv === 'baby' && b2evoOf(p) ?")
sub(": lv === 'baby' ? b2evoHTML(p) : '') +", ": lv === 'baby' ? b2evoHTML(p) : L.vary ? s2vHTML(p, m, lv) : '') +")
sub("  if (kind === 'b2evo') return b2evoParts(btn);", "  if (kind === 'b2evo') return b2evoParts(btn);\n  if (kind === 's2v') return s2vParts(btn);")
open('template.html', 'w', encoding='utf-8').write(t)
print('patched 🪜 原题怎么变成这道')
