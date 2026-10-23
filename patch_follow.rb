# One-off patch: keep the page still while playing — scroll inside the code box only, with a follow toggle
t = File.read("template.html", encoding: "utf-8")
def rep!(t, a, b)
  raise "not found: #{a[0, 80]}" unless t.include?(a)
  t.sub!(a) { b }
end

rep!(t, ".code-body{min-height:140px}",
        ".code-body{min-height:140px}\n.code-body.scoped{max-height:min(62vh,560px);overflow:auto;scroll-behavior:smooth}")

# follow preference + a scroller that never moves the page
rep!(t, "const ANIM = {on: false,",
        "let FOLLOW = ls.get('follow', true) !== false;\n" \
        "function followRow(el){\n" \
        "  if (!FOLLOW || !el) return;\n" \
        "  const box = $('#codeBody');\n" \
        "  if (!box || box.scrollHeight <= box.clientHeight + 4) return;   // nothing to scroll inside\n" \
        "  const r = el.getBoundingClientRect(), b = box.getBoundingClientRect();\n" \
        "  if (r.top < b.top + 10) box.scrollTop -= (b.top + 10 - r.top);\n" \
        "  else if (r.bottom > b.bottom - 10) box.scrollTop += (r.bottom - (b.bottom - 10));\n" \
        "}\n" \
        "function setScoped(){\n" \
        "  const box = $('#codeBody');\n" \
        "  if (box) box.classList.toggle('scoped', !!(ANIM.on || PLAY.on));\n" \
        "}\n" \
        "const ANIM = {on: false,")

# use it instead of scrollIntoView (animation, narration, reveal-next)
rep!(t, "      row.scrollIntoView({block: 'nearest', behavior: 'smooth'});\n    }\n  }\n  renderAnim();",
        "      followRow(row);\n    }\n  }\n  renderAnim();")
rep!(t, "  el.scrollIntoView({block: 'center', behavior: 'smooth'});\n}", "  followRow(el);\n}")
rep!(t, "  revealEx(+row.dataset.line, true);\n  row.scrollIntoView({block: 'nearest', behavior: 'smooth'});",
        "  revealEx(+row.dataset.line, true);\n  followRow(row);")

# turn the code box into its own scroll area while something is playing
rep!(t, "  $('#codeWrap').classList.toggle('veiled', S.recall && !S.revealed);\n  $('#copyBtn').onclick = copyCode;",
        "  $('#codeWrap').classList.toggle('veiled', S.recall && !S.revealed);\n  setScoped();\n  $('#copyBtn').onclick = copyCode;")
rep!(t, "  ANIM.on = true; ANIM.tr = tr; ANIM.i = 0; ANIM.playing = true; ANIM.order = [];\n  renderSol();",
        "  ANIM.on = true; ANIM.tr = tr; ANIM.i = 0; ANIM.playing = true; ANIM.order = [];\n  renderSol();\n  setScoped();")
rep!(t, "  PLAY.on = true; PLAY.paused = false; PLAY.i = 0;\n  renderSol();",
        "  PLAY.on = true; PLAY.paused = false; PLAY.i = 0;\n  renderSol();\n  setScoped();")
rep!(t, "  clearPlayMark();\n  const el = $('#anim'); if (el) { el.hidden = true; el.innerHTML = ''; }",
        "  clearPlayMark();\n  setScoped();\n  const el = $('#anim'); if (el) { el.hidden = true; el.innerHTML = ''; }")
rep!(t, "  clearPlayMark();\n  const bar = $('#playBar'); if (bar) bar.hidden = true;",
        "  clearPlayMark();\n  setScoped();\n  const bar = $('#playBar'); if (bar) bar.hidden = true;")

# the toggle, in both control bars
rep!(t, "      '<label>速度 <select id=\"anRate\">'",
        "      '<label><input type=\"checkbox\" id=\"anFollow\"' + (FOLLOW ? ' checked' : '') + '> 跟随当前行</label>' +\n" \
        "      '<label>速度 <select id=\"anRate\">'")
rep!(t, "  $('#anRate').onchange = e => { ANIM.rate = Number(e.target.value) || 1; ls.set('animRate', ANIM.rate); };",
        "  $('#anRate').onchange = e => { ANIM.rate = Number(e.target.value) || 1; ls.set('animRate', ANIM.rate); };\n" \
        "  $('#anFollow').onchange = e => { FOLLOW = e.target.checked; ls.set('follow', FOLLOW); };")
rep!(t, "    '<label>速度 <select id=\"plRate\">'",
        "    '<label><input type=\"checkbox\" id=\"plFollow\"' + (FOLLOW ? ' checked' : '') + '> 跟随当前行</label>' +\n" \
        "    '<label>速度 <select id=\"plRate\">'")
rep!(t, "  $('#plRate').onchange = e => { PLAY.rate = Number(e.target.value) || 1; ls.set('playRate', PLAY.rate); playStep(PLAY.i); };",
        "  $('#plRate').onchange = e => { PLAY.rate = Number(e.target.value) || 1; ls.set('playRate', PLAY.rate); playStep(PLAY.i); };\n" \
        "  const pf = $('#plFollow'); if (pf) pf.onchange = e => { FOLLOW = e.target.checked; ls.set('follow', FOLLOW); };")

File.write("template.html", t)
puts "patched"
