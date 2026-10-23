# Map each 代码随想录 problem file to its section in the repo's catalog (facts only: titles, numbers, order).
require "json"

readme = File.read("#{ENV['TMPDIR']}/carl_readme.md", encoding: "utf-8")
cat = nil
order = 0
cats = {}          # "problems/0001.两数之和.md" => {cat:, order:}
readme.each_line do |line|
  if (m = line.match(%r{<summary><b>(.+?)</b></summary>}))
    cat = m[1]
    next
  end
  line.scan(%r{\(\./problems/([^)]+?\.md)\)}) do |(path)|
    key = "problems/" + path
    next if cats[key] || cat.nil?
    cats[key] = {"cat" => cat, "order" => (order += 1)}
  end
end

todo = JSON.parse(File.read("carl_todo.json", encoding: "utf-8"))
missing = []
todo.each do |r|
  c = cats["problems/" + r["file"] + ".md"]
  if c
    r["cat"] = c["cat"]
    r["order"] = c["order"]
  else
    missing << r["file"]
    r["cat"] = "其他"
    r["order"] = 9999 + r["num"]
  end
end
todo.sort_by! { |r| r["order"] }
File.write("carl_todo.json", JSON.pretty_generate(todo))

puts "分类结果："
todo.group_by { |r| r["cat"] }.each { |k, v| puts "  #{k}: #{v.size}" }
puts "未在目录中找到分类: #{missing.size} #{missing.first(5).inspect}"
