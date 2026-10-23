t = File.read("template.html", encoding: "utf-8")
a = "'<span>按 NeetCode 的 Example 1 运行</span>'"
raise "missing" unless t.include?(a)
t.sub!(a) { "'<span>按 ' + (curP().src === 'ext' ? 'LeetCode' : 'NeetCode') + ' 的 Example 1 运行</span>'" }
File.write("template.html", t)
puts "template updated"
