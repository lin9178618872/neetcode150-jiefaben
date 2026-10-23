b = File.read("build.rb", encoding: "utf-8")
anchor = "data.concat(extra)\n"
raise "anchor missing" unless b.include?(anchor)
add = <<'R'

# the 小学生版 line explanations (explain_kid/<id>.json) replace the old ones on each problem's main solution;
# the old ones stay in explain/ and newprobs.json
kid_n = 0
data.each do |p|
  f = "explain_kid/#{p['id']}.json"
  next unless File.exist?(f)
  pys = p["sols"].select { |s| s["l"] == "py" }
  next if pys.empty?
  target = p["src"] == "carl" ? pys.first : pys.max_by { |s| [s["d2"].to_s, s["d"].to_s] }
  j = JSON.parse(File.read(f, encoding: "utf-8"))
  lines = j["lines"] || {}
  target["ex"] = target["c"].split("\n", -1).each_index.map { |k| (lines[(k + 1).to_s] || "").strip }
  target["idea"] = j["idea"].to_s.strip unless j["idea"].to_s.strip.empty?
  kid_n += 1
end
puts "kid explanations: #{kid_n}"
R
b.sub!(anchor) { anchor + add }
File.write("build.rb", b)
puts "build.rb updated"
