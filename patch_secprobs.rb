# One-off patch: show, under each teaching point, the exact problems that use it
t = File.read("template.html", encoding: "utf-8")
def rep!(t, a, b)
  raise "not found: #{a[0, 90]}" unless t.include?(a)
  t.sub!(a) { b }
end

CSS = <<~'CSS'
.sec-probs{display:grid;gap:5px;border-top:1px dashed var(--line);padding-top:9px}
.sec-probs>.lbl{font:600 10.5px/1 var(--sans);letter-spacing:.06em;color:var(--accent)}
.sp-row{display:flex;flex-wrap:wrap;align-items:baseline;gap:6px;text-decoration:none;color:var(--ink);font-size:13px;padding:3px 6px;border-radius:7px}
.sp-row:hover{background:var(--surface-2)}
.sp-row b{font:600 11px/1.4 var(--mono);color:var(--faint)}
.sp-row .nm{font-weight:500}
.sp-row .cn{color:var(--faint);font-size:12.5px}
.sp-row i{font-style:normal;color:var(--muted);font-size:12.5px}
.sp-row i::before{content:"— ";color:var(--line)}
.sp-row:hover .nm{color:var(--accent)}
CSS
rep!(t, ".mod-probs{border:1px solid var(--line);", CSS + ".mod-probs{border:1px solid var(--line);")

rep!(t, "function probChips(nums){", <<~'JS'.chomp + "\nfunction probChips(nums){")
function secProbsHTML(sec){
  const list = sec.probs || [];
  if (!list.length) return '';
  const rows = list.map(x => {
    const p = byNum.get(String(x.n));
    const why = x.why ? '<i>' + esc(x.why) + '</i>' : '';
    if (!p) return '<a class="sp-row" href="https://leetcode.com/problemset/?search=' + esc(x.n) + '" target="_blank" rel="noopener"><b>' + esc(x.n) + '</b>' + why + '</a>';
    return '<a class="sp-row" href="#/' + p.id + '"><span class="dot s-' + statusOf(p.id) + '" title="' + ST_CN[statusOf(p.id)] + '"></span>' +
      '<b>' + esc(x.n) + '</b><span class="nm">' + esc(p.name) + '</span>' +
      (p.cn ? '<span class="cn">' + esc(p.cn) + '</span>' : '') + why + '</a>';
  }).join('');
  return '<div class="sec-probs"><span class="lbl">这一点用在这些题</span>' + rows + '</div>';
}
JS
rep!(t, "      '<div class=\"bs-sec\"><h4>' + esc(s.h) + '</h4>' + mdText(s.body) + codeHTML(m.id, si, s) + '</div>').join('') +",
        "      '<div class=\"bs-sec\"><h4>' + esc(s.h) + '</h4>' + mdText(s.body) + codeHTML(m.id, si, s) + secProbsHTML(s) + '</div>').join('') +")

File.write("template.html", t)
puts "patched"
