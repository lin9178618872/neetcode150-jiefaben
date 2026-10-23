//@@renderAnim
function renderAnim(){
  const el = $('#anim'); if (!el || !ANIM.on || !ANIM.tr) return;
  const tr = ANIM.tr, steps = tr.steps, st = steps[ANIM.i] || {};
  const before = !el.hidden && ANIM.shown === tr && Math.abs(ANIM.i - ANIM.lastI) === 1 ? flipSnap(el) : null;   // only one step apart: slide
  el.hidden = false;
  animLayout(true);
  const b = $('#animBtn'); if (b) b.textContent = '结束动画';
  const state = animState(ANIM.i), changed = st.d || {};
  // names from other layers (a call, recursion) stay on screen, greyed: keep = the last value of every name seen so far
  const keep = keepOf(steps, ANIM.i), prevState = Object.assign({}, keepOf(steps, ANIM.i - 1), animState(ANIM.i - 1));
  const marks = {}, hot = new Set();
  Object.keys(changed).forEach(k => { if (!(changed[k] && changed[k].__del) && !sameVal(prevState[k], state[k])) { marks[k] = addedMarks(prevState[k], state[k]); hot.add(k); } });
  const sol = solsFor(curP())[S.sol];
  const codeLines = sol.c.split('\n');
  const ctx = animCtx(sol.c, state, ANIM.order, prevState), ctxKeep = animCtx(sol.c, keep, ANIM.order, null);
  ctx.whole = ctxKeep.whole = wholeTree(tr);
  const lineTxt = st.l > 0 ? (codeLines[st.l - 1] || '').replace(/^\s+/, '') : '';
  const lineEx = st.l > 0 && Array.isArray(sol.ex) ? (sol.ex[st.l - 1] || '') : '';
  const kk = st.l > 0 ? keyMap(sol).get(st.l) : null;
  const prevL = ANIM.i > 0 ? (steps[ANIM.i - 1] || {}).l : 0;
  const flow = ANIM.i > 0 ? flowNote(codeLines, prevL, st.l, state, ctx.cu.fns) : null;
  const frame = ANIM.i > 0 ? frameNote(codeLines, prevL, st.l, Object.keys(changed).filter(k => changed[k] && changed[k].__del), flow) : null;
  const changeTxt = stepNotes(flow, changed, prevState, state, ctx, false, frame);
  const argTxt = Object.keys(tr.args || {}).map(k => k + '=' + shortVal(tr.args[k])).join(', ');
  const names = ANIM.order.filter(n => n in keep), active = names.filter(n => n in state);
  const locals = names.filter(n => n.indexOf('self.') !== 0), selfs = names.filter(n => n.indexOf('self.') === 0);
  const hasRet = tr.ret !== undefined && tr.ret !== null && !(tr.ret && tr.ret.__t === 'ops');
  const varRow = n => {
    if (!(n in state)) return goneRow(n, keep[n], keep, ctxKeep);
    const isAns = hasRet && sameVal(state[n], tr.ret);
    return '<div class="vr' + (hot.has(n) ? ' hot' : '') + (isAns ? ' isans' : '') + '" data-fk="' + esc('row:' + n) + '" data-fe="fade" data-fx="fade">' +
      '<div class="vr-n">' + esc(n) + (isAns ? '<span class="badge">答案</span>' : '') + '</div>' +
      '<div class="vr-v">' + valueHTML(n, state[n], state, marks[n], ctx) + '</div></div>';
  };
  const atEnd = ANIM.i >= steps.length - 1, showRet = tr.ret !== undefined && tr.ret !== null;
  stopMotion(el);
  el.innerHTML =
    '<div class="anim-top">' +
    '<div class="anim-h"><span class="tag">运行动画</span>' +
      (argTxt ? '<span>输入 <code>' + esc(argTxt) + '</code></span>' : '<span>按 ' + (curP().src === 'ext' ? 'LeetCode' : 'NeetCode') + ' 的 Example 1 运行</span>') +
      (showRet ? '<span>返回 <span class="ret">' + esc(shortVal(tr.ret)) + '</span></span>' : '') +
    '</div>' +
    '<div class="anim-bar">' +
      '<div class="ab-row">' +
        '<button type="button" id="anPrev" aria-label="上一步" title="上一步">◀◀</button>' +
        '<button type="button" id="anToggle">' + (ANIM.playing ? '⏸ 暂停' : '▶ 播放') + '</button>' +
        '<button type="button" id="anNext" aria-label="下一步" title="下一步">▶▶</button>' +
        '<span class="pos">' + (ANIM.i + 1) + ' / ' + steps.length + ' 步</span>' +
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
    (st.op ? '<div class="anim-op">▶ 现在执行：' + esc(st.op) + '</div>' : '') +
    (st.l > 0 && ANIM.card ? '<div class="step-card" style="min-height:' + (ANIM.cardH || 0) + 'px">' +
        '<div class="step-line"><span class="ln">即将执行 · 第 ' + st.l + ' 行</span>' + (kk ? keyBadge(kk) : '') + '<pre><code>' + hlLine(lineTxt, sol.l) + '</code></pre></div>' +
        (lineEx ? '<div class="step-ex">' + fmtEx(lineEx) + '</div>' : '') +
        (kk ? '<div class="step-key"><b>★ 为什么这行关键：</b>' + fmtEx(kk.why) + '</div>' : '') +
        '<div class="step-chg"><span class="lbl">刚刚发生了什么</span>' +
          (changeTxt.length ? changeTxt.map(x => '<div>' + x + '</div>').join('') : '<div>上一行没有改动任何东西（只是判断或跳转）</div>') + '</div>' +
      '</div>' : '') +
    (atEnd && showRet
      ? '<div class="anim-final pop"><span class="lbl">🎉 跑完啦 · 最终答案</span><div>' + valueHTML('__ret', tr.ret, {}) + '</div></div>'
      : '') +
    '<div class="anim-vars">' + (locals.length || selfs.length
      ? wholeTreeRow(tr, state, active, ctx) + locals.map(varRow).join('') + (selfs.length ? '<div class="anim-note">self 这个盒子里记着的东西</div>' + selfs.map(varRow).join('') : '')
      : '<span class="anim-empty">这一步还没有任何东西</span>') + '</div>' +
    (tr.trunc ? '<p class="anim-note">这题步数很多，动画只录了前 ' + steps.length + ' 步。</p>' : '');
  $('#anPrev').onclick = () => { ANIM.playing = false; animGo(ANIM.i - 1); };
  $('#anNext').onclick = () => { ANIM.playing = false; animGo(ANIM.i + 1); };
  $('#anToggle').onclick = animToggle;
  $('#anReplay').onclick = replayAnim;
  $('#anStop').onclick = stopAnim;
  $('#anSeek').oninput = e => { ANIM.playing = false; clearTimeout(ANIM.timer); animGo(+e.target.value); };
  $('#anRate').onchange = e => { ANIM.rate = Number(e.target.value) || 0.5; ls.set('animRate2', ANIM.rate); };
  $('#anFollow').onchange = e => { FOLLOW = e.target.checked; ls.set('follow', FOLLOW); };
  $('#anCard').onclick = () => { ANIM.card = !ANIM.card; ls.set('animCard', ANIM.card); ANIM.cardH = 0; renderAnim(); };
  markFlow($('#codeBody'), prevL > 0 ? document.querySelector('#codeBody .xl-row[data-line="' + prevL + '"]') : null, flow);
  const card = el.querySelector('.step-card');
  if (card) ANIM.cardH = Math.max(ANIM.cardH || 0, card.offsetHeight);
  flipPlay(el, before, animDur(ANIM.rate));
  fitPanel();
  if (!before && ANIM.i === 0) panelIntoView(el);
  if (atEnd && showRet) { if (ANIM.cheered !== tr) { ANIM.cheered = tr; confetti(el.querySelector('.anim-final')); } }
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
