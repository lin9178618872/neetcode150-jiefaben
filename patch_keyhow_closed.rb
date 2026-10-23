t = File.read("template.html", encoding: "utf-8")
def rep!(t, a, b)
  raise "not found: #{a[0, 90]}" unless t.include?(a)
  t.sub!(a) { b }
end
rep!(t, "const KEY_HOW = [", "let KEY_HOW_OPEN = null;   // 怎么学这几行：默认收起，展开只对当前这题有效\nconst KEY_HOW = [")
rep!(t, "id=\"keyHow\"' + (ls.get('keyHow', true) ? ' open' : '') + '>",
        "id=\"keyHow\"' + (KEY_HOW_OPEN === S.cur ? ' open' : '') + '>")
rep!(t, "const kh = $('#keyHow'); if (kh) kh.ontoggle = () => ls.set('keyHow', kh.open);",
        "const kh = $('#keyHow'); if (kh) kh.ontoggle = () => { KEY_HOW_OPEN = kh.open ? S.cur : null; };")
File.write("template.html", t)
puts "ok"
