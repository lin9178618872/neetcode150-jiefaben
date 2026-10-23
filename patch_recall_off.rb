# One-off patch: code is shown by default (the veil is opt-in). A new key so the change takes effect now.
t = File.read("template.html", encoding: "utf-8")
[
  ["S.recall = ls.get('recall', true) !== false;", "S.recall = ls.get('recall2', false) === true;"],
  ["S.recall = e.target.checked; ls.set('recall', S.recall);", "S.recall = e.target.checked; ls.set('recall2', S.recall);"],
  ['<label class="switch" for="recall"><input type="checkbox" id="recall" checked> 先遮住代码</label>',
   '<label class="switch" for="recall"><input type="checkbox" id="recall"> 先遮住代码</label>']
].each do |a, b|
  raise "not found: #{a[0, 50]}" unless t.include?(a)
  t.sub!(a) { b }
end
File.write("template.html", t)
puts "patched"
