# One-off patch: highlight the final answer in the animation
t = File.read("template.html", encoding: "utf-8")
def rep!(t, a, b)
  raise "not found: #{a[0, 80]}" unless t.include?(a)
  t.sub!(a) { b }
end

CSS = <<~'CSS'
.anim-h .ret{border:1px solid var(--got);background:var(--surface-2);color:var(--got);border-radius:6px;padding:2px 8px;font:600 12.5px/1.5 var(--mono)}
.anim-final{display:grid;gap:6px;padding:10px 12px;border:1.5px solid var(--got);border-radius:10px;background:var(--surface-2)}
.anim-final .lbl{font:600 11.5px/1 var(--sans);letter-spacing:.06em;color:var(--got)}
.anim-final.pop{animation:finalPop .5s ease}
@keyframes finalPop{from{transform:scale(.97);box-shadow:0 0 0 6px var(--accent-soft)}to{transform:scale(1);box-shadow:none}}
.vr .badge{margin-left:6px;font:600 10px/1 var(--sans);color:var(--got);border:1px solid var(--got);border-radius:4px;padding:2px 4px;vertical-align:1px}
.vr.isans{border-color:var(--got);background:var(--surface-2)}
CSS
rep!(t, ".anim-bar{display:flex;", CSS + ".anim-bar{display:flex;")

# answer-aware rendering
rep!(t, "function renderAnim(){", <<~'JS'.chomp + "\nfunction renderAnim(){")
function sameVal(a, b){
  try { return a !== undefined && b !== undefined && JSON.stringify(a) === JSON.stringify(b); } catch (e) { return false; }
}
JS

rep!(t, "  const varRow = n => '<div class=\"vr' + (n in changed ? ' hot' : '') + '\"><div class=\"vr-n\">' + esc(n) + '</div><div class=\"vr-v\">' + valueHTML(n, state[n], state) + '</div></div>';",
        "  const hasRet = tr.ret !== undefined && tr.ret !== null && !(tr.ret && tr.ret.__t === 'ops');\n" \
        "  const varRow = n => {\n" \
        "    const isAns = hasRet && sameVal(state[n], tr.ret);\n" \
        "    return '<div class=\"vr' + (n in changed ? ' hot' : '') + (isAns ? ' isans' : '') + '\">' +\n" \
        "      '<div class=\"vr-n\">' + esc(n) + (isAns ? '<span class=\"badge\">答案</span>' : '') + '</div>' +\n" \
        "      '<div class=\"vr-v\">' + valueHTML(n, state[n], state) + '</div></div>';\n" \
        "  };\n" \
        "  const atEnd = ANIM.i >= steps.length - 1;")

rep!(t, "      (tr.ret !== undefined && tr.ret !== null ? '<span>返回 <code>' + esc(shortVal(tr.ret)) + '</code></span>' : '') +",
        "      (tr.ret !== undefined && tr.ret !== null ? '<span>返回 <span class=\"ret\">' + esc(shortVal(tr.ret)) + '</span></span>' : '') +")

rep!(t, "    (st.op ? '<div class=\"anim-op\">▶ ' + esc(st.op) + '</div>' : '') +",
        "    (st.op ? '<div class=\"anim-op\">▶ ' + esc(st.op) + '</div>' : '') +\n" \
        "    (atEnd && tr.ret !== undefined && tr.ret !== null\n" \
        "      ? '<div class=\"anim-final pop\"><span class=\"lbl\">最终答案</span><div>' + valueHTML('__ret', tr.ret, state) + '</div></div>'\n" \
        "      : '') +")

File.write("template.html", t)
puts "patched"
