b = File.read("build.rb", encoding: "utf-8")
def rep!(b, a, c)
  raise "missing: #{a[0, 80]}" unless b.include?(a)
  b.sub!(a) { c }
end
ANIM = <<'R'
ext_tr = File.exist?("ext3/traces.json") ? JSON.parse(File.read("ext3/traces.json", encoding: "utf-8")) : {}
ext_set.each { |p| t = ext_tr[p["id"]]; p["sols"][0]["tr"] = t if t }
puts "接着刷 animations: #{ext_set.count { |p| p["sols"][0]["tr"] }}"
data.concat(ext_set)
R
rep!(b, "data.concat(ext_set)\n", ANIM)
KL = <<'R'
data.each { |p| kl_code[p["id"]] = p["sols"][0]["c"] if p["src"] == "ext" }
pat_ids = JSON.parse(pats_json.gsub("<\\/", "</")).keys
keyed = 0
key_skipped = []
R
rep!(b, "keyed = 0\nkey_skipped = []\n", KL)
rep!(b, 'pt = pat_of["#{p["id"]}#" + k["l"].to_s]',
        'pt = (pat_ids.include?(k["p"]) ? k["p"] : nil) || pat_of["#{p["id"]}#" + k["l"].to_s]')
File.write("build.rb", b)
puts "build.rb updated"
