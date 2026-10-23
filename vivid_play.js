/* ---------- 播放讲解的画面: when the walkthrough reads a line, show what that line did the first time it ran on the example ---------- */
function traceLines(tr){
  if (tr.__lines) return tr.__lines;
  const m = new Map();
  tr.steps.forEach((x, k) => { if (x.l > 0) { const e = m.get(x.l); if (e) e.runs++; else m.set(x.l, {first: k, runs: 1}); } });
  return (tr.__lines = m);
}
function traceOrder(tr){
  if (tr.__order) return tr.__order;
  const order = [];
  tr.steps.forEach(x => Object.keys(x.d || {}).forEach(k => { if (order.indexOf(k) < 0 && !(x.d[k] && x.d[k].__del)) order.push(k); }));
  return (tr.__order = order);
}
function traceState(tr, upto){
  const st = {};
  for (let k = 0; k <= upto && k < tr.steps.length; k++) {
    const d = tr.steps[k].d || {};
    for (const key in d) { if (d[key] && d[key].__del) delete st[key]; else st[key] = d[key]; }
  }
  return st;
}
function sceneOff(){
  const el = $('#anim');
  if (el) { stopMotion(el); el.hidden = true; el.innerHTML = ''; }
  animLayout(false);
  PLAY.scene = false; PLAY.sceneAt = undefined;
}
/** what each step of 播放讲解 shows, worked out once for the whole walkthrough, in order: the line's first run on the example
    (or the input, or the answer); a step whose line does not run keeps the picture of the step before it */
