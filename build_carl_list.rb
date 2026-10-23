# Build the "代码随想录 problems you haven't done" list: numbers + titles are facts, no code copied.
require "json"

tmp = ENV["TMPDIR"]
carl = File.readlines("#{tmp}/carl.txt", encoding: "utf-8").map(&:strip).reject(&:empty?)
lc = JSON.parse(File.read("#{tmp}/lcall.json", encoding: "utf-8"))["stat_status_pairs"]

index = {}
lc.each do |e|
  st = e["stat"]
  index[st["frontend_question_id"]] = {
    "slug" => st["question__title_slug"],
    "title" => st["question__title"],
    "paid" => e["paid_only"],
    "diff" => {1 => "Easy", 2 => "Medium", 3 => "Hard"}[e["difficulty"]["level"]]
  }
end

mine = {}
exts = JSON.parse(File.read("ext.json", encoding: "utf-8"))
JSON.parse(File.read("data_sorted.json", encoding: "utf-8")).each do |p|
  e = exts[p["id"]]
  mine[e["n"].to_i] = p if e && e["n"]
end

rows, unknown, dup = [], [], []
carl.each do |name|
  num = name[0, 4].to_i
  cn = name.split(".", 2)[1]
  info = index[num]
  (unknown << name; next) unless info
  if mine[num]
    dup << num
    next
  end
  rows << {"num" => num, "cn" => cn, "title" => info["title"], "slug" => info["slug"],
           "diff" => info["diff"], "paid" => info["paid"], "file" => name}
end

rows.sort_by! { |r| r["num"] }
File.write("carl_todo.json", JSON.pretty_generate(rows))
puts "代码随想录 numbered problems: #{carl.size}"
puts "already in your 150: #{dup.size}"
puts "new for you: #{rows.size}  (付费题 #{rows.count { |r| r['paid'] }})"
puts "not found on LeetCode: #{unknown.inspect}" unless unknown.empty?
puts "difficulty: " + rows.group_by { |r| r["diff"] }.map { |k, v| "#{k} #{v.size}" }.join(", ")
