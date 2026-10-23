# A compact index of all 261 problems (number, title, category, and the solution's idea) for mapping work.
require "json"

rows = []
ext = JSON.parse(File.read("ext.json", encoding: "utf-8"))
JSON.parse(File.read("data_sorted.json", encoding: "utf-8")).each do |p|
  py = p["sols"].select { |s| s["l"] == "py" }.max_by { |s| [s["d2"].to_s, s["d"].to_s] }
  f = "explain/#{p['id']}__#{p['sols'].index(py)}.json" if py
  idea = (f && File.exist?(f)) ? JSON.parse(File.read(f, encoding: "utf-8"))["idea"].to_s : ""
  rows << {"n" => (ext[p["id"]] || {})["n"], "name" => p["name"], "cat" => p["cat"], "src" => "NeetCode150",
           "diff" => p["diff"], "idea" => idea[0, 160]}
end
JSON.parse(File.read("newprobs.json", encoding: "utf-8")).each do |p|
  rows << {"n" => p["n"], "name" => p["name"], "cn" => p["cn"], "cat" => p["cat"], "src" => "代码随想录",
           "diff" => p["diff"], "idea" => p["sols"][0]["idea"].to_s[0, 160]}
end
rows = rows.select { |r| r["n"] }.sort_by { |r| r["n"].to_i }
File.write("problems_index.json", JSON.pretty_generate(rows))

File.open("problems_index.txt", "w:utf-8") do |f|
  rows.each { |r| f.puts "#{r['n']}\t#{r['name']}#{r['cn'] ? '（' + r['cn'] + '）' : ''}\t#{r['cat']}\t#{r['src']}\t#{r['idea']}" }
end
puts "索引 #{rows.size} 题 → problems_index.json / problems_index.txt"
