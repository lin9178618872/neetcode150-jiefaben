# One-off patch: fall back to timed playback when speech never actually starts (no audio / voice unavailable)
t = File.read("template.html", encoding: "utf-8")
def rep!(t, a, b)
  raise "not found: #{a[0, 80]}" unless t.include?(a)
  t.sub!(a) { b }
end

rep!(t, "  on: false, paused: false, i: 0, steps: [], timer: null,",
        "  on: false, paused: false, i: 0, steps: [], timer: null, timer2: null,")

rep!(t, "function stopPlay(){\n  PLAY.on = false; PLAY.paused = false;\n  clearTimeout(PLAY.timer); PLAY.timer = null;",
        "function stopPlay(){\n  PLAY.on = false; PLAY.paused = false;\n  clearTimeout(PLAY.timer); clearTimeout(PLAY.timer2); PLAY.timer = PLAY.timer2 = null;")
rep!(t, "function pausePlay(){\n  PLAY.paused = true;\n  clearTimeout(PLAY.timer); PLAY.timer = null;",
        "function pausePlay(){\n  PLAY.paused = true;\n  clearTimeout(PLAY.timer); clearTimeout(PLAY.timer2); PLAY.timer = PLAY.timer2 = null;")

rep!(t, "  if (!PLAY.on) return;\n  clearTimeout(PLAY.timer);",
        "  if (!PLAY.on) return;\n  clearTimeout(PLAY.timer); clearTimeout(PLAY.timer2);")

rep!(t, <<-'OLD'.chomp, <<-'NEW'.chomp)
  try {
    const u = new SpeechSynthesisUtterance(st.text);
    u.lang = 'zh-CN'; u.rate = PLAY.rate;
    const v = zhVoice(); if (v) u.voice = v;
    let done = false;
    u.onend = () => { if (!done) { done = true; next(); } };
    u.onerror = () => { if (!done) { done = true; byTimer(); } };
    window.speechSynthesis.speak(u);
    // Some browsers never fire onend; fall back well after the expected length.
    PLAY.timer = setTimeout(() => { if (!done) { done = true; next(); } }, Math.max(4000, st.text.length * 320) / PLAY.rate);
  } catch (e) { byTimer(); }
OLD
  try {
    const u = new SpeechSynthesisUtterance(st.text);
    u.lang = 'zh-CN'; u.rate = PLAY.rate;
    const v = zhVoice(); if (v) u.voice = v;
    let done = false, started = false;
    const finish = fn => { if (done) return; done = true; clearTimeout(PLAY.timer); clearTimeout(PLAY.timer2); fn(); };
    u.onstart = () => { started = true; };
    u.onend = () => finish(next);
    u.onerror = () => finish(byTimer);
    window.speechSynthesis.speak(u);
    // No sound device, or a voice that never speaks: keep the walkthrough moving on a timer.
    PLAY.timer = setTimeout(() => {
      if (started || done) return;
      try { window.speechSynthesis.cancel(); } catch (e) {}
      finish(byTimer);
    }, 1500);
    // Some browsers never fire onend even though they did speak.
    PLAY.timer2 = setTimeout(() => finish(next), Math.max(5000, st.text.length * 340) / PLAY.rate);
  } catch (e) { byTimer(); }
NEW

# byTimer must not be cancelled by the watchdogs it replaces
rep!(t, "  const byTimer = () => { PLAY.timer = setTimeout(next, Math.max(1600, st.text.length * 130) / PLAY.rate); };",
        "  const byTimer = () => { PLAY.timer2 = setTimeout(next, Math.max(1600, st.text.length * 130) / PLAY.rate); };")

File.write("template.html", t)
puts "patched"
