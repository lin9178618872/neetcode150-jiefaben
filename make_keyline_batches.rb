# Batches of "newest Python solution + its idea" for the key-line pickers.
require "json"

probs = []
ext = JSON.parse(File.read("ext.json", encoding: "utf-8"))
JSON.parse(File.read("data_sorted.json", encoding: "utf-8")).each do |p|
  pys = p["sols"].each_with_index.select { |s, _| s["l"] == "py" }
  next if pys.empty?
  s, idx = pys.max_by { |x, _| [x["d2"].to_s, x["d"].to_s] }
  f = "explain/#{p['id']}__#{idx}.json"
  idea = File.exist?(f) ? JSON.parse(File.read(f, encoding: "utf-8"))["idea"].to_s : ""
  probs << {"id" => p["id"], "n" => (ext[p["id"]] || {})["n"], "name" => p["name"], "cat" => p["cat"], "idea" => idea, "code" => s["c"]}
end
JSON.parse(File.read("newprobs.json", encoding: "utf-8")).each do |p|
  s = p["sols"][0]
  probs << {"id" => p["id"], "n" => p["n"], "name" => "#{p['name']}（#{p['cn']}）", "cat" => p["cat"], "idea" => s["idea"].to_s, "code" => s["c"]}
end

File.write("keyline_all.json", JSON.generate(probs))
per = (probs.size / 10.0).ceil
probs.each_slice(per).with_index do |rows, i|
  b = i + 1
  File.write("keyline_in/batch_#{b}.json", JSON.generate(rows.map { |r| {"id" => r["id"], "code" => r["code"]} }))
  txt = rows.map do |r|
    numbered = r["code"].split("\n", -1).each_with_index.map { |l, j| format("%3d| %s", j + 1, l) }.join("\n")
    "=== ID: #{r['id']}\nLeetCode ##{r['n']} · #{r['name']} · 分类：#{r['cat']}\n思路：#{r['idea']}\n#{numbered}\n"
  end.join("\n")
  File.write("keyline_in/batch_#{b}.txt", txt)
  puts "batch_#{b}: #{rows.size} 题"
end
puts "共 #{probs.size} 题"
