b = File.read("build.rb", encoding: "utf-8")
anchor = "data.concat(extra)\n"
raise "anchor missing" unless b.include?(anchor)
add = <<'R'
# the third list, 「接着刷」: unsolved 「做完这题，接着刷」 problems with reference solutions (make_ext_set.py)
ext_set = File.exist?("ext3/newset.json") ? JSON.parse(File.read("ext3/newset.json", encoding: "utf-8")) : []
data.concat(ext_set)
puts "接着刷 problems: #{ext_set.size}"
# every 「做完这题，接着刷」 item: done in your 150 / has a page in one of the lists / needs LeetCode Premium
slug_of = ->(p) { p["lc"].to_s[%r{problems/([^/]+)}, 1] }
nc_by_slug, page_by_slug = {}, {}
data.each do |p|
  s = slug_of.(p) or next
  if p["src"] == "nc" then nc_by_slug[s] = p["id"] else page_by_slug[s] = p["id"] end
end
paid = {}
if File.exist?("ext3/lc_all.json")
  JSON.parse(File.read("ext3/lc_all.json", encoding: "utf-8"))["stat_status_pairs"].each { |x| paid[x["stat"]["question__title_slug"]] = true if x["paid_only"] }
end
data.each do |p|
  (p["ext"] || []).each do |x|
    x["done"] = nc_by_slug[x["s"]] if nc_by_slug[x["s"]]
    x["go"] = page_by_slug[x["s"]] if page_by_slug[x["s"]] && !x["done"]
    x["paid"] = true if paid[x["s"]]
  end
end
R
b.sub!(anchor) { anchor + add }
File.write("build.rb", b)
puts "build.rb updated"
