src = open('build.rb', encoding='utf-8').read()
anchor = 'puts "kid explanations: #{kid_n}"\n'
assert src.count(anchor) == 1
block = anchor + '''# the older Python versions of each NeetCode problem (tabs 第 2 版…): explain_kid/<id>__<solution index>.json
kid_old = 0
data.each do |p|
  next unless p["src"] == "nc"
  p["sols"].each_with_index do |s, i|
    f = "explain_kid/#{p['id']}__#{i}.json"
    next unless s["l"] == "py" && File.exist?(f)
    j = JSON.parse(File.read(f, encoding: "utf-8"))
    lines = j["lines"] || {}
    s["ex"] = s["c"].split("\\n", -1).each_index.map { |k| (lines[(k + 1).to_s] || "").strip }
    s["idea"] = j["idea"].to_s.strip unless j["idea"].to_s.strip.empty?
    kid_old += 1
  end
end
puts "kid explanations (older versions): #{kid_old}"
'''
open('build.rb', 'w', encoding='utf-8').write(src.replace(anchor, block))
print('patched')
