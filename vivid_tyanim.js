/* ---------- 🎬 题意动画：照着题意卡的例子，一步一步演给你看「题目要你做什么」 ----------
   Data: p.ti.anim = [{say, items?, ans?}, …] (tiyi/anim/<id>.json). A step without items keeps the previous step's picture.
   Item types: arr, str, grid, tree, list, graph, iv, num, text — each piece carries data-fk, so flipPlay() moves it between steps. */
const TA = {i: 0, playing: false, timer: null, sayH: 0, boardH: 0, utter: null};
const TA_STYLES = ['pick', 'ok', 'bad', 'dim', 'new', 'c1', 'c2', 'c3', 'c4'];
function taHas(o, k){ return !!o && typeof o === 'object' && Object.prototype.hasOwnProperty.call(o, k); }
function taVal(v){ return v === null || v === undefined ? 'null' : v === true ? 'true' : v === false ? 'false' : String(v); }
function taCls(st){ return TA_STYLES.indexOf(st) >= 0 ? ' s-' + st : ''; }
function taPick(o, k){ return taHas(o, k) ? o[k] : undefined; }
function taTag(t){ return t === undefined || t === null || t === '' ? '' : '<em class="ta-tag">' + esc(String(t)) + '</em>'; }
/** the key of box i: by value when every value in this item is different (then a moved box slides), else by position */
function taKeys(name, vals){
  const seen = new Set(), uniq = vals.every(x => { const k = JSON.stringify(x); if (seen.has(k)) return false; seen.add(k); return true; });
  return vals.map((x, i) => name + (uniq ? ':v:' + JSON.stringify(x) : ':i:' + i));
}
function taItemsAt(steps, i){ for (let k = Math.min(i, steps.length - 1); k >= 0; k--) if (Array.isArray(steps[k].items)) return steps[k].items; return []; }
/** the same name keeps one scale through all steps, so bars and number lines do not jump */
function taScale(steps, name, kind){
  let lo = Infinity, hi = -Infinity;
  steps.forEach(st => (st.items || []).forEach(it => {
    if (it.name !== name || !Array.isArray(it.v)) return;
    if (kind === 'bars') it.v.forEach(x => { const n = Number(x); if (isFinite(n)) { lo = Math.min(lo, n); hi = Math.max(hi, n); } });
    else it.v.forEach(p => { if (Array.isArray(p)) p.slice(0, 2).forEach(x => { const n = Number(x); if (isFinite(n)) { lo = Math.min(lo, n); hi = Math.max(hi, n); } }); });
  }));
  return isFinite(lo) ? [lo, hi] : [0, 1];
}
function taCells(it, steps, chars){
  const v = chars ? Array.from(String(it.v === undefined || it.v === null ? '' : it.v)) : (Array.isArray(it.v) ? it.v : []);
  const sc = it.bars ? taScale(steps, it.name, 'bars') : null, top = sc ? Math.max(1, sc[1]) : 1, keys = taKeys(it.name, v);
  return '<div class="ta-arr' + (it.bars ? ' bars' : '') + (chars ? ' chars' : '') + (v.length > 14 ? ' many' : '') + '">' + (v.length ? v.map((x, i) => {
    const k = String(i), h = it.bars ? Math.max(3, Math.round(Math.max(0, Number(x) || 0) / top * 88)) : 0;
    const add = it.bars ? Math.max(0, Number(taPick(it.add, k)) || 0) : 0, ah = Math.round(add / top * 88);
    return '<span class="ta-c' + taCls(taPick(it.hl, k)) + '" data-fk="' + esc(keys[i]) + '" data-fv="' + esc(taVal(x)) + '" data-fe="pop" data-fx="fade">' +
      taTag(taPick(it.tag, k)) + (it.bars ? '<span class="ta-col">' + (ah ? '<span class="ta-add" style="height:' + ah + 'px"></span>' : '') + '<span class="ta-bar" style="height:' + h + 'px"></span></span>' : '') +
      '<b class="fv">' + esc(taVal(x)) + '</b>' + (it.idx === false ? '' : '<i>' + i + '</i>') + '</span>';
  }).join('') : '<span class="ta-empty">（空的）</span>') + '</div>';
}
function taGrid(it){
  const rows = Array.isArray(it.v) ? it.v : [], cols = rows.reduce((m, r) => Math.max(m, Array.isArray(r) ? r.length : 0), 0);
  if (!rows.length || !cols) return '<div class="ta-arr"><span class="ta-empty">（空的）</span></div>';
  return '<div class="ta-gridwrap"><div class="ta-grid' + (cols > 7 ? ' small' : '') + '" style="grid-template-columns:repeat(' + cols + ',auto)">' +
    rows.map((r, ri) => (Array.isArray(r) ? r : []).map((x, ci) => {
      const k = ri + ',' + ci;
      return '<span class="ta-g' + taCls(taPick(it.hl, k)) + '" data-fk="' + esc(it.name + ':' + k) + '" data-fv="' + esc(taVal(x)) + '">' +
        taTag(taPick(it.tag, k)) + '<b class="fv">' + esc(taVal(x)) + '</b></span>';
    }).join('')).join('') + '</div></div>';
}
/** a tree written LeetCode's way (level by level, null for an empty spot): each node keeps its index in that list */
function taTreeNodes(vals){
  const nodes = [];
  if (!Array.isArray(vals) || !vals.length || vals[0] === null) return nodes;
  const root = {i: 0, v: vals[0], d: 0, l: null, r: null};
  nodes.push(root);
  let q = [root], k = 1;
  while (q.length && k < vals.length) {
    const nq = [];
    q.forEach(n => {
      ['l', 'r'].forEach(side => {
        if (k >= vals.length) return;
        if (vals[k] !== null) { const c = {i: k, v: vals[k], d: n.d + 1, l: null, r: null}; n[side] = c; nodes.push(c); nq.push(c); }
        k++;
      });
    });
    q = nq;
  }
  let x = 0;
  const walk = n => { if (!n) return; walk(n.l); n.x = x++; walk(n.r); };
  walk(root);
  return nodes;
}
function taTree(it){
  const nodes = taTreeNodes(it.v);
  if (!nodes.length) return '<div class="ta-arr"><span class="ta-empty">（空树）</span></div>';
  const keys = taKeys(it.name, nodes.map(n => n.v)), kOf = new Map(nodes.map((n, j) => [n, keys[j]]));
  const cw = 46, ch = 58, W = nodes.reduce((m, n) => Math.max(m, n.x), 0) + 1, D = nodes.reduce((m, n) => Math.max(m, n.d), 0) + 1;
  const w = W * cw, h = (D - 1) * ch + 40, px = n => n.x * cw + cw / 2, py = n => n.d * ch + 20;
  let lines = '';
  nodes.forEach(n => ['l', 'r'].forEach(s => { const c = n[s]; if (c) lines += '<line x1="' + px(n) + '" y1="' + py(n) + '" x2="' + px(c) + '" y2="' + py(c) + '"/>'; }));
  return '<div class="ta-treewrap"><div class="ta-tree" style="width:' + w + 'px;height:' + h + 'px">' +
    '<svg class="ta-edges" width="' + w + '" height="' + h + '" viewBox="0 0 ' + w + ' ' + h + '" aria-hidden="true">' + lines + '</svg>' +
    nodes.map(n => '<span class="ta-tn' + taCls(taPick(it.hl, String(n.i))) + '" style="left:' + (px(n) - 17) + 'px;top:' + (py(n) - 17) + 'px" data-fk="' + esc(kOf.get(n)) + '" data-fv="' + esc(taVal(n.v)) + '" data-fe="pop" data-fx="fade">' +
      taTag(taPick(it.tag, String(n.i))) + '<b class="fv">' + esc(taVal(n.v)) + '</b></span>').join('') + '</div></div>';
}
function taList(it){
  const v = Array.isArray(it.v) ? it.v : [], cyc = Number.isInteger(it.cyc) && it.cyc >= 0 && it.cyc < v.length ? it.cyc : null;
  if (!v.length) return '<div class="ta-list"><span class="ta-empty">（空链表）</span></div>';
  const keys = taKeys(it.name, v);
  return '<div class="ta-list">' + v.map((x, i) => {
    const k = String(i);
    return '<span class="ta-ln' + taCls(taPick(it.hl, k)) + (cyc === i ? ' cyc' : '') + '" data-fk="' + esc(keys[i]) + '" data-fv="' + esc(taVal(x)) + '" data-fe="pop" data-fx="fade">' +
      taTag(taPick(it.tag, k)) + '<b class="fv">' + esc(taVal(x)) + '</b></span>' + (i < v.length - 1 ? '<span class="ta-arw">→</span>' : '');
  }).join('') + (cyc !== null ? '<span class="ta-arw cyc">↩ 连回第 ' + cyc + ' 个</span>' : '<span class="ta-arw end">→ 结束</span>') + '</div>';
}
function taGraph(it){
  const g = it.v && typeof it.v === 'object' ? it.v : {};
  const nodes = Array.isArray(g.nodes) ? g.nodes : Array.from({length: Math.max(0, Math.min(40, Number(g.n) || 0))}, (_, i) => i);
  const edges = Array.isArray(g.edges) ? g.edges : [];
  const N = nodes.length;
  if (!N) return '<div class="ta-arr"><span class="ta-empty">（没有点）</span></div>';
  const R = N <= 2 ? 46 : Math.min(150, 36 + N * 11), S = 2 * R + 56, c = S / 2;
  const at = new Map();
  nodes.forEach((nm, i) => { const a = 2 * Math.PI * i / N - Math.PI / 2; at.set(String(nm), [c + (N === 1 ? 0 : R * Math.cos(a)), c + (N === 1 ? 0 : R * Math.sin(a))]); });
  let lines = '', labels = '';
  const has = new Set(edges.filter(e => Array.isArray(e) && e.length >= 2).map(e => e[0] + '>' + e[1]));
  edges.forEach(e => {
    if (!Array.isArray(e) || e.length < 2) return;
    let a = at.get(String(e[0])), b = at.get(String(e[1]));
    if (!a || !b) return;
    if (it.dir && has.has(e[1] + '>' + e[0])) {
      const ddx = b[0] - a[0], ddy = b[1] - a[1], dl = Math.hypot(ddx, ddy) || 1, ox = -ddy / dl * 5, oy = ddx / dl * 5;
      a = [a[0] + ox, a[1] + oy]; b = [b[0] + ox, b[1] + oy];
    }
    const st = taPick(it.hle, e[0] + '-' + e[1]) || (!it.dir && taPick(it.hle, e[1] + '-' + e[0]));
    // stop the line at the edge of the circle so an arrow head stays visible
    const dx = b[0] - a[0], dy = b[1] - a[1], len = Math.hypot(dx, dy) || 1, ux = dx / len, uy = dy / len;
    lines += '<line class="' + (st ? 's-' + st : '') + '" x1="' + (a[0] + ux * 18).toFixed(1) + '" y1="' + (a[1] + uy * 18).toFixed(1) + '" x2="' + (b[0] - ux * 20).toFixed(1) + '" y2="' + (b[1] - uy * 20).toFixed(1) + '"' + (it.dir ? ' marker-end="url(#taArrow)"' : '') + '/>';
    if (e.length > 2) labels += '<span class="ta-ew" style="left:' + ((a[0] + b[0]) / 2 - 12).toFixed(0) + 'px;top:' + ((a[1] + b[1]) / 2 - 10).toFixed(0) + 'px">' + esc(taVal(e[2])) + '</span>';
  });
  return '<div class="ta-treewrap"><div class="ta-graph" style="width:' + S + 'px;height:' + S + 'px">' +
    '<svg class="ta-edges" width="' + S + '" height="' + S + '" viewBox="0 0 ' + S + ' ' + S + '" aria-hidden="true">' +
    (it.dir ? '<defs><marker id="taArrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0L10 5L0 10z"/></marker></defs>' : '') + lines + '</svg>' + labels +
    nodes.map(nm => { const p = at.get(String(nm)), k = String(nm);
      return '<span class="ta-tn' + taCls(taPick(it.hl, k)) + '" style="left:' + (p[0] - 17).toFixed(0) + 'px;top:' + (p[1] - 17).toFixed(0) + 'px" data-fk="' + esc(it.name + ':' + k) + '" data-fe="pop" data-fx="fade">' +
        taTag(taPick(it.tag, k)) + '<b class="fv">' + esc(k) + '</b></span>'; }).join('') + '</div></div>';
}
function taIv(it, steps){
  const v = Array.isArray(it.v) ? it.v : [], sc = taScale(steps, it.name, 'iv'), lo = sc[0], span = Math.max(1, sc[1] - sc[0]);
  if (!v.length) return '<div class="ta-arr"><span class="ta-empty">（没有区间）</span></div>';
  return '<div class="ta-iv"><div class="ta-ivaxis"><span>' + esc(taVal(lo)) + '</span><span>' + esc(taVal(sc[1])) + '</span></div>' + v.map((p, i) => {
    const s = Number(Array.isArray(p) ? p[0] : 0), e = Number(Array.isArray(p) ? p[1] : 0), k = String(i);
    const left = (s - lo) / span * 100, width = Math.max(1.5, (e - s) / span * 100);
    return '<div class="ta-ivrow"><span class="ta-ivbar' + taCls(taPick(it.hl, k)) + '" style="left:' + left.toFixed(2) + '%;width:' + Math.min(100 - left, width).toFixed(2) + '%" data-fk="' + esc(it.name + ':' + k) + '" data-fv="' + esc(s + ',' + e) + '" data-fe="fade" data-fx="fade">' +
      taTag(taPick(it.tag, k)) + '<b>[' + esc(taVal(s)) + ', ' + esc(taVal(e)) + ']</b></span></div>';
  }).join('') + '</div>';
}
function taItemHTML(it, steps){
  const t = it.t;
  if (t === 'num') return '<span class="ta-num' + taCls(it.hl) + '" data-fk="' + esc('it:' + it.name) + '" data-fv="' + esc(taVal(it.v)) + '" data-fe="pop" data-fx="fade">' +
    '<span class="ta-nm">' + esc(it.name) + '</span><span class="ta-eq">=</span><b class="fv">' + esc(taVal(it.v)) + '</b>' + (it.note ? '<small>' + esc(it.note) + '</small>' : '') + '</span>';
  if (t === 'text') return '<div class="ta-text' + taCls(it.hl) + '" data-fk="' + esc('it:' + it.name) + '" data-fv="' + esc(taVal(it.v)) + '" data-fe="fade" data-fx="fade">' +
    (it.name ? '<span class="ta-nm">' + esc(it.name) + '</span>' : '') + '<span>' + esc(taVal(it.v)) + '</span></div>';
  const body = t === 'arr' ? taCells(it, steps, false) : t === 'str' ? taCells(it, steps, true) : t === 'grid' ? taGrid(it)
    : t === 'tree' ? taTree(it) : t === 'list' ? taList(it) : t === 'graph' ? taGraph(it) : t === 'iv' ? taIv(it, steps) : '';
  return '<div class="ta-it" data-fk="' + esc('it:' + it.name) + '" data-fe="fade" data-fx="fade"><div class="ta-nm">' + esc(it.name) +
    (it.note ? '<small>' + esc(it.note) + '</small>' : '') + '</div>' + body + '</div>';
}
/** the picture of step i: the scalar tiles share one row, everything else stacks */
function taBoardHTML(steps, i){
  const items = taItemsAt(steps, i), small = items.filter(it => it.t === 'num'), big = items.filter(it => it.t !== 'num');
  return (small.length ? '<div class="ta-nums">' + small.map(it => taItemHTML(it, steps)).join('') + '</div>' : '') + big.map(it => taItemHTML(it, steps)).join('');
}
function taSteps(){ const p = curP(); return p && p.ti && Array.isArray(p.ti.anim) && p.ti.anim.length ? p.ti.anim : null; }
function taStageHTML(){
  return '<div class="ta" id="taBox">' +
    '<div class="ta-ctl">' +
      '<button type="button" data-ta="prev">◀ 上一步</button>' +
      '<button type="button" data-ta="play" class="ta-play">▶ 播放</button>' +
      '<button type="button" data-ta="next">下一步 ▶</button>' +
      '<span class="ta-pos" id="taPos"></span>' +
      '<label class="ta-opt"><input type="checkbox" id="taVoice"' + (ls.get('taVoice', true) !== false ? ' checked' : '') + '> 边播边读</label>' +
      '<label class="ta-opt">速度 <select id="taRate">' + [0.25, 0.5, 1, 2].map(r => '<option value="' + r + '"' + (r === ANIM.rate ? ' selected' : '') + '>' + r + '×</option>').join('') + '</select></label>' +
    '</div>' +
    '<p class="ta-say" id="taSay" aria-live="polite"></p>' +
    '<div class="ta-board" id="taBoard"></div>' +
    '<div class="ta-ans" id="taAns"></div>' +
  '</div>';
}
function taRender(animate){
  const steps = taSteps(), box = document.getElementById('taBox');
  if (!steps || !box) return;
  const i = TA.i = Math.max(0, Math.min(steps.length - 1, TA.i)), st = steps[i], board = box.querySelector('#taBoard');
  const snap = animate && !RMOTION.matches ? flipSnap(board) : null;
  stopMotion(board);
  board.innerHTML = taBoardHTML(steps, i);
  if (snap) flipPlay(board, snap, animDur(ANIM.rate) * 1.3);
  const say = box.querySelector('#taSay');
  say.innerHTML = fmtEx(st.say || '');
  if (animate && !RMOTION.matches && say.animate) say.animate([{opacity: 0, transform: 'translateY(4px)'}, {opacity: 1, transform: 'none'}], {duration: 260, easing: 'ease-out'});
  const ans = box.querySelector('#taAns');
  const last = i === steps.length - 1, showAns = taShowsAns(st);
  ans.classList.toggle('wait', !showAns);
  ans.innerHTML = taAnsAt(steps, i);
  if (showAns && animate && last) confetti(ans);
  taBar();
}
/** every step measured once: the words and the picture keep the size of the biggest step (nothing jumps), and the picture
    shrinks when the whole stage would not fit on the screen */
