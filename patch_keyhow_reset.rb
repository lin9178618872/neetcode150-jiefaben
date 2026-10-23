t = File.read("template.html", encoding: "utf-8")
a = "if (id !== S.cur) { stopPlay(); stopAnim(); S.cur = id; S.sol = 0;"
raise "missing" unless t.include?(a)
t.sub!(a) { "if (id !== S.cur) { stopPlay(); stopAnim(); KEY_HOW_OPEN = null; S.cur = id; S.sol = 0;" }
File.write("template.html", t)
puts "ok"
