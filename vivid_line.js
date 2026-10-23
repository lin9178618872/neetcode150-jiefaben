/* ---------- 🎬 逐句动画：点一行解析旁边的 🎬，单独看这一行在例子里每一次做了什么 ----------
   Every time line N ran in the recorded example becomes two pictures: just before it runs, and just after.
   Opens paused on the first one; ▶ 播放 / 下一步 move on, with the same moving pictures as 运行动画. */
const LV = {line: 0, sol: null, runs: [], pos: 0, playing: false, timer: null, opener: null, cheered: false};

/** the step indexes at which line n is about to run; the method's own def line gets [-1] (that is where the input arrives) */
function lvRuns(s, n){
  const tr = s && s.tr;
  if (!tr || !tr.steps || !tr.steps.length) return [];
  const out = [];
  tr.steps.forEach((x, k) => { if (x.l === n) out.push(k); });
  if (out.length) return out;
  const text = (s.c.split('\n')[n - 1] || '').trim();
  return tr.method && new RegExp('^def\\s+' + tr.method + '\\s*\\(').test(text) ? [-1] : [];
}
function lvBtn(n){
  return '<button type="button" class="lv-btn" data-line="' + n + '" aria-label="看第 ' + n + ' 行的动画" title="看动画：用例子里的真实数字，看这一行每一次做了什么">🎬</button>';
}
/** pictures: run j is pos 2j (before) and 2j+1 (after); the input line has only one picture */
function lvTotal(){ return LV.runs[0] === -1 ? 1 : LV.runs.length * 2; }
function lvOpen(n, opener){
  const p = curP(), s = p && solsFor(p)[S.sol];
  const runs = lvRuns(s, n);
  if (!runs.length) return;
  if (PLAY.on) stopPlay();
  if (ANIM.on && ANIM.playing) animToggle();
  lvClose();
  Object.assign(LV, {line: n, sol: s, runs: runs, pos: 0, playing: false, timer: null, opener: opener || null, cheered: false, infoH: 0, varsH: 0, zoom: 1});
  const line = s.c.split('\n')[n - 1] || '', ex = s.ex && s.ex[n - 1];
  const box = document.createElement('div');
  box.className = 'lv-back';
  box.innerHTML =
    '<div class="lv" role="dialog" aria-modal="true" aria-labelledby="lvTitle">' +
      '<div class="lv-h"><b id="lvTitle">🎬 第 ' + n + ' 行在做什么</b>' +
        '<button type="button" class="lv-x" aria-label="关闭（Esc）" title="关闭（Esc）">✕</button></div>' +
      '<pre class="lv-code"><code>' + hlLine(line.trim(), s.l) + '</code></pre>' +
      (ex ? '<p class="lv-ex"><span class="lv-ex-text">' + fmtEx(ex) + '</span>' + sayBtn('lv', '朗读这一行的解析') + '</p>' : '') +
      '<div class="lv-in">' + inputLine('例子', s.tr.args, s.tr.ret, '用页面「▶ 运行动画」的同一个例子') + '</div>' +
      '<div class="lv-bar">' +
        '<button type="button" data-lv="prev" aria-label="上一步">◀ 上一步</button>' +
        '<button type="button" data-lv="play" class="lv-play">▶ 播放</button>' +
        '<button type="button" data-lv="next" aria-label="下一步">下一步 ▶</button>' +
        '<span class="pos" id="lvPos"></span>' +
        '<label class="lv-rate">速度 <select id="lvRate">' + [0.25, 0.5, 1, 2].map(r => '<option value="' + r + '"' + (r === ANIM.rate ? ' selected' : '') + '>' + r + '×</option>').join('') + '</select></label>' +
      '</div>' +
      (LV.runs.length > 3 ? '<input type="range" class="lv-scrub" id="lvScrub" min="0" max="' + (LV.runs.length - 1) + '" value="0" aria-label="跳到第几次">' : '') +
      '<div class="anim lv-stage" id="lvStage"></div>' +
    '</div>';
  document.body.appendChild(box);
  document.documentElement.classList.add('lv-open');
  box.addEventListener('click', e => {
    if (e.target === box || e.target.closest('.lv-x')) { lvClose(); return; }
    const b = e.target.closest('[data-lv]');
    if (!b) return;
    const a = b.dataset.lv;
    if (a === 'play') lvToggle();
    else { lvPause(); lvGo(LV.pos + (a === 'next' ? 1 : -1), true); }
  });
  box.querySelector('#lvRate').onchange = e => { ANIM.rate = Number(e.target.value) || 0.5; ls.set('animRate2', ANIM.rate); };
  const sc = box.querySelector('#lvScrub');
  if (sc) sc.oninput = () => { lvPause(); lvGo(2 * Number(sc.value), false); };
  lvRender(false);
  lvFit(true);
  box.querySelector('.lv-x').focus({preventScroll: true});
}
function lvClose(){
  const box = document.querySelector('.lv-back');
  clearTimeout(LV.timer); LV.timer = null; LV.playing = false;
  clearTimeout(LV.fitTimer); LV.fitGen = (LV.fitGen || 0) + 1;
  if (!box) return;
  if (SAY.btn && box.contains(SAY.btn)) sayStop();
  stopMotion(box.querySelector('#lvStage'));
  box.remove();
  document.documentElement.classList.remove('lv-open');
  if (LV.opener && document.body.contains(LV.opener)) LV.opener.focus({preventScroll: true});
  LV.opener = null;
}
function lvPause(){ clearTimeout(LV.timer); LV.timer = null; LV.playing = false; lvBar(); }
function lvToggle(){
  if (LV.playing) { lvPause(); return; }
  LV.playing = true;
  if (LV.pos >= lvTotal() - 1) lvGo(0, false);           // at the end: start over
  lvBar();
  lvTick();
}
function lvTick(){
  clearTimeout(LV.timer);
  if (!LV.playing) return;
  if (LV.pos >= lvTotal() - 1) { lvPause(); return; }
  const before = LV.pos % 2 === 0;                          // look at "before" a moment, then let the line run
  LV.timer = setTimeout(() => { if (!LV.playing) return; lvGo(LV.pos + 1, true); lvTick(); }, (before ? 900 : 1900) / (ANIM.rate || 0.5));
}
function lvGo(pos, animate){
  LV.pos = Math.max(0, Math.min(lvTotal() - 1, pos));
  lvRender(animate);
}
function lvBar(){
  const box = document.querySelector('.lv-back');
  if (!box) return;
  const total = lvTotal(), runs = LV.runs[0] === -1 ? 1 : LV.runs.length, j = Math.floor(LV.pos / 2);
  const pl = box.querySelector('.lv-play');
  pl.textContent = LV.playing ? '⏸ 暂停' : (LV.pos >= total - 1 && total > 1 ? '↺ 重播' : '▶ 播放');
  pl.disabled = total < 2;
  box.querySelector('[data-lv="prev"]').disabled = LV.pos <= 0;
  box.querySelector('[data-lv="next"]').disabled = LV.pos >= total - 1;
  box.querySelector('#lvPos').textContent = LV.runs[0] === -1 ? '这一行只在开头接收一次输入'
    : '第 ' + (j + 1) + ' 次 / 共 ' + runs + ' 次 · ' + (LV.pos % 2 ? '跑完以后' : '跑之前');
  const sc = box.querySelector('#lvScrub'); if (sc) sc.value = String(j);
}
/** the picture of one position: line N just before (even pos) or just after (odd pos) its j-th run, as {info, vars, ends} */
function lvPic(pos){
  const s = LV.sol, tr = s.tr, steps = tr.steps, n = LV.line, lines = s.c.split('\n');
  const text = (lines[n - 1] || '').trim(), input = LV.runs[0] === -1;
  const j = Math.floor(pos / 2), k = input ? 0 : LV.runs[j], after = input || pos % 2 === 1;
  const last = !input && k >= steps.length - 1;
  // the names this line is about: the ones written in it, and the ones it changed
  const said = nm => (nm.indexOf('self.') === 0 ? text.indexOf(nm) >= 0 : new RegExp('(^|[^\\w.])' + nm.replace(/[$]/g, '\\$') + '(?!\\w)').test(text));
  const nx = !input && !last ? steps[k + 1] : null;
  // design problems: when a method ends, the recording first notes the next operation (no line, no changes) and only then
  // the change this last line made, mixed with the next call's inputs: take from it just the names this line writes
  const opNext = !!nx && !(nx.l > 0) && !nx.d;
  const ran = after && !input && !last;
  const d = input ? (steps[0].d || {}) : ran && !opNext ? (nx.d || {}) : {};
  if (ran && opNext) {
    // only what this line writes: `name = …`, `name += …`, `name[…] = …`, `name.append(…)` — not the next call's inputs
    const writes = nm => new RegExp('(^|[^\\w.])' + nm.replace(/[.$]/g, '\\$&') + '\\s*(=(?!=)|[-+*/%&|^]=|\\[|\\.\\w+\\s*\\()').test(text);
    const k2 = steps.findIndex((x, i) => i > k + 1 && x.d);
    if (k2 > 0) Object.keys(steps[k2].d).forEach(nm => { const v = steps[k2].d[nm]; if (writes(nm) && !(v && v.__del)) d[nm] = v; });
  }
  const at = input ? 0 : after && !opNext ? Math.min(steps.length - 1, k + 1) : k;
  const ends = after && !input && /^return\b/.test(text) && (last || !(steps[k + 1].l > 0))
    && tr.ret !== undefined && tr.ret !== null && !(tr.ret && tr.ret.__t === 'ops');
  const state = Object.assign(traceState(tr, at), ran && opNext ? d : {}), keep = Object.assign(keepOf(steps, at), ran && opNext ? d : {});
  const prev = input ? {} : Object.assign({}, keepOf(steps, k), traceState(tr, k));
  const order = traceOrder(tr);
  let names = order.filter(nm => nm in keep && (said(nm) || (nm in d && !(d[nm] && d[nm].__del))));
  if (!names.length) names = order.filter(nm => nm in state);
  const active = names.filter(nm => nm in state);
  const ctx = animCtx(s.c, state, order, ran ? prev : null), ctxKeep = animCtx(s.c, keep, order, null);
  ctx.whole = ctxKeep.whole = wholeTree(tr);
  const flow = ran && !opNext ? flowNote(lines, n, nx.l, state, ctx.cu.fns) : null;
  const frame = ran && !opNext ? frameNote(lines, n, nx.l, Object.keys(d).filter(x => d[x] && d[x].__del), flow) : null;
  const notes = input ? active.map(nm => describeChange(nm, undefined, state[nm], ctx))
    : ends ? ['<span class="flow info">↩️ 执行 <code>return</code>，交出答案 <i>' + esc(shortVal(tr.ret)) + '</i>，整段代码跑完了</span>']
    : ran ? stepNotes(flow, d, prev, state, ctx, false, frame).concat(opNext
      ? ['<span class="flow info">↩️ 这个方法做完了' + (nx.op ? '，接着做下一个操作 <code>' + esc(nx.op) + '</code>' : '') + '</span>'] : []) : [];
  const marks = {}, hot = new Set();
  if (ran || input) Object.keys(d).forEach(x => { if (!(d[x] && d[x].__del) && !sameVal(prev[x], state[x])) { marks[x] = addedMarks(prev[x], state[x]); hot.add(x); } });
  const head = input ? '这一行接收输入：例子的数据从这里进来'
    : after ? (ends ? '这一行交出了最终答案' : '第 ' + (j + 1) + ' 次跑完以后')
    : '第 ' + (j + 1) + ' 次，这一行马上要跑' + (j === 0 ? '<span class="lv-tip">按 ▶ 播放 或「下一步」，看它会做什么</span>' : '');
  const vars = varsBlock({names: names, state: state, keep: keep, ctx: ctx, ctxKeep: ctxKeep, hot: hot, marks: marks, ret: tr.ret});
  return {ends: ends,
    info: '<div class="scene-h' + (after ? '' : ' idle') + '">' + head + '</div>' +
      (after ? '<div class="step-chg"><span class="lbl">' + (input ? '一开始就有这些' : '这一行做了什么') + '</span>' +
        (notes.length ? notes.map(x => '<div>' + x + '</div>').join('') : '<div>没有改动任何东西（只是判断或跳转）</div>') + '</div>' : '') +
      (ends ? finalHTML(tr.ret) : '') +
      (last && !ends && after ? '<div class="anim-note">例子录到这里就停了（太长，只录了前面一部分）</div>' : ''),
    vars: names.length ? wholeTreeRow(tr, state, active, ctx) + vars : '<span class="anim-empty">这时候还没有任何东西</span>'};
}
/** draw the picture of LV.pos; its two boxes keep the size of the biggest picture of this line (lvFit) */
function lvRender(animate){
  const box = document.querySelector('.lv-back'), el = box && box.querySelector('#lvStage');
  if (!el) return;
  const pic = lvPic(LV.pos), z = LV.zoom || 1;
  const snap = animate && !RMOTION.matches ? flipSnap(el) : null;
  stopMotion(el);
  el.innerHTML = '<div class="scene-info" style="min-height:' + (LV.infoH || 0) + 'px">' + pic.info + '</div>' +
    '<div class="anim-vars" data-zoom="' + z + '" style="min-height:' + (LV.varsH || 0) + 'px' + (z < 1 ? ';zoom:' + z : '') + '">' + pic.vars + '</div>';
  if (snap) flipPlay(el, snap, animDur(ANIM.rate));
  if (pic.ends && !LV.cheered) { LV.cheered = true; confetti(el.querySelector('.anim-final')); }
  lvBar();
}
/** measure every picture of this line (the last one first, the rest in the background), then size the two boxes for the
    biggest one and shrink the picture if the window would otherwise need scrolling */
