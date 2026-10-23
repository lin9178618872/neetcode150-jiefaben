# Split the 114 new problems into batches for the solution writers.
require "json"

todo = JSON.parse(File.read("carl_todo.json", encoding: "utf-8"))
n = 10
per = (todo.size.to_f / n).ceil
Dir.mkdir("newsol") unless Dir.exist?("newsol")
Dir.mkdir("newsol_in") unless Dir.exist?("newsol_in")

todo.each_slice(per).with_index do |rows, i|
  b = i + 1
  File.write("newsol_in/batch_#{b}.json", JSON.pretty_generate(rows))
  txt = rows.map do |r|
    [
      "=== SLUG: #{r['slug']}",
      "LeetCode ##{r['num']} · #{r['title']}（#{r['cn']}）· #{r['diff']}",
      "分类：#{r['cat']}",
      "题目链接：https://leetcode.com/problems/#{r['slug']}/",
      ""
    ].join("\n")
  end.join("\n")
  File.write("newsol_in/batch_#{b}.txt", txt)
  puts "batch_#{b}: #{rows.size} 题（#{rows.first['slug']} .. #{rows.last['slug']}）"
end
