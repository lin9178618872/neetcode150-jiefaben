# One-off patch: put the animation panel beside the code (right side) on wide screens
t = File.read("template.html", encoding: "utf-8")
def rep!(t, a, b)
  raise "not found: #{a[0, 80]}" unless t.include?(a)
  t.sub!(a) { b }
end

CSS = <<~'CSS'
@media (min-width:1180px){
  .sheet.wide{max-width:1320px}
  .sols.anim-on{display:grid;grid-template-columns:minmax(0,1.25fr) minmax(320px,1fr);align-items:start}
  .sols.anim-on > .sols-h,
  .sols.anim-on > .tabs,
  .sols.anim-on > .sol-meta,
  .sols.anim-on > .play-bar{grid-column:1 / -1}
  .sols.anim-on > .code-wrap{grid-column:1;border-right:1px solid var(--code-line)}
  .sols.anim-on > .anim{grid-column:2;border-top:0;position:sticky;top:0;max-height:min(78vh,720px);overflow:auto}
  .sols.anim-on .anim-bar{gap:6px 8px}
}
CSS
rep!(t, ".anim{border-top:1px solid var(--code-line);", CSS + ".anim{border-top:1px solid var(--code-line);")

# side-by-side only while the animation is on
rep!(t, "function renderAnim(){\n  const el = $('#anim'); if (!el || !ANIM.on || !ANIM.tr) return;\n  el.hidden = false;",
        "function animLayout(on){\n" \
        "  const card = document.querySelector('#detail .sols'), sheet = document.querySelector('#detail .sheet');\n" \
        "  if (card) card.classList.toggle('anim-on', !!on);\n" \
        "  if (sheet) sheet.classList.toggle('wide', !!on);\n" \
        "}\n" \
        "function renderAnim(){\n  const el = $('#anim'); if (!el || !ANIM.on || !ANIM.tr) return;\n  el.hidden = false;\n  animLayout(true);")
rep!(t, "  clearPlayMark();\n  setScoped();\n  const el = $('#anim'); if (el) { el.hidden = true; el.innerHTML = ''; }",
        "  clearPlayMark();\n  setScoped();\n  animLayout(false);\n  const el = $('#anim'); if (el) { el.hidden = true; el.innerHTML = ''; }")

File.write("template.html", t)
puts "patched"