/* every box of the stage keeps the height of its tallest step (the words, the picture, the answer box — whichever is taller,
   the waiting box or the answer), and the picture shrinks when the stage would not fit in the page beside it (fitSteps) */
const TAF = {h: {}, z: 1, gen: 0, timer: null, done: false, busy: false};
function taShowsAns(st){ return st.ans !== undefined && st.ans !== null && st.ans !== ''; }
function taAnsAt(steps, i){ const st = steps[i]; return taShowsAns(st) ? taAnsHTML(st.ans, i === steps.length - 1) : '<span class="lbl">答案</span><span class="ta-wait">最后一步揭晓</span>'; }
function taFit(){
  const box = document.getElementById('taBox'), steps = taSteps();
  if (!box || !steps) return;
  const part = id => () => { const b = document.getElementById('taBox'); return b && b.querySelector('#' + id); };
  fitSteps({
    st: TAF, order: steps.map((s, k) => steps.length - 1 - k), zoom: 'board',
    host: () => document.getElementById('taBox'),
    alive: () => taSteps() === steps,
    parts: {say: part('taSay'), board: part('taBoard'), ans: part('taAns')},
    pic: i => ({say: fmtEx(steps[i].say || ''), board: taBoardHTML(steps, i), ans: taAnsAt(steps, i)}),
    apply: () => {
      const b = document.getElementById('taBox');
      if (!b) return;
      b.querySelector('#taSay').style.minHeight = TAF.h.say + 'px';
      b.querySelector('#taAns').style.minHeight = TAF.h.ans + 'px';
      const bd = b.querySelector('#taBoard');
      bd.style.minHeight = TAF.h.board + 'px';
      bd.style.zoom = TAF.z < 1 ? String(TAF.z) : '';
      bd.dataset.zoom = String(TAF.z);
      TA.zoom = TAF.z;
    },
    room: () => {                                          // the whole stage fits in the page (or the detail pane) beside it
      const b = document.getElementById('taBox'), bd = b && b.querySelector('#taBoard');
      return bd ? fitRoom(b) - (b.getBoundingClientRect().height - bd.getBoundingClientRect().height) - 16 : 1e9;
    }
  });
}
function taAnsHTML(a, last){ return '<span class="lbl">' + (last ? '🎉 答案' : '答案') + '</span><code>' + esc(String(a)) + '</code>'; }
function taBar(){
  const steps = taSteps(), box = document.getElementById('taBox');
  if (!steps || !box) return;
  const n = steps.length, end = TA.i >= n - 1;
  box.querySelector('#taPos').textContent = '第 ' + (TA.i + 1) + ' 步 / 共 ' + n + ' 步';
  box.querySelector('[data-ta="prev"]').disabled = TA.i <= 0;
  box.querySelector('[data-ta="next"]').disabled = end;
  box.querySelector('[data-ta="play"]').textContent = TA.playing ? '⏸ 暂停' : end ? '↺ 重播' : '▶ 播放';
}
function taStopVoice(){
  if (TA.utter) { TA.utter = null; if (speechOK()) { try { window.speechSynthesis.cancel(); } catch (e) {} } }
}
function taStop(){
  clearTimeout(TA.timer); TA.timer = null; TA.playing = false;
  taStopVoice();
  taBar();
}
function taVoiceOn(){ const c = document.getElementById('taVoice'); return !!c && c.checked && speechOK(); }
/** read step i aloud; then() once it is done (or once it is clear the voice will not speak) */
function taSpeak(i, then){
  const steps = taSteps();
  taStopVoice();
  if (!steps || !steps[i] || !taVoiceOn()) { if (then) then(false); return; }
  if (SAY.btn) sayStop();
  const u = new SpeechSynthesisUtterance(speakable(steps[i].say || '') + (steps[i].ans !== undefined && steps[i].ans !== null && steps[i].ans !== '' && i === steps.length - 1 ? '。答案是 ' + speakable(String(steps[i].ans)) : ''));
  u.lang = 'zh-CN'; u.rate = PLAY.rate || 1;
  const v = zhVoice(); if (v) u.voice = v;
  let done = false, started = false;
  const fin = ok => { if (done || TA.utter !== u) return; done = true; TA.utter = null; if (then) then(ok); };
  u.onstart = () => { started = true; };
  u.onend = () => fin(true);
  u.onerror = () => fin(false);
  TA.utter = u;
  try { window.speechSynthesis.speak(u); } catch (e) { fin(false); return; }
  setTimeout(() => { if (!started && !done) { taStopVoice(); fin(false); } }, 2500);
  setTimeout(() => fin(true), Math.max(6000, (steps[i].say || '').length * 450) / (PLAY.rate || 1));
}
function taHold(i){ const steps = taSteps(); return (700 + ((steps && steps[i] && steps[i].say) || '').length * 85) / (ANIM.rate || 0.5); }
function taTick(){
  clearTimeout(TA.timer);
  const steps = taSteps();
  if (!TA.playing || !steps) return;
  const i = TA.i;
  const next = () => {
    if (!TA.playing || TA.i !== i) return;
    if (TA.i >= steps.length - 1) { TA.playing = false; taBar(); return; }
    TA.i++; taRender(true); taTick();
  };
  if (taVoiceOn()) taSpeak(i, ok => { if (!TA.playing || TA.i !== i) return; TA.timer = setTimeout(next, ok ? 700 / (ANIM.rate || 0.5) : taHold(i)); });
  else TA.timer = setTimeout(next, taHold(i));
}
function taGo(i, voice){
  clearTimeout(TA.timer); TA.playing = false;
  TA.i = i; taRender(true);
  if (voice) taSpeak(TA.i); else taStopVoice();
}
function taToggle(){
  const steps = taSteps();
  if (!steps) return;
  if (TA.playing) { taStop(); return; }
  if (PLAY.on) stopPlay();
  if (TA.i >= steps.length - 1) { TA.i = 0; taRender(false); }
  TA.playing = true; taBar(); taTick();
}
/** open / close the stage inside the card (remembered); it opens on step 1 and waits for ▶ */
function taShow(open, byUser){
  const card = document.querySelector('#detail .tiyi'), host = card && card.querySelector('.ty-stage'), btn = card && card.querySelector('.ty-anim');
  if (!host) return;
  taStop();
  ls.set('tyAnim', open);
  if (btn) { btn.setAttribute('aria-expanded', String(open)); btn.textContent = open ? '🎬 收起动画' : '🎬 看动画'; }
  if (!open) { host.hidden = true; host.innerHTML = ''; return; }
  if (card.classList.contains('closed')) { const t = card.querySelector('.ty-tog'); if (t) t.click(); }
  host.hidden = false;
  host.innerHTML = taStageHTML();
  TA.i = 0;
  taRender(false);
  taFit();
  if (byUser) fitIntoView(host.querySelector('#taBox'));
}
if (typeof document !== 'undefined') document.addEventListener('click', e => {
  const a = e.target.closest && e.target.closest('.ty-anim');
  if (a) { taShow(a.getAttribute('aria-expanded') !== 'true', true); return; }
  const b = e.target.closest && e.target.closest('[data-ta]');
  if (!b || !b.closest('#taBox')) return;
  const steps = taSteps(); if (!steps) return;
  const k = b.dataset.ta;
  if (k === 'play') taToggle();
  else taGo(TA.i + (k === 'next' ? 1 : -1), taVoiceOn());
});
if (typeof document !== 'undefined') document.addEventListener('change', e => {
  if (e.target.id === 'taVoice') { ls.set('taVoice', e.target.checked); if (!e.target.checked) taStopVoice(); }
  else if (e.target.id === 'taRate') { ANIM.rate = Number(e.target.value) || 0.5; ls.set('animRate2', ANIM.rate); }
});
