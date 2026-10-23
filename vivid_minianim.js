/* ---------- 🎬 热身小题的答案动画：参考答案在一个例子上一步一步地跑（录自真实运行，tiyi/trace_mini.py） ----------
   Data: p.mini.tr = {args, ret, steps:[{l, d}], trunc, ti} — the same recording format as 运行动画, ti = which test ran.
   Each picture: the line that runs next (and the one that just ran) in the code, what that line did in 小学生 words,
   every name's value; after the last line, one more picture with the answer. Opens on step 1 and waits for ▶;
   the notes and the picture keep the size of the biggest step from the start (vivid_fit.js), nothing jumps. */
const MA = {i: 0, playing: false, timer: null, utter: null, voice: null, say: '', fitGen: 0, fitTimer: null, notesH: 0, varsH: 0, zoom: 1, cheered: false, rz: null, fitTry: {}};
function maTr(){ const p = curP(); return p && p.mini && p.mini.tr && p.mini.tr.steps && p.mini.tr.steps.length ? p.mini.tr : null; }
const MA_WAIT = '<div class="anim-final ma-wait"><span class="lbl">🎉 最终答案</span><code class="fin">最后一步揭晓</code></div>';
function maHasEnd(tr){ return !tr.trunc && tr.ret !== undefined && tr.ret !== null; }
/** the steps of the recording, and one more picture after the last line when there is an answer to show */
function maTotal(tr){ return tr.steps.length + (maHasEnd(tr) ? 1 : 0); }
/** the words of some notes, for the voice: no pictures (🆕 ✅ ➡️ …), the voice would read their names */
function maPlain(html){
  const d = document.createElement('div'); d.innerHTML = html;
  return d.textContent.replace(/[\u{1F000}-\u{1FAFF}\u{2600}-\u{27BF}\u{2B00}-\u{2BFF}\u{23E9}-\u{23FA}\u{21A9}\u{21AA}\u{FE0F}\u{200D}\u{20E3}]/gu, '').replace(/\s+/g, ' ').trim();
}
/** is step k the first time its line comes up next? (then its explanation is read aloud; later times only what changed) */
function maFirstRun(tr, k){
  if (!tr.__first) { const seen = new Set(); tr.__first = tr.steps.map(st => !seen.has(st.l) && (seen.add(st.l), true)); }
  return !!tr.__first[k];
}
/** the picture of position i: {now: line that runs next, was: line that just ran, end, notes, say, vars, fin} */
function maPic(i){
  const p = curP(), m = p.mini, tr = m.tr, steps = tr.steps, code = m.code, lines = code.split('\n');
  const end = maHasEnd(tr) && i >= steps.length, k = end ? steps.length - 1 : i, st = steps[k] || {};
  const state = traceState(tr, k), keep = keepOf(steps, k), order = traceOrder(tr);
  const prev = k > 0 && !end ? Object.assign({}, keepOf(steps, k - 1), traceState(tr, k - 1)) : {};
  const changed = end ? {} : st.d || {};
  const ctx = animCtx(code, state, order, k > 0 && !end ? prev : null), ctxKeep = animCtx(code, keep, order, null);
  ctx.whole = ctxKeep.whole = wholeTree(tr);
  const was = end ? st.l : k > 0 ? (steps[k - 1] || {}).l : 0;
  let head, notes;
  if (end) {
    head = '第 ' + was + ' 行刚刚做了什么';
    notes = ['<span class="flow info">↩️ 执行了 <code>return</code>，整段代码跑完了，最后交出答案 <i>' + esc(shortVal(tr.ret)) + '</i></span>'];
  } else if (k === 0) {
    head = '一开始：例子的数据放进了这些名字';
    notes = order.filter(n => n in state).map(n => describeChange(n, undefined, state[n], ctx));
  } else {
    head = was > 0 ? '第 ' + was + ' 行刚刚做了什么' : '刚刚发生了什么';
    const flow = flowNote(lines, was, st.l, state, ctx.cu.fns);
    const frame = frameNote(lines, was, st.l, Object.keys(changed).filter(x => changed[x] && changed[x].__del), flow);
    notes = stepNotes(flow, changed, prev, state, ctx, false, frame);
  }
  const marks = {}, hot = new Set();
  if (k > 0 && !end) Object.keys(changed).forEach(x => { if (!(changed[x] && changed[x].__del) && !sameVal(prev[x], state[x])) { marks[x] = addedMarks(prev[x], state[x]); hot.add(x); } });
  const names = order.filter(n => n in keep), active = names.filter(n => n in state);
  const last = i >= maTotal(tr) - 1;
  const body = notes.length ? notes.map(x => '<div>' + x + '</div>').join('') : '<div>没有改动任何东西（只是判断或跳转）</div>';
  // the line about to run (yellow in the code), said in 小学生 words (tiyi/mini_ex); read aloud only the first time it comes
  const ex = !end && st.l > 0 && m.ex ? (m.ex[st.l - 1] || '') : '';
  const next = m.ex ? '<div class="ma-next"><span class="lbl">' + (end ? '✅ 代码全部跑完了' : '▶ 马上要跑 · 第 ' + st.l + ' 行') + '</span>' +
    (ex ? '<div class="ma-next-t">' + fmtEx(ex) + '</div>' : '') + '</div>' : '';
  return {
    now: end ? 0 : st.l, was: was, end: end,
    notes: next + '<span class="lbl">' + head + '</span>' + body + (last && tr.trunc ? '<div class="anim-note">这个例子步数很多，只录了前 ' + steps.length + ' 步</div>' : ''),
    say: maPlain((ex && maFirstRun(tr, k) ? '第 ' + st.l + ' 行要做的事：' + fmtEx(ex) + (/[。！？.!?…]$/.test(ex) ? '' : '。') : '') + head + '：' + body),
    vars: names.length ? wholeTreeRow(tr, state, active, ctx) + varsBlock({names: names, state: state, keep: keep, ctx: ctx, ctxKeep: ctxKeep, hot: hot, marks: marks, ret: tr.ret})
      : '<span class="anim-empty">这一步还没有任何东西</span>',
    fin: end ? finalHTML(tr.ret) : maHasEnd(tr) ? MA_WAIT : ''
  };
}
function maStageHTML(m, tr){
  const t = (m.tests || [])[tr.ti || 0], n = maTotal(tr);
  const rates = [0.25, 0.5, 1, 2, 4].map(r => '<option value="' + r + '"' + (r === ANIM.rate ? ' selected' : '') + '>' + r + '×</option>').join('');
  return '<div class="ma" id="maBox">' +
    '<div class="ta-ctl">' +
      '<button type="button" data-ma="prev">◀ 上一步</button>' +
      '<button type="button" data-ma="play" class="ta-play">▶ 播放</button>' +
      '<button type="button" data-ma="next">下一步 ▶</button>' +
      '<span class="ta-pos" id="maPos"></span>' +
      '<label class="ta-opt"><input type="checkbox" id="maVoice"' + (ls.get('maVoice', true) !== false ? ' checked' : '') + '> 边播边读</label>' +
      '<label class="ta-opt">速度 <select id="maRate">' + rates + '</select></label>' +
    '</div>' +
    (n > 12 ? '<input type="range" class="lv-scrub" id="maScrub" min="0" max="' + (n - 1) + '" value="0" aria-label="拖一下，跳到任意一步">' : '') +
    (t ? '<div class="mini-ex ma-run' + (tr.ti ? '' : ' same') + '"><span class="k">' + (tr.ti ? '用这个短一点的例子跑' : '用例子跑') + '</span><code>' + esc(miniCall(m, t)) + '</code><span class="arr">→</span><code>' + esc(pyRepr(t.out)) + '</code></div>' : '') +
    '<div class="ma-main"><div class="ma-left">' +
      '<div class="ma-cur" id="maCur"></div>' +
      '<div class="ma-code" aria-label="答案代码：黄色是马上要跑的行，蓝色是刚跑完的行">' + m.code.split('\n').map((ln, j) =>
        '<div class="ma-ln" data-l="' + (j + 1) + '"><span class="n">' + (j + 1) + '</span><code>' + hlLine(ln, 'py') + '</code></div>').join('') + '</div>' +
    '</div><div class="ma-right">' +
      '<div class="step-chg ma-notes" id="maNotes" aria-live="polite"></div>' +
      '<div class="anim-vars ma-vars" id="maVars"></div>' +
      '<div class="ma-fin" id="maFin"></div>' +
    '</div></div>' +
  '</div>';
}
function maBar(){
  const box = document.getElementById('maBox'), tr = maTr();
  if (!box || !tr) return;
  const n = maTotal(tr), end = MA.i >= n - 1, pl = box.querySelector('[data-ma="play"]'), sc = box.querySelector('#maScrub');
  box.querySelector('#maPos').textContent = '第 ' + (MA.i + 1) + ' 步 / 共 ' + n + ' 步';
  box.querySelector('[data-ma="prev"]').disabled = MA.i <= 0;
  box.querySelector('[data-ma="next"]').disabled = end;
  pl.textContent = MA.playing ? '⏸ 暂停' : end && n > 1 ? '↺ 重播' : '▶ 播放';
  pl.disabled = n < 2;
  if (sc) sc.value = String(MA.i);
}
function maRender(animate){
  const box = document.getElementById('maBox'), tr = maTr();
  if (!box || !tr) return;
  MA.i = Math.max(0, Math.min(maTotal(tr) - 1, MA.i));
  const pic = maPic(MA.i), vars = box.querySelector('#maVars'), fin = box.querySelector('#maFin');
  box.querySelectorAll('.ma-ln').forEach(el => {
    const l = +el.dataset.l;
    el.classList.toggle('now', l === pic.now);
    el.classList.toggle('was', l === pic.was && l !== pic.now);
  });
  const lines = curP().mini.code.split('\n'), row = (cls, mark, l, none) => '<div class="ma-cl ' + cls + '"><span class="k">' + mark + ' ' +
    (l > 0 ? '第 ' + l + ' 行' : none) + '</span>' + (l > 0 ? '<code>' + hlLine((lines[l - 1] || '').trim(), 'py') + '</code>' : '') + '</div>';
  box.querySelector('#maCur').innerHTML = row('was', '✓ 刚跑完', pic.was, '还没开始') + row('now', '▶ 马上要跑', pic.now, '全部跑完了');
  box.querySelector('#maNotes').innerHTML = pic.notes;
  const snap = animate && !RMOTION.matches ? flipSnap(vars) : null;
  stopMotion(vars);
  vars.innerHTML = pic.vars;
  if (snap) flipPlay(vars, snap, animDur(ANIM.rate));
  fin.innerHTML = pic.fin;
  if (pic.end) { if (animate && !MA.cheered) { MA.cheered = true; confetti(fin.querySelector('.anim-final')); } }
  else MA.cheered = false;
  MA.say = pic.say;
  maBar();
}
function maStopVoice(){
  if (MA.utter || MA.voice) { MA.utter = null; MA.voice = null; if (speechOK()) { try { window.speechSynthesis.cancel(); } catch (e) {} } }
}
function maStop(){
  clearTimeout(MA.timer); MA.timer = null; MA.playing = false;
  maStopVoice();
  maBar();
}
function maVoiceOn(){ const c = document.getElementById('maVoice'); return !!c && c.checked && speechOK(); }
/** read the notes of the picture on screen aloud (sentence by sentence: Chrome cuts one long utterance off); then(ok) once
    it is done, or once it is clear the voice will not speak */
