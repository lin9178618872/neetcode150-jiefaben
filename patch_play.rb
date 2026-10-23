# One-off patch: 播放讲解 — walk the solution line by line, with optional Chinese speech
t = File.read("template.html", encoding: "utf-8")
def rep!(t, a, b)
  raise "not found: #{a[0, 80]}" unless t.include?(a)
  t.sub!(a) { b }
end

# ---------- CSS ----------
rep!(t, ".sol-meta button{border:0;background:transparent;color:var(--accent);font:500 12px/1 var(--sans);padding:4px 2px}", <<~'CSS'.chomp)
.sol-meta button{border:0;background:transparent;color:var(--accent);font:500 12px/1 var(--sans);padding:4px 2px}
.play-bar{display:flex;flex-wrap:wrap;align-items:center;gap:8px 12px;padding:10px 14px;border-top:1px solid var(--code-line);background:var(--accent-soft)}
.play-bar button{border:1px solid transparent;background:var(--surface);color:var(--ink);border-radius:8px;height:30px;min-width:34px;padding:0 10px;font-size:13px;font-weight:600}
.play-bar button:hover{border-color:var(--accent)}
.play-bar .pos{font:500 12px/1 var(--mono);color:var(--muted);font-variant-numeric:tabular-nums}
.play-bar .sp{flex:1}
.play-bar label{display:inline-flex;align-items:center;gap:6px;font-size:12.5px;color:var(--muted)}
.play-bar select{height:28px;border:1px solid var(--line);border-radius:7px;background:var(--surface);color:var(--ink);font:inherit;font-size:12.5px;padding:0 6px}
.xl-row.playing{background:var(--accent-soft);border-left-color:var(--accent)}
.idea.playing{box-shadow:inset 3px 0 0 var(--accent)}
CSS

# ---------- markup: a control bar under the meta row ----------
rep!(t, %q{      '<div class="sol-meta" id="solMeta"></div>' +},
        %q{      '<div class="sol-meta" id="solMeta"></div>' +
      '<div class="play-bar" id="playBar" hidden></div>' +})

