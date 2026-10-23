"""运行动画 like 🎬 答案动画 (the user asked: make the 原题 run animation follow the 小学生 explanations): every step shows a yellow
box 「▶ 马上要跑 · 第 N 行」 with that line's 小学生 explanation (the solution's own line explanations, sol.ex), kept at the height of
its tallest step like the rest of the panel; 「边播边读」 (on unless turned off, ls 'anVoice') reads it the first time a line comes
up and then what the line before just did — as 🎬 does — and playing waits for the voice. 「显示说明」 no longer repeats the
explanation. A picture too tall even at the smallest zoom may put names two to a line (fitSteps retry, as 播放讲解).
CSS: vivid_animex.css. Run after patch_pyonly.py."""
t = open('template.html', encoding='utf-8').read()

def sub(a, b):
    global t
    assert t.count(a) == 1, (t.count(a), a[:80])
    t = t.replace(a, b)

# the picture of a step: the yellow box, and what is read aloud
sub("  let card = '';\n", """  // 🎬 like the warm-up's 答案动画: the line about to run in 小学生 words (the solution's own line explanations), and what
  // 边播边读 says — that explanation the first time the line comes up, then what the line before just did
  const exs = Array.isArray(sol.ex) && sol.ex.some(Boolean) ? sol.ex : null, lex = exs && st.l > 0 ? (exs[st.l - 1] || '') : '';
  const next = !exs ? '' : '<span class="lbl">' + (st.l > 0 ? '▶ 马上要跑 · 第 ' + st.l + ' 行' : st.op ? '▶ 开始做操作 ' + esc(st.op) : '▶ 准备开始') + '</span>' +
    (lex ? '<div class="ma-next-t">' + fmtEx(lex) + '</div>' : '');
  const did = i > 0 ? stepNotes(flow, changed, prevState, state, ctx, false, frame) : order.filter(n => n in state).map(n => describeChange(n, undefined, state[n], ctx));
  const head = i > 0 ? (prevL > 0 ? '第 ' + prevL + ' 行刚刚做了什么' : '刚刚发生了什么') : '一开始：例子的数据放进了这些名字';
  const say = maPlain((lex && maFirstRun(tr, i) ? '第 ' + st.l + ' 行要做的事：' + fmtEx(lex) + (/[。！？.!?…]$/.test(lex) ? '' : '。') : '') +
    (did.length ? head + '：' + did.join(' ') : ''));
  let card = '';
""")
sub("""      (lineEx ? '<div class="step-ex">' + fmtEx(lineEx) + '</div>' : '') +""", """      (lineEx && !exs ? '<div class="step-ex">' + fmtEx(lineEx) + '</div>' : '') +""")
sub("    card: card,\n", "    card: card, next: next, say: say,\n")
# the yellow box keeps the height of its tallest step; names two to a line when the picture cannot fit even at the smallest zoom
sub("    parts: {op: part('.anim-op'), card: part('.step-card'), vars: part('.anim-vars:not(.fit-measure)'), fin: part('.anim-fin')},",
    "    parts: {op: part('.anim-op'), next: part('.anim-next'), card: part('.step-card'), vars: part('.anim-vars:not(.fit-measure)'), fin: part('.anim-fin')},")
sub("    pic: i => animPic(tr, sol, i),\n", """    pic: i => animPic(tr, sol, i),
    retry: q => {
      if (AF.colsQ === undefined) { if (q >= 0.42) return false; AF.colsQ = q; AF.cols = true; animFitApply(); return true; }
      if (AF.cols && q < AF.colsQ * 1.03) { AF.cols = false; AF.colsQ = 0; animFitApply(); return true; }
      return false;
    },
""")
sub("  AF.key = tr; AF.card = card; AF.w = w; AF.room = room;", "  AF.key = tr; AF.card = card; AF.w = w; AF.room = room; AF.cols = false; AF.colsQ = undefined;")
sub("  [['.anim-op', 'op'], ['.step-card', 'card'], ['.anim-fin', 'fin']]", "  [['.anim-op', 'op'], ['.anim-next', 'next'], ['.step-card', 'card'], ['.anim-fin', 'fin']]")
sub("  if (v) { v.style.minHeight = (AF.h.vars || 0) + 'px';", "  if (v) { v.classList.toggle('cols', !!AF.cols); v.style.minHeight = (AF.h.vars || 0) + 'px';")
# the panel: the yellow box under the operation row; 边播边读 in the bar
sub("""    (pic.op ? '<div class="anim-op"' + mh('op') + '>' + pic.op + '</div>' : '') +""", """    (pic.op ? '<div class="anim-op"' + mh('op') + '>' + pic.op + '</div>' : '') +
    (pic.next ? '<div class="anim-next ma-next"' + mh('next') + '>' + pic.next + '</div>' : '') +""")
sub("""    '<div class="anim-vars" data-zoom="' + z + '" style="min-height:' + (h.vars || 0) + 'px' + (z < 1 ? ';zoom:' + z : '') + '">' + pic.vars + '</div>' +""",
    """    '<div class="anim-vars' + (mine && AF.cols ? ' cols' : '') + '" data-zoom="' + z + '" style="min-height:' + (h.vars || 0) + 'px' + (z < 1 ? ';zoom:' + z : '') + '">' + pic.vars + '</div>' +""")
