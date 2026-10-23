t = File.read("template.html", encoding: "utf-8")
def rep!(t, a, b)
  raise "not found: #{a[0, 90]}" unless t.include?(a)
  t.sub!(a) { b }
end
# styles: the card is now a <details>; its body keeps the old grid layout
rep!(t, ".keyc{padding:12px 20px 14px;border-bottom:1px solid var(--code-line);background:var(--key-soft);display:grid;gap:9px}",
        ".keyc{padding:10px 20px 11px;border-bottom:1px solid var(--code-line);background:var(--key-soft)}\n" \
        ".keyc>summary.keyc-h{cursor:pointer;list-style:none;width:auto;color:inherit;font-weight:inherit}\n" \
        ".keyc>summary::-webkit-details-marker{display:none}\n" \
        ".keyc>summary::before{content:'▸';color:var(--key);font-size:12px;margin-right:-4px}\n" \
        ".keyc[open]>summary::before{content:'▾'}\n" \
        ".keyc-hint{font-size:12.5px;font-weight:400;color:var(--muted)}\n" \
        ".keyc[open] .keyc-hint,.keyc:not([open]) .keyc-sum{display:none}\n" \
        ".keyc-body{display:grid;gap:9px;margin-top:9px}")
# markup
rep!(t, "  return '<div class=\"keyc\"><div class=\"keyc-h\"><span class=\"tag\">★ 这题的关键</span>' +\n" \
        "    (s.keysum ? '<span class=\"keyc-sum\">' + fmtEx(s.keysum) + '</span>' : '') + '</div>' + items + how + keyCatHTML(p) + '</div>';",
        "  return '<details class=\"keyc\" id=\"keyCard\"' + (KEY_CARD_OPEN === S.cur ? ' open' : '') + '><summary class=\"keyc-h\"><span class=\"tag\">★ 这题的关键</span>' +\n" \
        "    '<span class=\"keyc-hint\">' + (S.drill ? '默写中，答案先藏着' : '点开看这题最关键的 ' + s.key.length + ' 行') + '</span>' +\n" \
        "    (s.keysum ? '<span class=\"keyc-sum\">' + fmtEx(s.keysum) + '</span>' : '') + '</summary>' +\n" \
        "    '<div class=\"keyc-body\">' + items + how + keyCatHTML(p) + '</div></details>';")
# state: collapsed on every problem; open only while you stay on it
rep!(t, "let KEY_HOW_OPEN = null;", "let KEY_CARD_OPEN = null;  // 这题的关键：默认收起，展开只对当前这题有效\nlet KEY_HOW_OPEN = null;")
rep!(t, "KEY_HOW_OPEN = null; S.cur = id;", "KEY_HOW_OPEN = null; KEY_CARD_OPEN = null; S.cur = id;")
rep!(t, "  const kc = $('#keyCat'); if (kc) kc.ontoggle = () => ls.set('keyCat', kc.open);\n  wireSim();\n",
        "  const kc = $('#keyCat'); if (kc) kc.ontoggle = () => ls.set('keyCat', kc.open);\n" \
        "  const kd = $('#keyCard'); if (kd) kd.ontoggle = () => { KEY_CARD_OPEN = kd.open ? S.cur : null; };\n" \
        "  wireSim();\n")
File.write("template.html", t)
puts "ok"