function maSpeak(then){
  maStopVoice();
  if (!MA.say || !maVoiceOn()) { if (then) then(false); return; }
  if (SAY.btn) sayStop();
  if (TA.playing || TA.utter) taStop();
  if (PLAY.on) stopPlay();
  const parts = sayChunks(speakable(MA.say)), me = MA.voice = {}, len = MA.say.length;
  let k = 0, done = false, started = false;
  const fin = ok => { if (done || MA.voice !== me) return; done = true; MA.utter = null; MA.voice = null; if (then) then(ok); };
  const one = () => {
    const u = new SpeechSynthesisUtterance(parts[k]);
    u.lang = 'zh-CN'; u.rate = PLAY.rate || 1;
    const v = zhVoice(); if (v) u.voice = v;
    u.onstart = () => { started = true; };
    u.onend = () => { if (MA.voice !== me) return; if (++k < parts.length) one(); else fin(true); };
    u.onerror = () => fin(false);
    MA.utter = u;
    try { window.speechSynthesis.speak(u); } catch (e) { fin(false); }
  };
  one();
  setTimeout(() => { if (!started && !done) { fin(false); try { window.speechSynthesis.cancel(); } catch (e) {} } }, 2500);   // no voice here: go on without it
  setTimeout(() => fin(true), Math.max(6000, len * 450) / (PLAY.rate || 1));      // Chrome sometimes never says it is done
}
/** how long a picture stays when nothing is read aloud: long enough to read its notes */
function maHold(){ return (800 + Math.min(120, (MA.say || '').length) * 70) / (ANIM.rate || 0.5); }
function maTick(){
  clearTimeout(MA.timer);
  const tr = maTr();
  if (!MA.playing || !tr || !document.getElementById('maBox')) { MA.playing = false; return; }
  const i = MA.i;
  const next = () => {
    if (!MA.playing || MA.i !== i) return;
    if (!document.getElementById('maBox') || MA.i >= maTotal(tr) - 1) { MA.playing = false; maBar(); return; }
    MA.i++; maRender(true); maTick();
  };
  if (maVoiceOn()) maSpeak(ok => { if (!MA.playing || MA.i !== i) return; MA.timer = setTimeout(next, ok ? 600 / (ANIM.rate || 0.5) : maHold()); });
  else MA.timer = setTimeout(next, maHold());
}
function maGo(i, voice){
  clearTimeout(MA.timer); MA.playing = false;
  MA.i = i; maRender(true);
  if (voice) maSpeak(); else maStopVoice();
}
function maToggle(){
  const tr = maTr();
  if (!tr) return;
  if (MA.playing) { maStop(); return; }
  if (PLAY.on) stopPlay();
  if (TA.playing || TA.utter) taStop();
  if (MA.i >= maTotal(tr) - 1) { MA.i = 0; maRender(false); }
  MA.playing = true; maBar(); maTick();
}
/** measure every picture (the last one first, the rest in the background): the notes box and the picture keep the height
    of the biggest one from then on. When the whole stage would not fit on the screen, the picture shrinks (zoom) — and is
    measured once more at that zoom, because thin borders and small text do not shrink exactly in step */