sub("""        '<label title="左边的代码跟着当前行滚动"><input type="checkbox" id="anFollow"' + (FOLLOW ? ' checked' : '') + '> 跟随</label>' +""",
    """        '<label title="一步一步读出黄色框里的解析"><input type="checkbox" id="anVoice"' + (ls.get('anVoice', true) !== false ? ' checked' : '') + '> 边播边读</label>' +
        '<label title="左边的代码跟着当前行滚动"><input type="checkbox" id="anFollow"' + (FOLLOW ? ' checked' : '') + '> 跟随</label>' +""")
sub("  $('#anPrev').onclick = () => { ANIM.playing = false; animGo(ANIM.i - 1); };", "  $('#anPrev').onclick = () => { ANIM.playing = false; animGo(ANIM.i - 1, true); };")
sub("  $('#anNext').onclick = () => { ANIM.playing = false; animGo(ANIM.i + 1); };", """  $('#anNext').onclick = () => { ANIM.playing = false; animGo(ANIM.i + 1, true); };
  $('#anVoice').onchange = e => { ls.set('anVoice', e.target.checked); if (!e.target.checked) anStopVoice(); };""")
sub("  ANIM.lastI = ANIM.i; ANIM.shown = tr;", "  ANIM.say = pic.say; ANIM.lastI = ANIM.i; ANIM.shown = tr;")
# stepping: when 边播边读 is on, the next step comes once this one has been read; a button step reads its step
sub("function animGo(i){", "function animGo(i, voice){")
sub("  if (ANIM.playing) ANIM.timer = setTimeout(() => animGo(ANIM.i + 1), 700 / ANIM.rate);", """  anStopVoice();
  if (ANIM.playing) animNext();
  else if (voice && anVoiceOn()) anSpeak();""")
sub("  if (ANIM.playing) animGo(ANIM.i + 1); else { clearTimeout(ANIM.timer); renderAnim(); }",
    "  if (ANIM.playing) { if (anVoiceOn()) { renderAnim(); animNext(); } else animGo(ANIM.i + 1); } else { clearTimeout(ANIM.timer); anStopVoice(); renderAnim(); }   // 边播边读: read the step on screen first")
sub("  ANIM.on = false; ANIM.playing = false;", "  ANIM.on = false; ANIM.playing = false; anStopVoice();")
sub("function replayAnim(){", """/** while playing: move on after this step — once 边播边读 has read it, or after a short wait */
function animNext(){
  clearTimeout(ANIM.timer);
  const at = ANIM.i;
  if (anVoiceOn()) anSpeak(ok => { if (ANIM.on && ANIM.playing && ANIM.i === at) ANIM.timer = setTimeout(() => animGo(ANIM.i + 1), (ok ? 600 : 700) / ANIM.rate); });
  else ANIM.timer = setTimeout(() => animGo(ANIM.i + 1), 700 / ANIM.rate);
}
function anVoiceOn(){ const c = document.getElementById('anVoice'); return !!c && c.checked && speechOK(); }
function anStopVoice(){
  if (ANIM.utter || ANIM.voice) { ANIM.utter = null; ANIM.voice = null; if (speechOK()) { try { window.speechSynthesis.cancel(); } catch (e) {} } }
}
/** read the step on screen aloud (ANIM.say, sentence by sentence: Chrome cuts one long utterance off); then(ok) once it is
    done, or once it is clear the voice will not speak (the same as 🎬's maSpeak) */
function anSpeak(then){
  anStopVoice();
  if (!ANIM.say || !anVoiceOn()) { if (then) then(false); return; }
  if (SAY.btn) sayStop();
  if (TA.playing || TA.utter) taStop();
  if (MA.playing) maStop(); else maStopVoice();
  const parts = sayChunks(speakable(ANIM.say)), me = ANIM.voice = {}, len = ANIM.say.length;
  let k = 0, done = false, started = false;
  const fin = ok => { if (done || ANIM.voice !== me) return; done = true; ANIM.utter = null; ANIM.voice = null; if (then) then(ok); };
  const one = () => {
    const u = new SpeechSynthesisUtterance(parts[k]);
    u.lang = 'zh-CN'; u.rate = PLAY.rate || 1;
    const v = zhVoice(); if (v) u.voice = v;
    u.onstart = () => { started = true; };
    u.onend = () => { if (ANIM.voice !== me) return; if (++k < parts.length) one(); else fin(true); };
    u.onerror = () => fin(false);
    ANIM.utter = u;
    try { window.speechSynthesis.speak(u); } catch (e) { fin(false); }
  };
  one();
  setTimeout(() => { if (!started && !done) { fin(false); try { window.speechSynthesis.cancel(); } catch (e) {} } }, 2500);   // no voice here: go on without it
  setTimeout(() => fin(true), Math.max(6000, len * 450) / (PLAY.rate || 1));      // Chrome sometimes never says it is done
}
function replayAnim(){""")
# 🎬's voice stops the run animation's playing and voice, so the two never talk at once
sub("""  if (PLAY.on) stopPlay();
  const parts = sayChunks(speakable(MA.say))""", """  if (PLAY.on) stopPlay();
  if (ANIM.on && ANIM.playing) { ANIM.playing = false; clearTimeout(ANIM.timer); renderAnim(); }
  anStopVoice();
  const parts = sayChunks(speakable(MA.say))""")
sub("/* ---------- 右边的解析：荧光笔底色 ---------- */\n", open('vivid_animex.css', encoding='utf-8').read() + "/* ---------- 右边的解析：荧光笔底色 ---------- */\n")
open('template.html', 'w', encoding='utf-8').write(t)
print('patched 运行动画 ← 小学生解析; template bytes', len(t.encode('utf-8')))
