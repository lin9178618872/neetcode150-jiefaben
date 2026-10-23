# One-off patch: make Claude Sonnet 5 the default model for the offline Claude API provider
t = File.read("template.html", encoding: "utf-8")
[
  ["'claude-opus-5':     {name: 'Opus 5',     group: 'main', price: '$5 / $25',  note: '默认',",
   "'claude-opus-5':     {name: 'Opus 5',     group: 'main', price: '$5 / $25',  note: '更强',"],
  ["'claude-sonnet-5':   {name: 'Sonnet 5',   group: 'main', price: '$2 / $10',  note: '快又好，便宜',",
   "'claude-sonnet-5':   {name: 'Sonnet 5',   group: 'main', price: '$2 / $10',  note: '默认，快又好，便宜',"],
  ["anthropic: Object.assign({model: 'claude-opus-5', key: '', remember: true, fast: false}",
   "anthropic: Object.assign({model: 'claude-sonnet-5', key: '', remember: true, fast: false}"],
  ["$('#cfgModel').value = AMODEL[CFG.anthropic.model] ? CFG.anthropic.model : 'claude-opus-5';",
   "$('#cfgModel').value = AMODEL[CFG.anthropic.model] ? CFG.anthropic.model : 'claude-sonnet-5';"]
].each do |a, b|
  raise "not found: #{a[0, 60]}" unless t.include?(a)
  t.sub!(a) { b }
end
File.write("template.html", t)
puts "patched"
