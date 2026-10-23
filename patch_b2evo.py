"""v102: 🪜 怎么变成热身小题 on the 🍼 card (vivid_b2evo.js), built from the 🔍 和宝宝题比 rows. Run after patch_cardline.py (last)."""
t = open('template.html', encoding='utf-8').read()

def sub(a, b):
    global t
    assert t.count(a) == 1, (t.count(a), a[:80])
    t = t.replace(a, b)

sub("/* ---------- 🍼 宝宝题：比热身小题还简单的一小步。", open('vivid_b2evo.js', encoding='utf-8').read() + "/* ---------- 🍼 宝宝题：比热身小题还简单的一小步。")
sub("      (m.evo && evoSol(p) ? '<button type=\"button\" class=\"mini-b\" data-mini=\"evo\"",
    "      (lv === 'baby' && b2evoOf(p) ? '<button type=\"button\" class=\"mini-b\" data-mini=\"b2evo\" aria-expanded=\"false\" title=\"宝宝题的答案，一步一步怎么长成热身小题的答案\">🪜 怎么变成热身小题</button>' : '') +\n"
    "      (m.evo && evoSol(p) ? '<button type=\"button\" class=\"mini-b\" data-mini=\"evo\"")
sub("    (lv === 'mini' ? b2mHTML(p, 'b2m') + b2mHTML(p, 'm2s') + evoHTML(p) : '') +",
    "    (lv === 'mini' ? b2mHTML(p, 'b2m') + b2mHTML(p, 'm2s') + evoHTML(p) : lv === 'baby' ? b2evoHTML(p) : '') +")
sub("  if (kind === 'mini-evo') return evoParts(btn);", "  if (kind === 'mini-evo') return evoParts(btn);\n  if (kind === 'b2evo') return b2evoParts(btn);")
sub(".mini-evo[hidden]{display:none}", ".mini-evo[hidden]{display:none}.b2evo-lbl{margin-top:2px;font-size:12px;color:var(--faint)}.evo-k .b2m-tag{flex:none}")
open('template.html', 'w', encoding='utf-8').write(t)
print('patched 🪜 怎么变成热身小题')
