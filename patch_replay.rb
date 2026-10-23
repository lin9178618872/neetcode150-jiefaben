# One-off patch: a replay button for both the animation and the narration
t = File.read("template.html", encoding: "utf-8")
def rep!(t, a, b)
  raise "not found: #{a[0, 80]}" unless t.include?(a)
  t.sub!(a) { b }
end

# --- animation ---
rep!(t, "      '<button type=\"button\" id=\"anStop\">结束</button>' +",
        "      '<button type=\"button\" id=\"anReplay\">↻ 重新播放</button>' +\n" \
        "      '<button type=\"button\" id=\"anStop\">结束</button>' +")
rep!(t, "  $('#anStop').onclick = stopAnim;",
        "  $('#anReplay').onclick = replayAnim;\n  $('#anStop').onclick = stopAnim;")
rep!(t, "function animToggle(){ ANIM.playing = !ANIM.playing; if (ANIM.playing) animGo(ANIM.i + 1); else { clearTimeout(ANIM.timer); renderAnim(); } }",
        "function replayAnim(){\n" \
        "  if (!ANIM.on || !ANIM.tr) return;\n" \
        "  clearTimeout(ANIM.timer);\n" \
        "  ANIM.order = []; ANIM.playing = true;\n" \
        "  animGo(0);\n" \
        "}\n" \
        "function animToggle(){\n" \
        "  if (!ANIM.playing && ANIM.i >= ANIM.tr.steps.length - 1) { replayAnim(); return; }   // at the end: start over\n" \
        "  ANIM.playing = !ANIM.playing;\n" \
        "  if (ANIM.playing) animGo(ANIM.i + 1); else { clearTimeout(ANIM.timer); renderAnim(); }\n" \
        "}")

# --- narration ---
rep!(t, "    '<button type=\"button\" id=\"plStop\">结束</button>';",
        "    '<button type=\"button\" id=\"plReplay\">↻ 重新播放</button>' +\n" \
        "    '<button type=\"button\" id=\"plStop\">结束</button>';")
rep!(t, "  $('#plStop').onclick = stopPlay;",
        "  $('#plReplay').onclick = () => { S.exShown = new Set(); playStep(0); };\n  $('#plStop').onclick = stopPlay;")
rep!(t, "  $('#plToggle').onclick = () => { if (PLAY.paused) playStep(PLAY.i); else pausePlay(); };",
        "  $('#plToggle').onclick = () => {\n" \
        "    if (PLAY.paused && PLAY.i >= PLAY.steps.length - 1) { playStep(0); return; }   // at the end: start over\n" \
        "    if (PLAY.paused) playStep(PLAY.i); else pausePlay();\n" \
        "  };")

File.write("template.html", t)
puts "patched"
