"""播放讲解 gets the same pictures: run after patch_vivid.py."""
t = open('template.html', encoding='utf-8').read()
js = open('vivid_play.js', encoding='utf-8').read()
css = open('vivid_play.css', encoding='utf-8').read()
subs = [
# where each spoken step's explanation starts, so the highlight can follow the voice
("""  if (s.idea) steps.push({kind: 'idea', text: '整体思路。' + plainText(s.idea) + (s.cx ? ' 复杂度：' + s.cx.replace(/·/g, '，') : '') + (s.keysum ? ' 这题的关键：' + plainText(s.keysum) : '')});""",
 """  if (s.idea) steps.push({kind: 'idea', pre: 5, len: plainText(s.idea).length, text: '整体思路。' + plainText(s.idea) + (s.cx ? ' 复杂度：' + s.cx.replace(/·/g, '，') : '') + (s.keysum ? ' 这题的关键：' + plainText(s.keysum) : '')});"""),
("""    steps.push({kind: 'line', line: i + 1, text: '第 ' + (i + 1) + ' 行' + (k ? '，' + (k.i === 0 ? '这是全题最关键的一行' : '这是关键行') : '') + '。' + plainText(ex) + (k ? ' 为什么关键：' + plainText(k.why) : '')});""",
 """    const head = '第 ' + (i + 1) + ' 行' + (k ? '，' + (k.i === 0 ? '这是全题最关键的一行' : '这是关键行') : '') + '。';
    steps.push({kind: 'line', line: i + 1, pre: head.length, len: plainText(ex).length, text: head + plainText(ex) + (k ? ' 为什么关键：' + plainText(k.why) : '')});"""),
("""  PLAY.on = true; PLAY.paused = false; PLAY.i = 0;
  renderSol();""",
 """  PLAY.on = true; PLAY.paused = false; PLAY.i = 0; PLAY.steps = []; PLAY.infoH = 0;
  renderSol();"""),
("""function stopPlay(){
  PLAY.on = false; PLAY.paused = false;
  clearTimeout(PLAY.timer); clearTimeout(PLAY.timer2); PLAY.timer = PLAY.timer2 = null;
  if (speechOK()) { try { window.speechSynthesis.cancel(); } catch (e) {} }
  clearPlayMark();""",
 """function stopPlay(){
  const was = PLAY.on;
  PLAY.on = false; PLAY.paused = false;
  clearTimeout(PLAY.timer); clearTimeout(PLAY.timer2); PLAY.timer = PLAY.timer2 = null;
  if (speechOK()) { try { window.speechSynthesis.cancel(); } catch (e) {} }
  if (was) { readStop(); moveCursor(null); markFlow($('#codeBody'), null, null); }
  if (PLAY.scene) sceneOff();
  clearPlayMark();"""),
("""  if (!el) return;
  el.classList.add('playing');
  if (st.kind === 'line' && S.hideEx) revealEx(st.line, false);""",
 """  if (!el) return;
  el.classList.add('playing');
  moveCursor(el, 380);
  if (st.kind === 'line' && S.hideEx) revealEx(st.line, false);"""),
("""  markStep(st);
  renderPlayBar();
  const next = () => { if (PLAY.on && !PLAY.paused && PLAY.i === i) playStep(i + 1); };""",
 """  markStep(st);
  renderPlayBar();
  playScene();
  readStart(st, PLAY.voice && speechOK() ? st.text.length * 250 / PLAY.rate : Math.max(1600, st.text.length * 130) / PLAY.rate);
  const next = () => { if (PLAY.on && !PLAY.paused && PLAY.i === i) playStep(i + 1); };"""),
("""    u.onstart = () => { started = true; };
    u.onend = () => finish(next);""",
 """    u.onstart = () => { started = true; };
    u.onboundary = e => { if (typeof e.charIndex === 'number' && st.len) readSync((e.charIndex - (st.pre || 0)) / st.len); };
    u.onend = () => { readSync(1); finish(next); };"""),
("""function pausePlay(){
  PLAY.paused = true;""",
 js + """function pausePlay(){
  PLAY.paused = true;
  if (PLAY.readEl) PLAY.readEl.classList.add('hold');"""),
# the idea paragraph needs an inline box for the highlight to run along its lines
("""'</div><p>' + fmtEx(s.idea) + '</p></div>';""",
 """'</div><p><span class="idea-text">' + fmtEx(s.idea) + '</span></p></div>';"""),
# the code was drawn again while the walkthrough runs: put its marks and picture back
("""  if (ANIM.on) renderAnim();""",
 """  if (ANIM.on) renderAnim();
  else if (PLAY.on && PLAY.steps.length) { markStep(PLAY.steps[PLAY.i]); playScene(); }"""),
]
for a, b in subs:
    assert t.count(a) == 1, a[:70]
    t = t.replace(a, b)
a = "/* ---------- 生动版动画 ---------- */\n"
assert t.count(a) == 1
t = t.replace(a, a + css)
open('template.html', 'w', encoding='utf-8').write(t)
print('patched play; template bytes', len(t.encode('utf-8')))