function lvFit(reset){
  const box = document.querySelector('.lv-back'), el = box && box.querySelector('#lvStage');
  if (!el) return;
  clearTimeout(LV.fitTimer);
  if (reset) { LV.infoH = 0; LV.varsH = 0; LV.zoom = 1; }
  const gen = LV.fitGen = (LV.fitGen || 0) + 1, total = lvTotal(), order = [total - 1];
  for (let p = 0; p < total - 1; p++) order.push(p);
  let at = 0;
  const work = () => {
    if (gen !== LV.fitGen || !el.isConnected) return;
    const vl = el.querySelector('.anim-vars:not(.fit-measure)'), il = el.querySelector('.scene-info:not(.fit-measure)');
    if (!vl || !il) return;
    const mv = fitMeasurer(el, vl, 'v'), mi = fitMeasurer(el, il, 'i'), t0 = performance.now();
    mv.style.zoom = '1';
    let grew = false;
    while (at < order.length && performance.now() - t0 < 14) {
      const pic = lvPic(order[at++]);
      mv.innerHTML = pic.vars; mi.innerHTML = pic.info;
      const hv = Math.ceil(mv.getBoundingClientRect().height - 0.01), hi = Math.ceil(mi.getBoundingClientRect().height - 0.01);   // whole pixels, rounded up
      if (hv > LV.varsH) { LV.varsH = hv; grew = true; }
      if (hi > LV.infoH) { LV.infoH = hi; grew = true; }
    }
    mv.innerHTML = mi.innerHTML = '';
    if (grew) lvFitApply();
    if (at < order.length) LV.fitTimer = setTimeout(work, 16); else { mv.remove(); mi.remove(); }
  };
  work();
}
function lvFitApply(){
  const box = document.querySelector('.lv-back'), lv = box && box.querySelector('.lv'), el = box && box.querySelector('#lvStage');
  if (!el) return;
  const info = el.querySelector('.scene-info:not(.fit-measure)'), vars = el.querySelector('.anim-vars:not(.fit-measure)');
  if (info) info.style.minHeight = LV.infoH + 'px';
  const room = parseFloat(getComputedStyle(lv).maxHeight) || window.innerHeight - 32;
  if (vars) LV.zoom = fitZoom(lv, vars, LV.varsH, room, 0);
}
if (typeof document !== 'undefined') {
  document.addEventListener('click', e => {
    const b = e.target.closest && e.target.closest('.lv-btn');
    if (b) { e.preventDefault(); lvOpen(+b.dataset.line, b); }
  });
  // while the window is open, the keys belong to it (← → 空格 Esc), not to the page behind
  window.addEventListener('keydown', e => {
    if (!document.querySelector('.lv-back')) return;
    if (e.key === 'Tab') return;
    if (e.target && e.target.matches && e.target.matches('select, input')) { if (e.key === 'Escape') lvClose(); return; }
    e.stopPropagation();
    if (e.key === 'Escape') { e.preventDefault(); lvClose(); }
    else if (e.key === 'ArrowRight') { e.preventDefault(); lvPause(); lvGo(LV.pos + 1, true); }
    else if (e.key === 'ArrowLeft') { e.preventDefault(); lvPause(); lvGo(LV.pos - 1, true); }
    else if (e.key === ' ') { e.preventDefault(); lvToggle(); }
  }, true);
}
