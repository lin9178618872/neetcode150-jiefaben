# One-off patch: a per-problem 骨架 button — structure of your own solution, details masked
t = File.read("template.html", encoding: "utf-8")
def rep!(t, a, b)
  raise "not found: #{a[0, 90]}" unless t.include?(a)
  t.sub!(a) { b }
end

CSS = <<~'CSS'
.skel{padding:10px 0 14px}
.skel-tip{display:flex;flex-wrap:wrap;gap:6px 10px;align-items:baseline;margin:0 0 8px;padding:0 18px;font-size:12.5px;color:var(--muted)}
.skel-tip b{color:var(--accent);font-weight:600}
.sk-row{display:grid;grid-template-columns:2.8em minmax(0,1fr);column-gap:16px;align-items:baseline;padding:3px 18px 3px 0}
.sk-n{font:400 11px/1.7 var(--mono);color:var(--faint);text-align:right;user-select:none}
.sk-t{margin:0;font:500 13.5px/1.7 var(--mono);color:var(--ink);white-space:pre-wrap;overflow-wrap:anywhere;tab-size:4}
.sk-row.h .sk-t{color:var(--faint);font-weight:400}
.sk-row.h .sk-t code{opacity:.75}
.sk-row:hover{background:var(--surface)}
CSS
rep!(t, ".xl{padding:8px 0 16px}", CSS + ".xl{padding:8px 0 16px}")

# the button, next to 运行动画 / 播放讲解
rep!(t, "    (s.tr ? '<button type=\"button\" id=\"animBtn\">▶ 运行动画</button>' : '') +",
        "    (Array.isArray(s.sk) ? '<button type=\"button\" id=\"skelBtn\" aria-pressed=\"' + S.skel + '\">' + (S.skel ? '看完整代码' : '只看骨架') + '</button>' : '') +\n" \
        "    (s.tr ? '<button type=\"button\" id=\"animBtn\">▶ 运行动画</button>' : '') +")
rep!(t, "  const ab2 = $('#animBtn'); if (ab2) ab2.onclick = () => (ANIM.on ? stopAnim() : startAnim());",
        "  const sb = $('#skelBtn'); if (sb) sb.onclick = toggleSkel;\n" \
        "  const ab2 = $('#animBtn'); if (ab2) ab2.onclick = () => (ANIM.on ? stopAnim() : startAnim());")

# render the skeleton instead of the code when it is on
rep!(t, "  body += (hasEx && S.explain) ? explained(s) : '<pre class=\"plain\"><code id=\"code\">' + highlight(s) + '</code></pre>';",
        "  if (S.skel && Array.isArray(s.sk)) body += skeletonHTML(s);\n" \
        "  else body += (hasEx && S.explain) ? explained(s) : '<pre class=\"plain\"><code id=\"code\">' + highlight(s) + '</code></pre>';")

SKEL_JS = <<~'JS'
function skeletonHTML(s){
  const kept = s.sk.filter(x => !x.h).length, masked = s.sk.length - kept;
  return '<div class="skel">' +
    '<p class="skel-tip"><b>骨架模式</b>只留下结构：<code>def</code> / 循环 / 判断 / <code>return</code>。' +
    '灰色的 … 是被遮住的细节（' + masked + ' 行），先自己回想它写了什么，再切回完整代码对照。</p>' +
    s.sk.map(x => '<div class="sk-row' + (x.h ? ' h' : '') + '"><span class="sk-n">' + x.l + '</span>' +
      '<pre class="sk-t"><code>' + hlLine(x.t, s.l) + '</code></pre></div>').join('') +
  '</div>';
}
function toggleSkel(){
  S.skel = !S.skel;
  ls.set('skel', S.skel);
  if (S.skel) { stopPlay(); stopAnim(); }
  renderSol();
}
JS
rep!(t, "function toggleExplain(){", SKEL_JS + "function toggleExplain(){")

# state + keyboard + the other players turn it off
rep!(t, "S.hideEx = ls.get('hideEx', false) === true;", "S.hideEx = ls.get('hideEx', false) === true;\nS.skel = ls.get('skel', false) === true;")
rep!(t, "function startPlay(){\n  const p = curP(); if (!p) return;\n  stopAnim();",
        "function startPlay(){\n  const p = curP(); if (!p) return;\n  stopAnim();\n  if (S.skel) { S.skel = false; ls.set('skel', false); }")
rep!(t, "  ANIM.on = true; ANIM.tr = tr; ANIM.i = 0; ANIM.playing = true; ANIM.order = [];",
        "  if (S.skel) { S.skel = false; ls.set('skel', false); }\n  ANIM.on = true; ANIM.tr = tr; ANIM.i = 0; ANIM.playing = true; ANIM.order = [];")
rep!(t, "  else if ((k === 'c' || k === 'C') && detailShown) copyCode();",
        "  else if ((k === 's' || k === 'S') && detailShown) toggleSkel();\n" \
        "  else if ((k === 'c' || k === 'C') && detailShown) copyCode();")
rep!(t, "<span><kbd>C</kbd> 复制代码</span>", "<span><kbd>S</kbd> 骨架</span><span><kbd>C</kbd> 复制代码</span>")

File.write("template.html", t)
puts "patched"
