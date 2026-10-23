# Write a plain-text list of both catalogs, keyed by LeetCode number.
require "json"

CN = {"Easy" => "简单", "Medium" => "中等", "Hard" => "困难"}
nc = JSON.parse(File.read("data_sorted.json", encoding: "utf-8"))
ext = JSON.parse(File.read("ext.json", encoding: "utf-8"))
carl = JSON.parse(File.read("newprobs.json", encoding: "utf-8"))

File.open("题号清单.md", "w:utf-8") do |f|
  f.puts "# 解法本题号清单（按 LeetCode 题号）"
  f.puts
  f.puts "## 一、NeetCode 150（你自己的解法）"
  nc.group_by { |p| p["cat"] }.each do |cat, ps|
    f.puts
    f.puts "### #{cat}（#{ps.size}）"
    f.puts
    ps.each do |p|
      n = (ext[p["id"]] || {})["n"]
      f.puts "- **#{n || '—'}** #{p['name']} · #{CN[p['diff']]} · #{p['lc']}"
    end
  end

  f.puts
  f.puts "## 二、代码随想录新增 #{carl.size} 题（参考解法由 Claude 写，题单来自 https://github.com/youngyangyang04/leetcode-master）"
  carl.group_by { |p| p["cat"] }.each do |cat, ps|
    f.puts
    f.puts "### #{cat}（#{ps.size}）"
    f.puts
    ps.each { |p| f.puts "- **#{p['n']}** #{p['name']}（#{p['cn']}）· #{CN[p['diff']]} · #{p['lc']}" }
  end
end
puts "题号清单.md 已生成（#{nc.size} + #{carl.size} 题）"
