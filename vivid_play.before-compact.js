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
function playScene(){
  const el = $('#anim');
  const p = curP(), sol = p && solsFor(p)[S.sol];
  const tr = sol && sol.tr && sol.tr.steps && sol.tr.steps.length ? sol.tr : null;
  if (!el || !PLAY.on || !tr) { if (PLAY.scene) sceneOff(); return; }
  const st = PLAY.steps[PLAY.i] || {}, lines = sol.c.split('\n'), steps = tr.steps;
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
    at = PLAY.sceneAt !== undefined ? PLAY.sceneAt : 0; from = null;
    head = noteLines(lines).has(st.line) ? '这是写给人看的说明，电脑不运行它，画面不变'
      : /^(class|from|import|def)\b/.test(text) ? '这一行是在做准备，例子运行时不会单独跑它，画面不变'
      : '这次的例子没有走到这一行，画面不变';
  }
  const ends = !!info && /^return\b/.test(text) && (info.first === steps.length - 1 || !(steps[info.first + 1].l > 0))
    && tr.ret !== undefined && tr.ret !== null && !(tr.ret && tr.ret.__t === 'ops');
  if (ends) { at = info.first; head = '例子里，第 ' + st.line + ' 行交出了最终答案'; }
  const ranLine = from !== null && from >= 0;
  const state = traceState(tr, at), keep = keepOf(steps, at);
  const prev = ranLine ? Object.assign({}, keepOf(steps, from), traceState(tr, from)) : {};
  const order = traceOrder(tr), names = order.filter(n => n in keep), active = names.filter(n => n in state);
  const ctx = animCtx(sol.c, state, order, ranLine ? prev : null), ctxKeep = animCtx(sol.c, keep, order, null);
  ctx.whole = ctxKeep.whole = wholeTree(tr);
  const ran = ranLine && at > from, d = ran ? (steps[at].d || {}) : {};
  const flow = ran ? flowNote(lines, st.line, steps[at].l, state, ctx.cu.fns) : null;
  const frame = ran ? frameNote(lines, st.line, steps[at].l, Object.keys(d).filter(k => d[k] && d[k].__del), flow) : null;
  const notes = ran ? stepNotes(flow, d, prev, state, ctx, false, frame)
    : ends ? ['<span class="flow info">↩️ 执行 <code>return</code>，交出答案 <i>' + esc(shortVal(tr.ret)) + '</i>，整段代码跑完了</span>']
    : from === -1 ? active.map(n => describeChange(n, undefined, state[n], ctx)) : [];
  const marks = {}, hot = new Set();
  Object.keys(d).forEach(k => { if (!(d[k] && d[k].__del) && !sameVal(prev[k], state[k])) { marks[k] = addedMarks(prev[k], state[k]); hot.add(k); } });
  const hasRet = tr.ret !== undefined && tr.ret !== null && !(tr.ret && tr.ret.__t === 'ops');
  const locals = names.filter(n => n.indexOf('self.') !== 0), selfs = names.filter(n => n.indexOf('self.') === 0);
  const varRow = n => {
    if (!(n in state)) return goneRow(n, keep[n], keep, ctxKeep);
    const isAns = hasRet && sameVal(state[n], tr.ret);
    return '<div class="vr' + (hot.has(n) ? ' hot' : '') + (isAns ? ' isans' : '') + '" data-fk="' + esc('row:' + n) + '" data-fe="fade" data-fx="fade">' +
      '<div class="vr-n">' + esc(n) + (isAns ? '<span class="badge">答案</span>' : '') + '</div>' +
      '<div class="vr-v">' + valueHTML(n, state[n], state, marks[n], ctx) + '</div></div>';
  };
  const argTxt = Object.keys(tr.args || {}).map(k => k + '=' + shortVal(tr.args[k])).join(', ');
  const before = PLAY.scene && !el.hidden ? flipSnap(el) : null;
  stopMotion(el);
  el.hidden = false;
  animLayout(true);
  el.innerHTML =
    '<div class="anim-top"><div class="anim-h"><span class="tag">讲解画面</span>' +
      (argTxt ? '<span>例子 <code>' + esc(argTxt) + '</code></span>' : '<span>用 ' + (p.src === 'ext' ? 'LeetCode' : 'NeetCode') + ' 的 Example 1 看每一行做了什么</span>') + '</div></div>' +
    '<div class="scene-info" style="min-height:' + (PLAY.infoH || 0) + 'px">' +
    '<div class="scene-h' + (from === null ? ' idle' : '') + '">' + head + '</div>' +
    (notes.length || ran ? '<div class="step-chg"><span class="lbl">' + (from === -1 ? '一开始就有这些' : '这一行做了什么') + '</span>' +
      (notes.length ? notes.map(x => '<div>' + x + '</div>').join('') : '<div>没有改动任何东西（只是判断或跳转）</div>') + '</div>' : '') +
    (ends ? '<div class="anim-final pop"><span class="lbl">🎉 跑完啦 · 最终答案</span><div>' + valueHTML('__ret', tr.ret, {}) + '</div></div>' : '') +
    '</div>' +
    '<div class="anim-vars' + (from === null ? ' idle' : '') + '">' + (names.length
      ? wholeTreeRow(tr, state, active, ctx) + locals.map(varRow).join('') + (selfs.length ? '<div class="anim-note">self 这个盒子里记着的东西</div>' + selfs.map(varRow).join('') : '')
      : '<span class="anim-empty">这时候还没有任何东西</span>') + '</div>';
  const row = st.kind === 'line' ? document.querySelector('#codeBody .xl-row[data-line="' + st.line + '"]') : null;
  markFlow($('#codeBody'), row, flow);
  const first = !PLAY.scene, infoBox = el.querySelector('.scene-info');
  if (infoBox) PLAY.infoH = Math.max(PLAY.infoH || 0, infoBox.offsetHeight);
  flipPlay(el, before, 480);
  fitPanel();
  if (first) panelIntoView(el);
  if (ends && PLAY.cheered !== PLAY.i) { PLAY.cheered = PLAY.i; confetti(el.querySelector('.anim-final')); }
  else if (!ends) PLAY.cheered = null;
  PLAY.scene = true; PLAY.sceneAt = at;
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
