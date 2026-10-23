b = File.read("build.rb", encoding: "utf-8")
old1 = '  target["key"] = keys.map { |k| {"l" => k["l"], "why" => k["why"].to_s.strip} }' + "\n"
raise "missing key map" unless b.include?(old1)
b.sub!(old1) { '  target["key"] = keys.map { |k| h = {"l" => k["l"], "why" => k["why"].to_s.strip}; pt = pat_of["#{p["id"]}#" + k["l"].to_s]; h["p"] = pt if pt; h }' + "\n" }
old2 = "kl_code = File.exist?(\"keyline_all.json\")"
raise "missing kl_code" unless b.include?(old2)
b.sub!(old2) { "# which shared trick each key line uses (keypat/assign.json: \"<id>#<line>\" => trick id)\npat_of = File.exist?(\"keypat/assign.json\") ? JSON.parse(File.read(\"keypat/assign.json\", encoding: \"utf-8\")) : {}\npats_json = (File.exist?(\"keypat/patterns.json\") ? File.read(\"keypat/patterns.json\", encoding: \"utf-8\") : \"{}\").then { |s| JSON.generate(JSON.parse(s)).gsub(\"</\", \"<\\\\/\") }\n" + old2 }
old3 = '.sub("__BTRACES__") { btraces_json }'
raise "missing sub" unless b.include?(old3)
b.sub!(old3) { old3 + '.sub("__PATS__") { pats_json }' }
File.write("build.rb", b)
puts "build.rb updated"