# ---------- play button in the meta row ----------
rep!(t, %q{    (hasEx && S.explain ? '<button type="button" id="hideExBtn"},
        %q{    (hasEx ? '<button type="button" id="playBtn">▶ 播放讲解</button>' : '') +
    (hasEx && S.explain ? '<button type="button" id="hideExBtn"})
rep!(t, "  const hb = $('#hideExBtn');",
        "  const pb = $('#playBtn'); if (pb) pb.onclick = () => (PLAY.on ? stopPlay() : startPlay());\n  renderPlayBar();\n  const hb = $('#hideExBtn');")
rep!(t, "  if (hb) hb.onclick = () => { S.hideEx = !S.hideEx; ls.set('hideEx', S.hideEx); S.exShown = new Set(); renderSol(); };",
        "  if (hb) hb.onclick = () => { stopPlay(); S.hideEx = !S.hideEx; ls.set('hideEx', S.hideEx); S.exShown = new Set(); renderSol(); };")

# stop playback when the context changes
rep!(t, "S.sol = +t.dataset.i; ASK.line = null; S.exShown = new Set(); renderSol();",
        "stopPlay(); S.sol = +t.dataset.i; ASK.line = null; S.exShown = new Set(); renderSol();")
rep!(t, "if (id !== S.cur) { S.cur = id; S.sol = 0; S.revealed = false; S.exShown = new Set();",
        "if (id !== S.cur) { stopPlay(); S.cur = id; S.sol = 0; S.revealed = false; S.exShown = new Set();")
rep!(t, "function toggleExplain(){\n  const s = solsFor(curP())[S.sol];\n  if (!Array.isArray(s.ex)) return;",
        "function toggleExplain(){\n  const s = solsFor(curP())[S.sol];\n  if (!Array.isArray(s.ex)) return;\n  stopPlay();")

# ---------- playback engine ----------
rep!(t, "/* ---------- ask Claude (sample capability) ---------- */", <<~'JS' + "/* ---------- ask Claude (sample capability) ---------- */")
/* ---------- 播放讲解 ---------- */
const PLAY = {
  on: false, paused: false, i: 0, steps: [], timer: null,
  voice: ls.get('playVoice', true) !== false,
  rate: Number(ls.get('playRate', 1)) || 1
};
function speechOK(){ return typeof window !== 'undefined' && 'speechSynthesis' in window; }
function zhVoice(){
  try {
    const vs = window.speechSynthesis.getVoices() || [];
    return vs.find(v => /^zh[-_]CN/i.test(v.lang)) || vs.find(v => /^zh/i.test(v.lang)) || null;
  } catch (e) { return null; }
}
function plainText(s){ return String(s).replace(/`/g, ''); }
function buildSteps(s){
  const steps = [];
  if (s.idea) steps.push({kind: 'idea', text: '整体思路。' + plainText(s.idea) + (s.cx ? ' 复杂度：' + s.cx.replace(/·/g, '，') : '')});
  s.c.split('\n').forEach((ln, i) => {
    const ex = s.ex && s.ex[i];
    if (!ln.trim() || !ex) return;
    steps.push({kind: 'line', line: i + 1, text: '第 ' + (i + 1) + ' 行。' + plainText(ex)});
  });
  return steps;
}
function startPlay(){
  const p = curP(); if (!p) return;
  const s = solsFor(p)[S.sol];
  if (!Array.isArray(s.ex)) { toast('这份解法没有逐行解释'); return; }
  if (!S.explain) { S.explain = true; ls.set('explain', S.explain); }
  S.revealed = true;
  PLAY.on = true; PLAY.paused = false; PLAY.i = 0;
  renderSol();
  PLAY.steps = buildSteps(s);
  if (!PLAY.steps.length) { stopPlay(); return; }
  playStep(0);
}
function stopPlay(){
  PLAY.on = false; PLAY.paused = false;
  clearTimeout(PLAY.timer); PLAY.timer = null;
  if (speechOK()) { try { window.speechSynthesis.cancel(); } catch (e) {} }
  clearPlayMark();
  const bar = $('#playBar'); if (bar) bar.hidden = true;
  const pb = $('#playBtn'); if (pb) pb.textContent = '▶ 播放讲解';
}
function clearPlayMark(){
  document.querySelectorAll('#codeBody .playing').forEach(el => el.classList.remove('playing'));
}
function markStep(st){
  clearPlayMark();
  const el = st.kind === 'idea'
    ? document.querySelector('#codeBody .idea')
    : document.querySelector('#codeBody .xl-row[data-line="' + st.line + '"]');
  if (!el) return;
  el.classList.add('playing');
  if (st.kind === 'line' && S.hideEx) revealEx(st.line, false);
  el.scrollIntoView({block: 'center', behavior: 'smooth'});
}
function playStep(i){
  if (!PLAY.on) return;
  clearTimeout(PLAY.timer);
  if (speechOK()) { try { window.speechSynthesis.cancel(); } catch (e) {} }
  if (i >= PLAY.steps.length) { stopPlay(); toast('这份解法讲完了'); return; }
  if (i < 0) i = 0;
  PLAY.i = i; PLAY.paused = false;
  const st = PLAY.steps[i];
  markStep(st);
  renderPlayBar();
  const next = () => { if (PLAY.on && !PLAY.paused && PLAY.i === i) playStep(i + 1); };
  const byTimer = () => { PLAY.timer = setTimeout(next, Math.max(1600, st.text.length * 130) / PLAY.rate); };
  if (!PLAY.voice || !speechOK()) { byTimer(); return; }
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
}
function pausePlay(){
  PLAY.paused = true;
  clearTimeout(PLAY.timer); PLAY.timer = null;
  if (speechOK()) { try { window.speechSynthesis.cancel(); } catch (e) {} }
  renderPlayBar();
}
function renderPlayBar(){
  const bar = $('#playBar'); if (!bar) return;
  bar.hidden = !PLAY.on;
  const pb = $('#playBtn'); if (pb) pb.textContent = PLAY.on ? '停止播放' : '▶ 播放讲解';
  if (!PLAY.on) { bar.innerHTML = ''; return; }
  bar.innerHTML =
    '<button type="button" id="plPrev" aria-label="上一步">◀◀</button>' +
    '<button type="button" id="plToggle">' + (PLAY.paused ? '▶ 继续' : '⏸ 暂停') + '</button>' +
    '<button type="button" id="plNext" aria-label="下一步">▶▶</button>' +
    '<span class="pos">' + (PLAY.i + 1) + ' / ' + PLAY.steps.length + '</span>' +
    '<span class="sp"></span>' +
    '<label><input type="checkbox" id="plVoice"' + (PLAY.voice ? ' checked' : '') + '> 朗读</label>' +
    '<label>速度 <select id="plRate">' + [0.75, 1, 1.25, 1.5].map(r => '<option value="' + r + '"' + (r === PLAY.rate ? ' selected' : '') + '>' + r + '×</option>').join('') + '</select></label>' +
    '<button type="button" id="plStop">结束</button>';
  $('#plPrev').onclick = () => playStep(PLAY.i - 1);
  $('#plNext').onclick = () => playStep(PLAY.i + 1);
  $('#plToggle').onclick = () => { if (PLAY.paused) playStep(PLAY.i); else pausePlay(); };
  $('#plStop').onclick = stopPlay;
  $('#plVoice').onchange = e => { PLAY.voice = e.target.checked; ls.set('playVoice', PLAY.voice); playStep(PLAY.i); };
  $('#plRate').onchange = e => { PLAY.rate = Number(e.target.value) || 1; ls.set('playRate', PLAY.rate); playStep(PLAY.i); };
}

JS

# keyboard: P plays / pauses
rep!(t, "  else if ((k === 'n' || k === 'N') && detailShown && S.hideEx) revealNextEx();",
        "  else if ((k === 'n' || k === 'N') && detailShown && S.hideEx) revealNextEx();\n" \
        "  else if ((k === 'p' || k === 'P') && detailShown) { if (!PLAY.on) startPlay(); else if (PLAY.paused) playStep(PLAY.i); else pausePlay(); }")
rep!(t, "<span><kbd>N</kbd> 揭开下一行解析</span>", "<span><kbd>N</kbd> 揭开下一行解析</span><span><kbd>P</kbd> 播放讲解</span>")

File.write("template.html", t)
puts "patched"