function playPlan(sol, tr){
  if (PLAY.plan && PLAY.plan.steps === PLAY.steps && PLAY.plan.tr === tr) return PLAY.plan.list;
  const lines = sol.c.split('\n'), steps = tr.steps, list = [];
  let last = 0;
  PLAY.steps.forEach(st => {
    const info = st.kind === 'line' ? traceLines(tr).get(st.line) : null;
    const text = st.kind === 'line' ? (lines[st.line - 1] || '').trim() : '';
    const takesInput = !info && !!tr.method && new RegExp('^def\\s+' + tr.method + '\\s*\\(').test(text);   // the method's own def line: that is where the input arrives
    let at, from, head;
    if (st.kind === 'idea' || takesInput) {
      at = 0; from = -1;
      head = st.kind === 'idea' ? '先看例子的输入' : '这一行接收输入';
    } else if (info) {
      from = info.first; at = Math.min(steps.length - 1, info.first + 1);
      head = '例子里，第 ' + st.line + ' 行第一次跑完后' + (info.runs > 1 ? '<span class="runs">🔁 这一行一共跑了 ' + info.runs + ' 次</span>' : '');
    } else {
      at = last; from = null;
      head = noteLines(lines).has(st.line) ? '这是写给人看的说明，电脑不运行它，画面不变'
        : /^(class|from|import|def)\b/.test(text) ? '这一行是在做准备，例子运行时不会单独跑它，画面不变'
        : '这次的例子没有走到这一行，画面不变';
    }
    const ends = !!info && /^return\b/.test(text) && (info.first === steps.length - 1 || !(steps[info.first + 1].l > 0))
      && tr.ret !== undefined && tr.ret !== null && !(tr.ret && tr.ret.__t === 'ops');
    if (ends) { at = info.first; head = '例子里，第 ' + st.line + ' 行交出了最终答案'; }
    list.push({st: st, at: at, from: from, head: head, ends: ends});
    last = at;
  });
  PLAY.plan = {steps: PLAY.steps, tr: tr, list: list};
  return list;
}
/** the picture of walkthrough step k (no side effects, so every step can also be drawn out of sight to measure it) */
function scenePic(sol, tr, k){
  const x = playPlan(sol, tr)[k];
  if (!x) return null;
  const st = x.st, at = x.at, from = x.from, ends = x.ends, lines = sol.c.split('\n'), steps = tr.steps;
  const ranLine = from !== null && from >= 0;
  const state = traceState(tr, at), keep = keepOf(steps, at);
  const prev = ranLine ? Object.assign({}, keepOf(steps, from), traceState(tr, from)) : {};
  const order = traceOrder(tr), names = order.filter(n => n in keep), active = names.filter(n => n in state);
  const ctx = animCtx(sol.c, state, order, ranLine ? prev : null), ctxKeep = animCtx(sol.c, keep, order, null);
  ctx.whole = ctxKeep.whole = wholeTree(tr);
  const ran = ranLine && at > from, d = ran ? (steps[at].d || {}) : {};
  const flow = ran ? flowNote(lines, st.line, steps[at].l, state, ctx.cu.fns) : null;
  const frame = ran ? frameNote(lines, st.line, steps[at].l, Object.keys(d).filter(n => d[n] && d[n].__del), flow) : null;
  const notes = ran ? stepNotes(flow, d, prev, state, ctx, false, frame)
    : ends ? ['<span class="flow info">↩️ 执行 <code>return</code>，交出答案' + (shortVal(tr.ret).length > 30 ? '（就是下面的最终答案）' : ' <i>' + esc(shortVal(tr.ret)) + '</i>') + '，整段代码跑完了</span>']
    : from === -1 ? active.map(n => describeChange(n, undefined, state[n], ctx)) : [];
  const marks = {}, hot = new Set();
  Object.keys(d).forEach(n => { if (!(d[n] && d[n].__del) && !sameVal(prev[n], state[n])) { marks[n] = addedMarks(prev[n], state[n]); hot.add(n); } });
  const vars = varsBlock({names: names, state: state, keep: keep, ctx: ctx, ctxKeep: ctxKeep, hot: hot, marks: marks, ret: tr.ret});
  return {
    st: st, at: at, ends: ends, idle: from === null, flow: flow,
    info: '<div class="scene-h' + (from === null ? ' idle' : '') + '">' + x.head + '</div>' +
      (notes.length || ran ? '<div class="step-chg"><span class="lbl">' + (from === -1 ? '一开始就有这些' : '这一行做了什么') + '</span>' +
        (notes.length ? notes.map(y => '<div>' + y + '</div>').join('') : '<div>没有改动任何东西（只是判断或跳转）</div>') + '</div>' : '') +
      (ends ? finalHTML(tr.ret) : ''),
    vars: names.length ? wholeTreeRow(tr, state, active, ctx) + vars : '<span class="anim-empty">这时候还没有任何东西</span>'
  };
}
/* the 讲解画面 keeps one size through the whole walkthrough: every step is measured in the background (fitSteps) */
const PF = {key: null, tr: null, w: 0, room: 0, h: {}, z: 1, gen: 0, timer: null, done: false, busy: false};
function playFit(el, tr, sol){
  const w = Math.round(el.getBoundingClientRect().width), room = Math.round(fitRoom(el)), steps = PLAY.steps;
  if (PF.key === steps && PF.tr === tr && Math.abs(PF.w - w) < 2 && PF.room === room && (PF.done || PF.busy)) { playFitApply(); return; }
  PF.key = steps; PF.tr = tr; PF.w = w; PF.room = room; PF.cols = false; PF.colsQ = undefined;
  const order = [];
  for (let k = steps.length - 1; k >= 0; k--) order.push(k);
  const part = sel => () => { const e = $('#anim'); return e && !e.hidden ? e.querySelector(sel) : null; };
  fitSteps({
    st: PF, order: order, zoom: 'vars',
    host: () => $('#anim'),
    alive: () => PLAY.on && PLAY.steps === steps && PF.key === steps,
    parts: {info: part('.scene-info:not(.fit-measure)'), vars: part('.anim-vars:not(.fit-measure)')},
    pic: k => scenePic(sol, tr, k) || {},
    apply: playFitApply,
    // too tall to fit even at the smallest zoom: the names that need little room go two to a line, if that helps
    retry: q => {
      if (PF.colsQ === undefined) { if (q >= 0.42) return false; PF.colsQ = q; PF.cols = true; playFitApply(); return true; }
      if (PF.cols && q < PF.colsQ * 1.03) { PF.cols = false; PF.colsQ = 0; playFitApply(); return true; }
      return false;
    },
    room: () => { const e = $('#anim'), v = e && e.querySelector('.anim-vars:not(.fit-measure)'); return v ? panelRoomFor(e, v) : 1e9; }
  });
}
function playFitApply(){
  const e = $('#anim');
  if (!e || e.hidden || !PLAY.on) return;
  const info = e.querySelector('.scene-info:not(.fit-measure)'), v = e.querySelector('.anim-vars:not(.fit-measure)');
  if (info) info.style.minHeight = (PF.h.info || 0) + 'px';
  if (v) { v.classList.toggle('cols', !!PF.cols); v.style.minHeight = (PF.h.vars || 0) + 'px'; v.style.zoom = PF.z < 1 ? String(PF.z) : ''; v.dataset.zoom = String(PF.z); }
}
function playScene(){
  const el = $('#anim');
  const p = curP(), sol = p && solsFor(p)[S.sol];
  const tr = sol && sol.tr && sol.tr.steps && sol.tr.steps.length ? sol.tr : null;
  if (!el || !PLAY.on || !tr) { if (PLAY.scene) sceneOff(); return; }
  const pic = scenePic(sol, tr, PLAY.i);
  if (!pic) return;
  const before = PLAY.scene && !el.hidden ? flipSnap(el) : null;
  stopMotion(el);
  el.hidden = false;
  animLayout(true);
  const mine = PF.key === PLAY.steps && PF.tr === tr, h = mine ? PF.h : {}, z = mine ? PF.z : 1;
  el.innerHTML =
    '<div class="anim-top">' + inputLine('讲解画面', tr.args, null, '用 ' + (p.src === 'ext' ? 'LeetCode' : 'NeetCode') + ' 的 Example 1 看每一行做了什么') + '</div>' +
    '<div class="scene-info" style="min-height:' + (h.info || 0) + 'px">' + pic.info + '</div>' +
    '<div class="anim-vars' + (pic.idle ? ' idle' : '') + (mine && PF.cols ? ' cols' : '') + '" data-zoom="' + z + '" style="min-height:' + (h.vars || 0) + 'px' + (z < 1 ? ';zoom:' + z : '') + '">' + pic.vars + '</div>';
  const row = pic.st.kind === 'line' ? document.querySelector('#codeBody .xl-row[data-line="' + pic.st.line + '"]') : null;
  markFlow($('#codeBody'), row, pic.flow);
  const first = !PLAY.scene;
  fitPanel();
  playFit(el, tr, sol);
  flipPlay(el, before, 480);
  if (first) panelIntoView(el);
  if (pic.ends && PLAY.cheered !== PLAY.i) { PLAY.cheered = PLAY.i; confetti(el.querySelector('.anim-final')); }
  else if (!pic.ends) PLAY.cheered = null;
  PLAY.scene = true; PLAY.sceneAt = pic.at;
}