function maFit(again){
  const box = document.getElementById('maBox'), tr = maTr();
  if (!box || !tr) return;
  clearTimeout(MA.fitTimer);
  if (!again) { MA.fitTry = {}; box.classList.remove('tight'); const v = box.querySelector('#maVars'); if (v) v.classList.remove('cols'); }   // a fresh fit: as the stage was drawn
  const gen = ++MA.fitGen, n = maTotal(tr), order = [n - 1];
  for (let k = 0; k < n - 1; k++) order.push(k);
  const vl = box.querySelector('#maVars'), nl = box.querySelector('#maNotes'), fin = box.querySelector('#maFin');
  const up = x => Math.ceil(x - 0.01);                     // whole pixels, rounded up
  if (maHasEnd(tr)) {                                      // the answer box: as tall as the real answer from step 1 on
    const mf = fitMeasurer(box, fin, 'f');
    mf.innerHTML = finalHTML(tr.ret);
    const a = up(mf.getBoundingClientRect().height);
    mf.innerHTML = MA_WAIT;
    fin.style.minHeight = Math.max(a, up(mf.getBoundingClientRect().height)) + 'px';
    mf.remove();
  }
  const main = box.querySelector('.ma-main'), side = getComputedStyle(main).gridTemplateColumns.trim().split(/\s+/).length > 1;
  // exact widths (clientWidth is rounded: a measuring box a third of a pixel too wide can keep a line from wrapping)
  const wv = vl.parentElement.getBoundingClientRect().width - 0.02, wn = nl.parentElement.getBoundingClientRect().width - 0.02;
  let z = 1, pass = 1, at = 0, hv = 0, hn = 0, fit = {z: 0, h: 0}, bad = 2;   // the biggest zoom that fitted, the smallest that did not
  const apply = (zz, h) => {
    nl.style.minHeight = hn + 'px';
    vl.style.minHeight = h + 'px';
    vl.style.zoom = zz === 1 ? '' : String(zz);
    vl.dataset.zoom = String(zz);
    MA.zoom = zz; MA.varsH = h; MA.notesH = hn;
  };
  // the room the picture has on screen: the stage must fit without scrolling (16px to spare). Side by side, the picture may
  // be as tall as the room beside the code; one under the other, everything else on the stage comes off
  const room = () => side
    ? fitRoom(box) - (box.scrollHeight - main.getBoundingClientRect().height) - 16 - (vl.parentElement.getBoundingClientRect().height - vl.getBoundingClientRect().height)
    : fitRoom(box) - (box.scrollHeight - vl.getBoundingClientRect().height) - 16;
  apply(1, 0);
  const work = () => {
    if (gen !== MA.fitGen || !box.isConnected) return;
    const mv = fitMeasurer(box, vl, 'v'), mn = fitMeasurer(box, nl, 'n'), t0 = performance.now();
    mv.style.zoom = String(z); mv.style.width = wv / z + 'px'; mn.style.width = wn + 'px';
    let grew = false;
    while (at < order.length && performance.now() - t0 < 14) {
      const pic = maPic(order[at++]);
      mv.innerHTML = pic.vars;
      const a = up(mv.getBoundingClientRect().height / z);
      if (a > hv) { hv = a; grew = true; }
      if (pass === 1) { mn.innerHTML = pic.notes; const c = up(mn.getBoundingClientRect().height); if (c > hn) { hn = c; grew = true; } }
    }
    mv.innerHTML = mn.innerHTML = '';
    if (at < order.length) {                               // more to measure: the first pass already sizes the boxes as it goes
      if (grew && pass === 1) apply(1, hv);
      MA.fitTimer = setTimeout(work, 16);
      return;
    }
    if (pass === 1) {
      apply(1, hv);
      // too tall to fit even at the smallest zoom: first stand the picture beside the notes (the two-line view of the code),
      // then let the names that need little room go two to a line (.cols, kept only if it has to shrink less)
      const q = room() / hv, tri = MA.fitTry, code = box.querySelector('.ma-code');
      let redo = false;
      if (q < 0.42 && !box.classList.contains('long') && code && code.offsetHeight) { box.classList.add('long'); redo = true; }
      else if (q < 0.42 && tri.colsQ === undefined) { tri.colsQ = q; vl.classList.add('cols'); redo = true; }
      else if (vl.classList.contains('cols') && q < tri.colsQ * 1.03) { tri.colsQ = 0; vl.classList.remove('cols'); redo = true; }
      if (redo) { mv.remove(); mn.remove(); maFit(true); return; }
    } else apply(z, hv);
    // the biggest zoom at which it fits, a little extra each time so it ends inside. Names two to a line can make the
    // picture shorter at a smaller zoom (its lines are wider then), so it may also grow back, below the smallest zoom
    // that was too tall; the first pass may leave it at full size when it is only a hair too tall (room() keeps 16px spare)
    const q = room() / (hv * z), ok = q >= 1 || (pass === 1 && q > 0.97);
    if (ok) { if (z > fit.z) fit = {z: z, h: hv}; } else bad = Math.min(bad, z);
    let z2 = pass === 1 ? (q > 0.97 ? 1 : q) : q < 1 || q > 1.03 ? z * q * 0.99 : z;
    z2 = Math.min(z2, bad - 0.01);
    z2 = z2 >= 1 ? 1 : Math.max(0.42, Math.floor(z2 * 100) / 100);
    if (fit.z && z2 < fit.z) z2 = fit.z;
    if (z2 !== z && z2 !== fit.z && pass < 8) {
      z = z2;
      apply(z, Math.max(hv, MA.varsH));                    // right away; the next pass measures it exactly
      pass++; at = 0; hv = 0;
      MA.fitTimer = setTimeout(work, 16);
      return;
    }
    if (!ok && fit.z) apply(fit.z, fit.h);                 // end on the biggest zoom that fitted
    mv.remove(); mn.remove();
    // still too tall at the smallest zoom: leave out the example line when it is the card's own example, right above the
    // stage (as on a phone), and fit again
    if (!ok && !fit.z && !box.classList.contains('tight') && box.querySelector('.ma-run.same')) { box.classList.add('tight'); maFit(true); }
  };
  work();
}
/** open / close the stage under the mini problem's buttons; it opens on step 1 and waits for ▶ */
function maShow(btn, open){
  const sec = btn && btn.closest('.mini'), host = sec && sec.querySelector('.ma-host'), p = curP(), tr = maTr();
  if (!host || !tr) return;
  maStop();
  MA.fitGen++; clearTimeout(MA.fitTimer);
  btn.setAttribute('aria-expanded', String(open));
  btn.textContent = open ? '🎬 收起动画' : '🎬 答案动画';
  if (!open) { host.hidden = true; host.innerHTML = ''; return; }
  host.hidden = false;
  host.innerHTML = maStageHTML(p.mini, tr);
  MA.i = 0; MA.cheered = false; MA.zoom = 1;
  maRender(false);
  maFit();
  fitIntoView(host.querySelector('#maBox'));
}
if (typeof document !== 'undefined') {
  document.addEventListener('click', e => {
    const r = e.target.closest && e.target.closest('.mini-b[data-mini="run"]');
    if (r) { maShow(r, r.getAttribute('aria-expanded') !== 'true'); return; }
    const b = e.target.closest && e.target.closest('[data-ma]');
    if (!b || !b.closest('#maBox') || !maTr()) return;
    if (b.dataset.ma === 'play') maToggle();
    else maGo(MA.i + (b.dataset.ma === 'next' ? 1 : -1), maVoiceOn());
  });
  document.addEventListener('input', e => { if (e.target.id === 'maScrub') maGo(+e.target.value, false); });
  document.addEventListener('change', e => {
    if (e.target.id === 'maVoice') { ls.set('maVoice', e.target.checked); if (!e.target.checked) maStopVoice(); }
    else if (e.target.id === 'maRate') { ANIM.rate = Number(e.target.value) || 0.5; ls.set('animRate2', ANIM.rate); }
  });
  window.addEventListener('resize', () => {
    clearTimeout(MA.rz);
    MA.rz = setTimeout(() => { if (document.getElementById('maBox')) maFit(); }, 200);
  });
}
