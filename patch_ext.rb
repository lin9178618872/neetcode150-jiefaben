# One-off patch: "做完这题，接着刷" — LeetCode's similar problems for every problem
t = File.read("template.html", encoding: "utf-8")
def rep!(t, a, b)
  raise "not found: #{a[0, 80]}" unless t.include?(a)
  t.sub!(a) { b }
end

CSS = <<~'CSS'
.next{display:grid;gap:10px;padding:14px 16px;border:1px solid var(--line);border-radius:14px;background:var(--surface)}
.next-h{display:flex;flex-wrap:wrap;align-items:baseline;justify-content:space-between;gap:4px 12px}
.next-h h3{margin:0;font:600 14px/1.3 var(--sans)}
.next-h .sub{font-size:12px;color:var(--faint)}
.next ol{list-style:none;margin:0;padding:0;display:grid;gap:6px}
.next li{display:flex;flex-wrap:wrap;align-items:center;gap:8px;padding:6px 8px;border-radius:8px}
.next li:hover{background:var(--surface-2)}
.next .d{font:600 11px/1 var(--mono);width:16px;text-align:center;flex:none}
.next a.t{color:var(--ink);text-decoration:none;font-size:14px}
.next a.t:hover{color:var(--accent);text-decoration:underline}
.next .done{margin-left:auto;font-size:12px;color:var(--got);text-decoration:none;white-space:nowrap}
.next .done:hover{text-decoration:underline}
.next .lc{margin-left:auto;font-size:12px;color:var(--accent);text-decoration:none;white-space:nowrap}
.next .empty{font-size:13px;color:var(--muted)}
CSS
rep!(t, ".ask{background:var(--surface);", CSS + ".ask{background:var(--surface);")

# LeetCode number next to the links
rep!(t, %q{'<span class="links"><a href="https://neetcode.io/problems/' + p.id + '/question" target="_blank" rel="noopener">NeetCode ↗</a>' +
        (p.lc ? '<a href="' + esc(p.lc) + '" target="_blank" rel="noopener">LeetCode ↗</a>' : '') + '</span>'},
        %q{'<span class="links"><a href="https://neetcode.io/problems/' + p.id + '/question" target="_blank" rel="noopener">NeetCode ↗</a>' +
        (p.lc ? '<a href="' + esc(p.lc) + '" target="_blank" rel="noopener">LeetCode' + (p.n ? ' #' + esc(p.n) : '') + ' ↗</a>' : '') + '</span>'})

# the section itself, between the solution card and 问 Claude
rep!(t, %q{'<section class="ask" id="ask" hidden aria-label="问 Claude">' +},
        %q{nextHTML(p) +
'<section class="ask" id="ask" hidden aria-label="问 Claude">' +})

NEXT_JS = <<~'JS'
/* ---------- 做完这题，接着刷（LeetCode 相似题） ---------- */
const DIFF_EN = {Easy: '简单', Medium: '中等', Hard: '困难'};
function nextHTML(p){
  const list = (p.ext || []).slice(0, 10);
  const rows = list.map(x => {
    const d = x.d || 'Medium';
    return '<li><span class="d d-' + d + '" title="' + (DIFF_EN[d] || d) + '">' + d[0] + '</span>' +
      '<a class="t" href="https://leetcode.com/problems/' + esc(x.s) + '/" target="_blank" rel="noopener">' + esc(x.t) + '</a>' +
      (x.done ? '<a class="done" href="#/' + esc(x.done) + '">✓ 你在 150 里做过</a>' : '<a class="lc" href="https://leetcode.com/problems/' + esc(x.s) + '/" target="_blank" rel="noopener">去 LeetCode ↗</a>') +
      '</li>';
  }).join('');
  const fresh = list.filter(x => !x.done).length;
  return '<section class="next" aria-label="扩展练习">' +
    '<div class="next-h"><h3>做完这题，接着刷</h3><span class="sub">' +
      (list.length ? 'LeetCode 上的相似题 · ' + fresh + ' 道还没做过' : '') + '</span></div>' +
    (rows ? '<ol>' + rows + '</ol>'
          : '<p class="empty">LeetCode 没有给这题推荐相似题。可以从同一分类里挑一道没掌握的接着练。</p>') +
    '</section>';
}
JS
rep!(t, "/* ---------- 运行动画（回放录好的真实运行过程） ---------- */", NEXT_JS + "\n/* ---------- 运行动画（回放录好的真实运行过程） ---------- */")

File.write("template.html", t)
puts "patched"