/* ---------- 跟读高亮: the explanation lights up from left to right while it is read ---------- */
function readTarget(st){
  return st.kind === 'idea' ? document.querySelector('#codeBody .idea .idea-text')
    : document.querySelector('#codeBody .xl-row[data-line="' + st.line + '"] .ex-text');
}
function readStop(){
  document.querySelectorAll('#codeBody .reading').forEach(e => { e.classList.remove('reading', 'sync', 'hold'); e.style.backgroundSize = ''; e.style.removeProperty('--rd'); e.style.removeProperty('--rdl'); });
  PLAY.readEl = null;
}
function readStart(st, total){
  readStop();
  const el = readTarget(st);
  if (!el) return;
  PLAY.readEl = el;
  el.classList.add('reading');
  if (RMOTION.matches) { readSync(1); return; }
  const n = Math.max(1, st.text.length);
  el.style.setProperty('--rd', Math.round(total * (st.len || n) / n) + 'ms');     // only the explanation part is shown on the page
  el.style.setProperty('--rdl', Math.round(total * (st.pre || 0) / n) + 'ms');
}
function readSync(frac){
  const el = PLAY.readEl;
  if (!el) return;
  el.classList.add('sync');
  el.style.backgroundSize = Math.round(Math.max(0, Math.min(1, frac)) * 100) + '% 100%';
}
