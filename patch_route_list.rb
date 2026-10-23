t = File.read("template.html", encoding: "utf-8")
a = "if (target.src !== S.list) { S.list = target.src; ls.set('list', S.list); CATS = ALL_CATS[S.list]; renderBrandSub(); renderListSw(); renderFilters(); }"
raise "missing" unless t.include?(a)
t.sub!(a) { "if (target.src !== S.list) { S.list = target.src; ls.set('list', S.list); CATS = ALL_CATS[S.list]; renderBrandSub(); renderProgress(); }" }
File.write("template.html", t)
puts "ok"
