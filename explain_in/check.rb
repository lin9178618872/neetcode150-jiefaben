# usage: ruby -Eutf-8 -rjson explain_in/check.rb explain_in/batch_N.json
b = JSON.parse(File.read(ARGV[0], encoding: "utf-8"))
bad = []
b.each do |x|
  f = "explain/#{x["key"]}.json"
  unless File.exist?(f) then bad << "#{x["key"]}: file missing"; next end
  begin
    j = JSON.parse(File.read(f, encoding: "utf-8"))
  rescue => e
    bad << "#{x["key"]}: invalid JSON (#{e.message[0, 100]})"; next
  end
  need = x["code"].split("\n", -1).each_with_index.select { |l, _| l =~ /\S/ }.map { |_, i| (i + 1).to_s }
  have = (j["lines"] || {}).select { |_, v| v.to_s.strip != "" }.keys
  miss = need - have
  bad << "#{x["key"]}: missing explanations for lines #{miss.join(",")}" unless miss.empty?
  bad << "#{x["key"]}: empty idea" if j["idea"].to_s.strip.empty?
  bad << "#{x["key"]}: empty cx" if j["cx"].to_s.strip.empty?
  bad << "#{x["key"]}: key field mismatch" if j["key"] != x["key"]
end
puts bad.empty? ? "ALL OK: #{b.size} solutions" : bad
