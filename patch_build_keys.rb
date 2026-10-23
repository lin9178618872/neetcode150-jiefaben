b = File.read("build.rb", encoding: "utf-8")
anchor = "json = JSON.generate(data).gsub(\"</\", \"<\\\\/\")\n"
raise "anchor missing" unless b.include?(anchor)
add = <<'R'
# attach the key lines (the 1-3 lines that carry the idea) to the same solution as the skeleton
kl_code = File.exist?("keyline_all.json") ? JSON.parse(File.read("keyline_all.json", encoding: "utf-8")).to_h { |r| [r["id"], r["code"]] } : {}
keyed = 0
key_skipped = []
data.each do |p|
  f = "keylines/#{p['id']}.json"
  next unless File.exist?(f)
  pys = p["sols"].select { |s| s["l"] == "py" }
  next if pys.empty?
  target = p["src"] == "carl" ? pys.first : pys.max_by { |s| [s["d2"].to_s, s["d"].to_s] }
  if kl_code[p["id"]] != target["c"]
    key_skipped << p["id"]
    next
  end
  lines = target["c"].split("\n", -1)
  kj = JSON.parse(File.read(f, encoding: "utf-8"))
  keys = (kj["key"] || []).select { |k| k["l"].is_a?(Integer) && k["l"].between?(1, lines.size) && !lines[k["l"] - 1].strip.empty? }
  next if keys.empty?
  target["key"] = keys.map { |k| {"l" => k["l"], "why" => k["why"].to_s.strip} }
  target["keysum"] = kj["summary"].to_s.strip
  keyed += 1
end
puts "key lines: #{keyed}" + (key_skipped.empty? ? "" : "; skipped (code changed): #{key_skipped.join(', ')}")

R
b.sub!(anchor) { add + anchor }
File.write("build.rb", b)
puts "build.rb updated"
