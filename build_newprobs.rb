# Assemble the 代码随想录 extra problems into page data (my own solutions + explanations + traces).
require "json"

todo = JSON.parse(File.read("carl_todo.json", encoding: "utf-8"))
traces = JSON.parse(File.read("traces_new.json", encoding: "utf-8"))
mine_slugs = {}
JSON.parse(File.read("data_sorted.json", encoding: "utf-8")).each do |p|
  mine_slugs[p["lc"].to_s.sub("https://leetcode.com/problems/", "").sub(%r{/$}, "")] = p["id"]
end

seen, out, missing = {}, [], []
todo.each do |r|
  slug = r["slug"]
  next if seen[slug]                      # the repo lists a few problems twice
  seen[slug] = true
  f = "newsol/#{slug}.json"
  (missing << slug; next) unless File.exist?(f)
  sj = JSON.parse(File.read(f, encoding: "utf-8"))
  code = sj["code"]
  lines = sj["lines"] || {}
  ex = code.split("\n", -1).each_index.map { |i| (lines[(i + 1).to_s] || "").strip }

  sims = []
  ef = "ext_raw_new/#{slug}.json"
  if File.exist?(ef)
    q = (JSON.parse(File.read(ef, encoding: "utf-8"))["data"] || {})["question"] || {}
    sims = (q["similarQuestionList"] || []).map do |s|
      {"t" => s["title"], "s" => s["titleSlug"], "d" => s["difficulty"], "done" => mine_slugs[s["titleSlug"]]}.compact
    end
  end

  sol = {"l" => "py", "d" => "", "d2" => "", "n" => 1, "ms" => nil,
         "c" => code, "ex" => ex, "idea" => sj["idea"].to_s, "cx" => sj["cx"].to_s, "mine" => false}
  tr = traces[slug]
  sol["tr"] = tr if tr && tr["steps"] && !tr["steps"].empty?

  out << {
    "id" => "carl-#{slug}", "src" => "carl",
    "name" => r["title"], "cn" => r["cn"], "cat" => r["cat"],
    "diff" => r["diff"], "n" => r["num"].to_s,
    "lc" => "https://leetcode.com/problems/#{slug}/",
    "carl" => "https://github.com/youngyangyang04/leetcode-master/blob/master/problems/#{r['file']}.md",
    "topics" => (r["tags"] || []), "rec" => "",
    "sols" => [sol], "ext" => sims
  }
end

File.write("newprobs.json", JSON.generate(out))
puts "组装 #{out.size} 题（去重后），缺解法 #{missing.size} #{missing.first(5).inspect}"
puts "带动画 #{out.count { |p| p['sols'][0]['tr'] }} 题，带相似题 #{out.count { |p| !p['ext'].empty? }} 题"
puts "分类: " + out.group_by { |p| p["cat"] }.map { |k, v| "#{k} #{v.size}" }.join(", ")
