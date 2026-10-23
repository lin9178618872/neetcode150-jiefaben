# One-off patch: when the search finds nothing here, point at matches in the other list
t = File.read("template.html", encoding: "utf-8")
a = "  $('#list').innerHTML = html || '<p class=\"empty\">没有符合条件的题目。换个筛选条件试试。</p>';"
raise "anchor not found" unless t.include?(a)
b = <<~'JS'.chomp
  $('#list').innerHTML = html || emptyHTML();
JS
t.sub!(a) { b }

a2 = "function renderList(){"
b2 = <<~'JS'
function otherHits(){
  const other = S.list === 'nc' ? 'carl' : 'nc';
  const saved = S.list;
  S.list = other;
  const hits = LISTS[other].items.filter(matches);
  S.list = saved;
  return {other: other, hits: hits};
}
function emptyHTML(){
  const o = otherHits();
  if (!o.hits.length) return '<p class="empty">没有符合条件的题目。换个筛选条件试试。</p>';
  return '<p class="empty">这个题单里没有匹配的题。<br>「' + esc(LISTS[o.other].label) + '」里有 ' + o.hits.length + ' 道：<br>' +
    o.hits.slice(0, 6).map(p => '<a href="#/' + p.id + '">' + (p.n ? '#' + esc(p.n) + ' ' : '') + esc(p.name) + '</a>').join('<br>') +
    (o.hits.length > 6 ? '<br>……' : '') + '</p>';
}
function renderList(){
JS
raise "renderList not found" unless t.include?(a2)
t.sub!(a2) { b2 }

a3 = ".empty{padding:32px 12px;color:var(--muted);font-size:14px;text-align:center}"
raise "css anchor not found" unless t.include?(a3)
t.sub!(a3) { a3 + "\n.empty a{color:var(--accent);text-decoration:none;font-weight:500;line-height:2}\n.empty a:hover{text-decoration:underline}" }

File.write("template.html", t)
puts "patched"
