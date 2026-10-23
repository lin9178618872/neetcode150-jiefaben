/* ---------- 🎬 用法例子做成动画 (v108): the user asked to see the 👣 steps as an animation ----------
   Code example: a small player over the recorded steps (k.st.steps = [[line, {name: repr}, printed]]) — the line about to run
   lights up, every variable is drawn (a list as a row of cells, a 2-D list as a grid, a dict as key → value cells; what just
   changed flashes), and what was printed so far is shown. Problem example: its written steps (k.ws) come one at a time. */
const KFA = new WeakMap();
/** a Python repr → a JS value when it is a list / tuple / dict of plain values, else null (then it is shown as text) */
function kfaParse(s){
  if (typeof s !== 'string' || !/^[\[{(]/.test(s) || s.endsWith('…')) return null;
  let j = '', q = null;
  for (let i = 0; i < s.length; i++) {
    const c = s[i];
    if (q) {
      if (c === '\\') { j += c + (s[++i] || ''); continue; }
      if (c === q) { j += '"'; q = null; } else if (c === '"') j += '\\"'; else j += c;
      continue;
    }
    if (c === "'" || c === '"') { q = c; j += '"'; continue; }
    j += c === '(' ? '[' : c === ')' ? ']' : c;
  }
  j = j.replace(/\bTrue\b/g, 'true').replace(/\bFalse\b/g, 'false').replace(/\bNone\b/g, 'null')
       .replace(/([{,]\s*)(-?\d+(?:\.\d+)?)\s*:/g, '$1"$2":').replace(/,\s*([\]}])/g, '$1');
  try { const v = JSON.parse(j); return v && typeof v === 'object' ? v : null; } catch (e) { return null; }
}
const kfaShow = v => v === null ? 'None' : v === true ? 'True' : v === false ? 'False' : typeof v === 'string' ? "'" + v + "'" : Array.isArray(v) ? '[' + v.map(kfaShow).join(', ') + ']' : typeof v === 'object' ? '{…}' : String(v);
function kfaVal(text, prevText, hot){
  const v = kfaParse(text), pv = hot ? kfaParse(prevText) : null;
  const cell = (x, was, sub) => '<span class="kfa-cell' + (hot && JSON.stringify(x) !== JSON.stringify(was) ? ' hot' : '') + '">' + esc(kfaShow(x)) + (sub !== undefined ? '<i>' + esc(String(sub)) + '</i>' : '') + '</span>';
  if (Array.isArray(v) && v.length && v.length <= 8 && v.every(r => Array.isArray(r) && r.length <= 10 && r.every(x => x === null || typeof x !== 'object')))
    return '<span class="kfa-grid">' + v.map((r, a) => '<span class="kfa-row">' + r.map((x, b) => cell(x, pv && pv[a] && pv[a][b])).join('') + '</span>').join('') + '</span>';
  if (Array.isArray(v) && v.length <= 16 && v.every(x => x === null || typeof x !== 'object'))
    return v.length ? '<span class="kfa-arr">' + v.map((x, a) => cell(x, pv && pv[a], a)).join('') + '</span>' : '<span class="kfa-txt">[]（空的）</span>';
  if (v && !Array.isArray(v) && Object.keys(v).length <= 12 && Object.values(v).every(x => x === null || typeof x !== 'object'))
    return Object.keys(v).length ? '<span class="kfa-arr kfa-dict">' + Object.keys(v).map(key => '<span class="kfa-kv">' + cell(v[key], pv && pv[key]) + '<b>' + esc(key) + '</b></span>').join('') + '</span>' : '<span class="kfa-txt">{}（空的）</span>';
  return '<span class="kfa-txt' + (hot ? ' hot' : '') + '">' + esc(text) + '</span>';
}
function kfaHTML(){
  return '<div class="kfa"><div class="kfa-bar"><button type="button" data-a="prev" aria-label="上一步">◀</button><button type="button" data-a="play" class="kfa-play">▶ 播放</button>' +
    '<button type="button" data-a="next" aria-label="下一步">▶|</button><span class="kfa-pos"></span>' +
    '<label class="kfa-rate">速度 <select>' + [0.5, 1, 2].map(r => '<option value="' + r + '"' + (r === 1 ? ' selected' : '') + '>' + r + '×</option>').join('') + '</select></label></div>' +
    '<div class="kfa-main"><pre class="kfa-code"></pre><div class="kfa-side"><div class="kfa-vars"></div><div class="kfa-out"></div></div></div><p class="kfa-cap"></p></div>';
}
function kfaRender(box){
  const A = KFA.get(box);
  if (!A) return;
  const st = A.steps, p = A.pos, lines = A.lines, vals = {}, order = [];
  let out = '';
  for (let t = 0; t < p; t++) { Object.keys(st[t][1]).forEach(v => { if (!(v in vals)) order.push(v); vals[v] = st[t][1][v]; }); out += st[t][2] || ''; }
  const prev = {};
  for (let t = 0; t < p - 1; t++) Object.assign(prev, st[t][1]);
  const last = p > 0 ? st[p - 1] : null, cur = p < st.length ? st[p][0] : 0;
  box.querySelector('.kfa-code').innerHTML = lines.map((l, n) => '<span class="kfa-l' + (n + 1 === cur ? ' on' : '') + (last && n + 1 === last[0] ? ' done' : '') + '"><i>' + (n + 1) + '</i>' + hlLine(l, 'py') + '</span>').join('');
  box.querySelector('.kfa-vars').innerHTML = order.length ? order.map(v => '<div class="kfa-var' + (last && v in last[1] ? ' hot' : '') + '"><span class="kfa-n">' + esc(v) + '</span>' +
      kfaVal(vals[v], prev[v], !!(last && v in last[1])) + '</div>').join('') : '<span class="kfa-empty">还没有变量，按 ▶ 开始</span>';
  box.querySelector('.kfa-out').innerHTML = '<span class="kfa-k">🖨️ 打印出来的</span><code>' + (out ? esc(out.replace(/\n$/, '')) : '（还没有）') + '</code>';
  const chg = last ? Object.keys(last[1]) : [];
  box.querySelector('.kfa-cap').innerHTML = !last ? '第 0 步：还没开始。高亮的是马上要跑的那一行。'
    : '第 ' + p + ' 步：跑了 <code>' + esc((lines[last[0] - 1] || '').trim()) + '</code> → ' +
      (chg.length ? chg.map(v => '<code>' + esc(v) + '</code> 变成 <code>' + esc(last[1][v]) + '</code>').join('，') : '') +
      (last[2] ? (chg.length ? '，' : '') + '打印 <code>' + esc(last[2].replace(/\n$/, '')) + '</code>' : '') +
      (!chg.length && !last[2] ? '只是判断 / 进下一轮，没有东西变' : '') + (p === st.length ? (A.cut ? '（后面还有，只录了这么多）' : '。全部跑完了！') : '');
  box.querySelector('.kfa-pos').textContent = p + ' / ' + st.length;
  box.querySelector('[data-a="prev"]').disabled = p <= 0;
  box.querySelector('[data-a="next"]').disabled = p >= st.length;
  box.querySelector('.kfa-play').textContent = A.timer ? '⏸ 暂停' : p >= st.length ? '↺ 重播' : '▶ 播放';
}
function kfaStop(box){ const A = KFA.get(box); if (A && A.timer) { clearInterval(A.timer); A.timer = null; } }
function kfaPlay(box){
  const A = KFA.get(box);
  if (A.timer) { kfaStop(box); kfaRender(box); return; }
  if (A.pos >= A.steps.length) A.pos = 0;
  A.timer = setInterval(() => {
    if (!document.body.contains(box)) { kfaStop(box); return; }
    A.pos++; if (A.pos >= A.steps.length) kfaStop(box);
    kfaRender(box);
  }, 1300 / (A.rate || 1));
  kfaRender(box);
}
/** 👣 the written steps of a problem example, one at a time */
function kfwPlay(ol, btn){
  if (ol._t) { clearInterval(ol._t); ol._t = null; btn.textContent = '▶ 一步一步播放'; return; }
  const lis = [...ol.children];
  let k = 0;
  ol.classList.add('kfw-on');
  lis.forEach(li => li.classList.remove('seen', 'now'));
  const go = () => {
    lis.forEach((li, i) => { li.classList.toggle('seen', i < k); li.classList.toggle('now', i === k); });
    if (k >= lis.length) { clearInterval(ol._t); ol._t = null; btn.textContent = '↺ 再播一遍'; ol.classList.remove('kfw-on'); return; }
    k++;
  };
  btn.textContent = '⏸ 停';
  go();
  ol._t = setInterval(go, 2600);
}
if (typeof document !== 'undefined') document.addEventListener('click', e => {
  const t = e.target.closest && e.target.closest('.kfa-open, .kfa [data-a], .kfw-play');
  if (!t) return;
  if (t.classList.contains('kfw-play')) { kfwPlay(t.parentElement.querySelector('.kf-ws'), t); return; }
  if (t.classList.contains('kfa-open')) {
    const it = t.closest('.kf-it'), p = curP(), s = p && keySol(p), k = s && (s.kx || [])[+it.dataset.i];
    if (!k || !k.st) return;
    let box = t.nextElementSibling;
    if (!box || !box.classList.contains('kfa')) {
      t.insertAdjacentHTML('afterend', kfaHTML()); box = t.nextElementSibling;
      KFA.set(box, {steps: k.st.steps, cut: k.st.cut, lines: k.hx.split('\n'), pos: 0, timer: null, rate: 1});
      box.querySelector('.kfa-rate select').onchange = ev => { const A = KFA.get(box); A.rate = +ev.target.value || 1; if (A.timer) { kfaStop(box); kfaPlay(box); } };
      kfaRender(box); kfaPlay(box);
      t.textContent = '🙈 收起动画';
    } else { kfaStop(box); box.remove(); t.textContent = '🎬 做成动画看'; }
    return;
  }
  const box = t.closest('.kfa'), A = KFA.get(box), a = t.dataset.a;
  if (!A) return;
  if (a === 'play') kfaPlay(box);
  else { kfaStop(box); A.pos = Math.max(0, Math.min(A.steps.length, A.pos + (a === 'next' ? 1 : -1))); kfaRender(box); }
});
