"""v103: 📝 总结 on the 🍼 and 🔀/🏢 cards (vivid_sum2.js; data tiyi/sum2 → baby.s2 / vary[k].s2). Run after patch_s2v.py (last)."""
t = open('template.html', encoding='utf-8').read()

def sub(a, b):
    global t
    assert t.count(a) == 1, (t.count(a), a[:80])
    t = t.replace(a, b)

sub("/* ---------- 🍼 宝宝题：比热身小题还简单的一小步。", open('vivid_sum2.js', encoding='utf-8').read() + "/* ---------- 🍼 宝宝题：比热身小题还简单的一小步。")
sub("      (L.vary && s2vOf(m) ?", "      ((lv === 'baby' || L.vary) ? s2sumBtn(m, lv) : '') +\n      (L.vary && s2vOf(m) ?")
sub(": lv === 'baby' ? b2evoHTML(p) : L.vary ? s2vHTML(p, m, lv) : '') +",
    ": lv === 'baby' ? s2sumHTML(m, lv) + b2evoHTML(p) : L.vary ? s2sumHTML(m, lv) + s2vHTML(p, m, lv) : '') +")
sub("  if (kind === 's2v') return s2vParts(btn);", "  if (kind === 's2v') return s2vParts(btn);\n  if (kind === 's2sum') return s2sumParts(btn);")
sub(".mini-evo[hidden]{display:none}",
    ".mini-evo[hidden]{display:none}.mini-s2[hidden]{display:none}"
    ".mini-s2{display:grid;gap:6px;padding:12px 14px;border:1px solid var(--line);border-left:4px solid var(--accent);border-radius:10px;background:var(--surface)}"
    ".s2-h{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:6px 12px}.s2-h b{font:700 14.5px/1.4 var(--sans);color:var(--ink)}"
    ".s2-t{margin:0;font-size:14.5px;line-height:1.8;color:var(--ink);max-width:62em}"
    ".s2-x.reading{background-image:linear-gradient(color-mix(in srgb,var(--hl) 60%,transparent),color-mix(in srgb,var(--hl) 60%,transparent));background-repeat:no-repeat;background-size:0% 100%;-webkit-box-decoration-break:slice;box-decoration-break:slice;animation:readSweep var(--rd,4s) linear var(--rdl,0ms) forwards}"
    ".s2-t code{font:500 12.5px/1.4 var(--mono);background:var(--code-line);padding:1px 4px;border-radius:4px;overflow-wrap:anywhere}")
open('template.html', 'w', encoding='utf-8').write(t)
print('patched 📝 总结')
