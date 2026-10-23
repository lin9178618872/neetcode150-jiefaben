//@@renderAnim
/* 运行动画: every step is drawn by animPic() alone (no side effects), so every step can also be drawn out of sight to find
   the tallest one: from step 1 on, every box of the panel already has the height of its tallest step (AF, fitSteps() in
   vivid_fit.js), the picture shrinks once if the panel would otherwise need scrolling, and nothing moves when you step.
   A design problem keeps a 「现在执行」 row (the operation being run); the final answer has its place from the start. */
const AF = {key: null, card: null, w: 0, room: 0, h: {}, z: 1, gen: 0, timer: null, done: false, busy: false};
const ANIM_WAIT = '<div class="anim-final anim-wait"><span class="lbl">🎉 最终答案</span><code class="fin">最后一步揭晓</code></div>';
/** the operation being run at each step of a design problem's recording (the latest op marker so far); null for others */
function animOps(tr){
  if (tr.__ops !== undefined) return tr.__ops;
  let cur = '';
  const a = tr.steps.map(st => (st.op ? (cur = st.op) : cur));
  return (tr.__ops = tr.steps.some(st => st.op) ? a : null);
}
function animPic(tr, sol, i){
  const steps = tr.steps, st = steps[i] || {}, order = traceOrder(tr), codeLines = sol.c.split('\n');
  const state = traceState(tr, i), keep = keepOf(steps, i), changed = st.d || {};
  // names from other layers (a call, recursion) stay on screen, greyed: keep = the last value of every name seen so far
  const prevState = Object.assign({}, keepOf(steps, i - 1), traceState(tr, i - 1));
  const marks = {}, hot = new Set();
  Object.keys(changed).forEach(k => { if (!(changed[k] && changed[k].__del) && !sameVal(prevState[k], state[k])) { marks[k] = addedMarks(prevState[k], state[k]); hot.add(k); } });
  const ctx = animCtx(sol.c, state, order, prevState), ctxKeep = animCtx(sol.c, keep, order, null);
  ctx.whole = ctxKeep.whole = wholeTree(tr);
  const prevL = i > 0 ? (steps[i - 1] || {}).l : 0;
  const flow = i > 0 ? flowNote(codeLines, prevL, st.l, state, ctx.cu.fns) : null;
  const frame = i > 0 ? frameNote(codeLines, prevL, st.l, Object.keys(changed).filter(k => changed[k] && changed[k].__del), flow) : null;
  const names = order.filter(n => n in keep), active = names.filter(n => n in state);
  const ops = animOps(tr), showRet = tr.ret !== undefined && tr.ret !== null;
  let card = '';
  if (ANIM.card && st.l > 0) {
    const changeTxt = stepNotes(flow, changed, prevState, state, ctx, false, frame);
    const lineTxt = (codeLines[st.l - 1] || '').replace(/^\s+/, ''), lineEx = Array.isArray(sol.ex) ? (sol.ex[st.l - 1] || '') : '';
    const kk = keyMap(sol).get(st.l);
    card = '<div class="step-line"><span class="ln">即将执行 · 第 ' + st.l + ' 行</span>' + (kk ? keyBadge(kk) : '') + '<pre><code>' + hlLine(lineTxt, sol.l) + '</code></pre></div>' +
      (lineEx ? '<div class="step-ex">' + fmtEx(lineEx) + '</div>' : '') +
      (kk ? '<div class="step-key"><b>★ 为什么这行关键：</b>' + fmtEx(kk.why) + '</div>' : '') +
      '<div class="step-chg"><span class="lbl">刚刚发生了什么</span>' +
        (changeTxt.length ? changeTxt.map(x => '<div>' + x + '</div>').join('') : '<div>上一行没有改动任何东西（只是判断或跳转）</div>') + '</div>';
  } else if (ANIM.card) {                                   // a design problem moves on to its next operation
    card = '<div class="step-line"><span class="ln">开始下一个操作</span><pre><code>' + esc(st.op || '') + '</code></pre></div>' +
      '<div class="step-chg"><span class="lbl">刚刚发生了什么</span><div>' + (i > 0 ? '上一个操作做完了，接着做这一个' : '准备开始第一个操作') + '</div></div>';
  }
  return {
    st: st, prevL: prevL, flow: flow, end: i >= steps.length - 1 && showRet,
    op: ops ? '▶ 现在执行：' + (ops[i] ? esc(ops[i]) : '（还没开始）') : '',
    card: card,
    vars: names.length ? wholeTreeRow(tr, state, active, ctx) + varsBlock({names: names, state: state, keep: keep, ctx: ctx, ctxKeep: ctxKeep, hot: hot, marks: marks, ret: tr.ret})
      : '<span class="anim-empty">这一步还没有任何东西</span>',
    fin: !showRet ? '' : i >= steps.length - 1 ? finalHTML(tr.ret) : ANIM_WAIT
  };
}
/** size the panel's boxes for this recording (again when the panel's width or room changed, or 说明 was turned on/off) */
function animFit(el, tr, sol){
  if (!el || !el.querySelector('.anim-vars')) return;
  const w = Math.round(el.getBoundingClientRect().width), room = Math.round(fitRoom(el)), card = !!ANIM.card;
  if (AF.key === tr && AF.card === card && Math.abs(AF.w - w) < 2 && AF.room === room && (AF.done || AF.busy)) { animFitApply(); return; }
  AF.key = tr; AF.card = card; AF.w = w; AF.room = room;
  const n = tr.steps.length, order = [n - 1];
  for (let k = 0; k < n - 1; k++) order.push(k);
  const part = sel => () => { const e = $('#anim'); return e && !e.hidden ? e.querySelector(sel) : null; };
  fitSteps({
    st: AF, order: order, zoom: 'vars',
    host: () => $('#anim'),
    alive: () => ANIM.on && ANIM.tr === tr && AF.key === tr,
    parts: {op: part('.anim-op'), card: part('.step-card'), vars: part('.anim-vars:not(.fit-measure)'), fin: part('.anim-fin')},
    pic: i => animPic(tr, sol, i),
    apply: animFitApply,
    room: () => { const e = $('#anim'), v = e && e.querySelector('.anim-vars:not(.fit-measure)'); return v ? panelRoomFor(e, v) : 1e9; }
  });
}
function animFitApply(){
  const e = $('#anim');
  if (!e || e.hidden) return;
  [['.anim-op', 'op'], ['.step-card', 'card'], ['.anim-fin', 'fin']].forEach(x => { const b = e.querySelector(x[0] + ':not(.fit-measure)'); if (b) b.style.minHeight = (AF.h[x[1]] || 0) + 'px'; });
  const v = e.querySelector('.anim-vars:not(.fit-measure)');
  if (v) { v.style.minHeight = (AF.h.vars || 0) + 'px'; v.style.zoom = AF.z < 1 ? String(AF.z) : ''; v.dataset.zoom = String(AF.z); }
}
function renderAnim(){
  const el = $('#anim'); if (!el || !ANIM.on || !ANIM.tr) return;
  const tr = ANIM.tr, steps = tr.steps, sol = solsFor(curP())[S.sol];
  const before = !el.hidden && ANIM.shown === tr && Math.abs(ANIM.i - ANIM.lastI) === 1 ? flipSnap(el) : null;   // only one step apart: slide
  el.hidden = false;
  animLayout(true);
  const b = $('#animBtn'); if (b) b.textContent = '结束动画';
  const pic = animPic(tr, sol, ANIM.i), mine = AF.key === tr && AF.card === !!ANIM.card, h = mine ? AF.h : {}, z = mine ? AF.z : 1;
  const mh = k => ' style="min-height:' + (h[k] || 0) + 'px"';
  stopMotion(el);
  el.innerHTML =
    '<div class="anim-top">' +
    inputLine('运行动画', tr.args, tr.ret, '按 ' + (curP().src === 'ext' ? 'LeetCode' : 'NeetCode') + ' 的 Example 1 运行') +
    '<div class="anim-bar">' +
      '<div class="ab-row">' +
        '<button type="button" id="anPrev" aria-label="上一步" title="上一步">◀◀</button>' +
        '<button type="button" id="anToggle">' + (ANIM.playing ? '⏸ 暂停' : '▶ 播放') + '</button>' +
        '<button type="button" id="anNext" aria-label="下一步" title="下一步">▶▶</button>' +
        '<span class="pos" style="min-width:' + (String(steps.length).length * 2 + 4) + 'ch">' + (ANIM.i + 1) + ' / ' + steps.length + ' 步</span>' +
        '<span class="sp"></span>' +
        '<select id="anRate" aria-label="速度" title="播放速度">' + [0.5, 1, 2, 4].map(r => '<option value="' + r + '"' + (r === ANIM.rate ? ' selected' : '') + '>' + r + '×</option>').join('') + '</select>' +
        '<button type="button" id="anReplay" aria-label="重新播放" title="重新播放">↻</button>' +
      '</div>' +
      '<div class="ab-row">' +
        '<input type="range" id="anSeek" min="0" max="' + (steps.length - 1) + '" value="' + ANIM.i + '" aria-label="进度">' +
        '<label title="左边的代码跟着当前行滚动"><input type="checkbox" id="anFollow"' + (FOLLOW ? ' checked' : '') + '> 跟随</label>' +
        '<button type="button" id="anCard" aria-pressed="' + !!ANIM.card + '" title="「即将执行」这一行和它的解释、刚刚发生了什么">' + (ANIM.card ? '隐藏说明' : '显示说明') + '</button>' +
        '<button type="button" id="anStop" title="结束动画">结束</button>' +
      '</div>' +
    '</div>' +
    '</div>' +
    (pic.op ? '<div class="anim-op"' + mh('op') + '>' + pic.op + '</div>' : '') +
    (pic.card ? '<div class="step-card"' + mh('card') + '>' + pic.card + '</div>' : '') +
    '<div class="anim-vars" data-zoom="' + z + '" style="min-height:' + (h.vars || 0) + 'px' + (z < 1 ? ';zoom:' + z : '') + '">' + pic.vars + '</div>' +
    (pic.fin ? '<div class="anim-fin"' + mh('fin') + '>' + pic.fin + '</div>' : '') +
    (tr.trunc ? '<p class="anim-note">这题步数很多，动画只录了前 ' + steps.length + ' 步。</p>' : '');
  $('#anPrev').onclick = () => { ANIM.playing = false; animGo(ANIM.i - 1); };
  $('#anNext').onclick = () => { ANIM.playing = false; animGo(ANIM.i + 1); };
  $('#anToggle').onclick = animToggle;
  $('#anReplay').onclick = replayAnim;
  $('#anStop').onclick = stopAnim;
  $('#anSeek').oninput = e => { ANIM.playing = false; clearTimeout(ANIM.timer); animGo(+e.target.value); };
  $('#anRate').onchange = e => { ANIM.rate = Number(e.target.value) || 0.5; ls.set('animRate2', ANIM.rate); };
  $('#anFollow').onchange = e => { FOLLOW = e.target.checked; ls.set('follow', FOLLOW); };
  $('#anCard').onclick = () => { ANIM.card = !ANIM.card; ls.set('animCard', ANIM.card); renderAnim(); };
  markFlow($('#codeBody'), pic.prevL > 0 ? document.querySelector('#codeBody .xl-row[data-line="' + pic.prevL + '"]') : null, pic.flow);
  fitPanel();
  animFit(el, tr, sol);
  flipPlay(el, before, animDur(ANIM.rate));
  if (!before && ANIM.i === 0) panelIntoView(el);
  if (pic.end) { if (ANIM.cheered !== tr) { ANIM.cheered = tr; confetti(el.querySelector('.anim-final')); } }
  else ANIM.cheered = null;
  ANIM.lastI = ANIM.i; ANIM.shown = tr;
}

//@@bpPaint
function bpPaint(){
  const tr = bpTrace(); if (!tr) return;
  const box = document.querySelector('.bs-code[data-key="' + BP.key + '"]'); if (!box) return;
  const step = tr.steps[BP.i] || {};
  box.querySelectorAll('.br-badge').forEach(e => e.remove());            // before reading the code back from the page
  const rows = [...box.querySelectorAll('.bl')];
  rows.forEach(el => el.classList.toggle('on', +el.dataset.l === step.l));
  const {st, order} = bpState(BP.i);
  const prev = BP.i > 0 ? bpState(BP.i - 1).st : {};
  const changed = step.d || {};
  const stage = box.querySelector('.bs-stage');
  const before = !stage.hidden && BP.shown === BP.key && Math.abs(BP.i - BP.lastI) === 1 ? flipSnap(stage) : null;
  const lines = rows.map(el => el.textContent.replace(/ /g, ' '));
  const ctx = animCtx(lines.join('\n'), st, order, prev);
  const prevL = BP.i > 0 ? (tr.steps[BP.i - 1] || {}).l : 0;
  const flow = BP.i > 0 ? flowNote(lines, prevL, step.l, st, ctx.cu.fns) : null;
  const notes = stepNotes(flow, changed, prev, st, ctx, true);
  const out = tr.out || '', outNow = out.slice(0, step.o || 0), outPrev = BP.i > 0 ? out.slice(0, (tr.steps[BP.i - 1] || {}).o || 0) : '';
  const fresh = outNow.length > outPrev.length && outNow.indexOf(outPrev) === 0 ? outNow.slice(outPrev.length) : '';
  stage.hidden = false;
  stopMotion(stage);
  stage.innerHTML =
    (BP.i > 0 && notes.length ? '<div class="bs-now"><span class="lbl">刚刚</span>' + notes.map(x => '<div>' + x + '</div>').join('') + '</div>' : '') +
    (order.length ? '<div class="lbl">变量</div><div class="vars">' + order.map(n => {
      const hi = n in changed && !(changed[n] && changed[n].__del) ? addedMarks(prev[n], st[n]) : null;
      return '<div class="vr' + (n in changed ? ' hot' : '') + '" data-fk="' + esc('row:' + n) + '" data-fe="fade" data-fx="fade"><div class="vr-n">' + esc(n) + '</div>' +
        '<div class="vr-v">' + valueHTML(n, st[n], st, hi, ctx) + '</div></div>';
    }).join('') + '</div>' : '') +
    '<div class="lbl">' + (step.l > 0 ? '执行到第 ' + step.l + ' 行' : '运行结束') + ' · print 输出</div>' +
    '<div class="outbox">' + esc(outNow.slice(0, outNow.length - fresh.length)) + (fresh ? '<span class="out-new">' + esc(fresh) + '</span>' : '') + '</div>';
  flipPlay(stage, before, animDur(BP.rate * 700 / 900));
  BP.lastI = BP.i; BP.shown = BP.key;
  if (flow && flow.badge && prevL > 0 && rows[prevL - 1]) markFlow(box, rows[prevL - 1], flow);
  const bar = box.querySelector('.bs-play');
  bar.innerHTML =
    '<button type="button" class="bs-prev">◀◀</button>' +
    '<button type="button" class="bs-toggle">' + (BP.playing ? '⏸ 暂停' : '▶ 播放') + '</button>' +
    '<button type="button" class="bs-next">▶▶</button>' +
    '<span class="pos">' + (BP.i + 1) + ' / ' + tr.steps.length + ' 步</span>' +
    '<button type="button" class="bs-replay">↻ 重播</button>' +
    '<label class="pos">速度 <select class="bs-rate">' + [0.5, 1, 2, 4].map(r =>
      '<option value="' + r + '"' + (r === BP.rate ? ' selected' : '') + '>' + r + '×</option>').join('') + '</select></label>' +
    '<span class="sp"></span><button type="button" class="bs-copy">复制这段</button>' +
    '<button type="button" class="bs-stopbtn">结束</button>' +
    (tr.trunc ? '<span class="pos">（步数太多，只录了前 ' + (tr.steps.length - 1) + ' 步）</span>' : '');
}
