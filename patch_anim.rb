# One-off patch: 运行动画 — replay the recorded run of the newest Python solution
t = File.read("template.html", encoding: "utf-8")
def rep!(t, a, b)
  raise "not found: #{a[0, 80]}" unless t.include?(a)
  t.sub!(a) { b }
end

CSS = <<~'CSS'
.anim{border-top:1px solid var(--code-line);background:var(--surface);display:grid;gap:10px;padding:12px 14px 16px}
.anim-h{display:flex;flex-wrap:wrap;align-items:center;gap:6px 12px;font-size:12.5px;color:var(--muted)}
.anim-h .tag{font:600 11px/1 var(--sans);letter-spacing:.06em;color:var(--accent);background:var(--accent-soft);border-radius:4px;padding:4px 7px}
.anim-h code{font:500 12px/1.4 var(--mono);color:var(--ink);background:var(--code-line);padding:1px 5px;border-radius:4px;overflow-wrap:anywhere}
.anim-bar{display:flex;flex-wrap:wrap;align-items:center;gap:8px 10px}
.anim-bar button{border:1px solid transparent;background:var(--surface-2);color:var(--ink);border-radius:8px;height:30px;min-width:34px;padding:0 10px;font-size:13px;font-weight:600}
.anim-bar button:hover{border-color:var(--accent)}
.anim-bar .pos{font:500 12px/1 var(--mono);color:var(--muted);font-variant-numeric:tabular-nums}
.anim-bar input[type="range"]{flex:1 1 140px;min-width:120px;accent-color:var(--accent)}
.anim-bar select{height:28px;border:1px solid var(--line);border-radius:7px;background:var(--surface);color:var(--ink);font:inherit;font-size:12.5px;padding:0 6px}
.anim-op{font:600 13px/1.5 var(--mono);color:var(--accent)}
.anim-vars{display:grid;gap:10px}
.vr{display:grid;grid-template-columns:minmax(72px,auto) minmax(0,1fr);gap:4px 12px;align-items:start;padding:6px 8px;border-radius:8px;border:1px solid transparent}
.vr.hot{background:var(--accent-soft);border-color:var(--accent)}
.vr-n{font:600 12.5px/1.6 var(--mono);color:var(--muted);overflow-wrap:anywhere}
.vr-v{min-width:0;overflow-x:auto}
.v-num{color:var(--tk-num);font-weight:600}
.v-str{color:var(--tk-str)}
.v-bool,.v-null{color:var(--tk-kw)}
.boxes{display:flex;flex-wrap:wrap;gap:4px}
.bx{min-width:34px;border:1px solid var(--line);border-radius:6px;background:var(--surface-2);display:grid;justify-items:center;padding:2px 5px 3px}
.bx-i{font:400 9.5px/1.2 var(--mono);color:var(--faint)}
.bx-v{font:600 13px/1.4 var(--mono)}
.bx-p{font:600 10px/1.2 var(--mono);color:var(--accent)}
.bx-mark{border-color:var(--accent);background:var(--accent-soft)}
.gridv{display:grid;gap:3px;overflow-x:auto}
.gridv .gr{display:flex;gap:3px}
.gridv .gc{min-width:28px;height:28px;display:grid;place-items:center;border:1px solid var(--line);border-radius:5px;background:var(--surface-2);font:600 12px/1 var(--mono)}
.gridv .gc.hi{border-color:var(--accent);background:var(--accent-soft);color:var(--accent)}
.chips{display:flex;flex-wrap:wrap;gap:4px}
.chip-v{border:1px solid var(--line);border-radius:99px;background:var(--surface-2);padding:2px 9px;font:500 12px/1.5 var(--mono)}
.kv{display:flex;flex-wrap:wrap;gap:4px}
.kv span{border:1px solid var(--line);border-radius:6px;background:var(--surface-2);padding:2px 8px;font:500 12px/1.5 var(--mono)}
.kv b{color:var(--accent);font-weight:600}
.llist{display:flex;flex-wrap:wrap;align-items:center;gap:3px}
.llist .nd{border:1px solid var(--line);border-radius:6px;background:var(--surface-2);padding:2px 8px;font:600 12.5px/1.5 var(--mono)}
.llist .ar{color:var(--faint);font-size:12px}
.treev{overflow-x:auto}
.anim-note{margin:0;font-size:12px;color:var(--faint)}
.anim-empty{font-size:12.5px;color:var(--faint)}
CSS
rep!(t, ".play-bar{display:flex;", CSS + ".play-bar{display:flex;")

# panel markup, right under the code
rep!(t, %q{        '<button class="btn primary" type="button" id="revealBtn">显示我的解法 <kbd>空格</kbd></button></div></div>' +
      '</div>' +},
        %q{        '<button class="btn primary" type="button" id="revealBtn">显示我的解法 <kbd>空格</kbd></button></div></div>' +
      '</div>' +
      '<section class="anim" id="anim" hidden></section>' +})

# button in the meta row
rep!(t, %q{    (hasEx ? '<button type="button" id="playBtn">▶ 播放讲解</button>' : '') +},
        %q{    (s.tr ? '<button type="button" id="animBtn">▶ 运行动画</button>' : '') +
    (hasEx ? '<button type="button" id="playBtn">▶ 播放讲解</button>' : '') +})
rep!(t, "  const pb = $('#playBtn'); if (pb) pb.onclick = () => (PLAY.on ? stopPlay() : startPlay());",
        "  const ab2 = $('#animBtn'); if (ab2) ab2.onclick = () => (ANIM.on ? stopAnim() : startAnim());\n" \
        "  if (ANIM.on) renderAnim();\n" \
        "  const pb = $('#playBtn'); if (pb) pb.onclick = () => (PLAY.on ? stopPlay() : startPlay());")

# stop the animation when the context changes
rep!(t, "stopPlay(); S.sol = +t.dataset.i;", "stopPlay(); stopAnim(); S.sol = +t.dataset.i;")
rep!(t, "if (id !== S.cur) { stopPlay();", "if (id !== S.cur) { stopPlay(); stopAnim();")
rep!(t, "  if (!Array.isArray(s.ex)) return;\n  stopPlay();", "  if (!Array.isArray(s.ex)) return;\n  stopPlay(); stopAnim();")
rep!(t, "function startPlay(){\n  const p = curP(); if (!p) return;", "function startPlay(){\n  const p = curP(); if (!p) return;\n  stopAnim();")

ANIM_JS = <<~'JS'
/* ---------- 运行动画（回放录好的真实运行过程） ---------- */
const ANIM = {on: false, i: 0, playing: false, timer: null, rate: Number(ls.get('animRate', 1)) || 1, tr: null, order: []};
function curTrace(){
  const p = curP(); if (!p) return null;
  const s = solsFor(p)[S.sol];
  return s && s.tr && s.tr.steps && s.tr.steps.length ? s.tr : null;
}
function startAnim(){
  const tr = curTrace();
  if (!tr) { toast('这份解法没有录制动画'); return; }
  stopPlay();
  if (!S.explain) { S.explain = true; ls.set('explain', S.explain); }
  S.revealed = true;
  ANIM.on = true; ANIM.tr = tr; ANIM.i = 0; ANIM.playing = true; ANIM.order = [];
  renderSol();
  animGo(0);
}
function stopAnim(){
  ANIM.on = false; ANIM.playing = false;
  clearTimeout(ANIM.timer); ANIM.timer = null;
  clearPlayMark();
  const el = $('#anim'); if (el) { el.hidden = true; el.innerHTML = ''; }
  const b = $('#animBtn'); if (b) b.textContent = '▶ 运行动画';
}
function animState(upto){
  const st = {}, steps = ANIM.tr.steps;
  for (let k = 0; k <= upto && k < steps.length; k++) {
    const d = steps[k].d || {};
    for (const key in d) {
      if (d[key] === null) delete st[key];
      else { if (ANIM.order.indexOf(key) < 0) ANIM.order.push(key); st[key] = d[key]; }
    }
  }
  return st;
}
function animGo(i){
  if (!ANIM.on) return;
  const steps = ANIM.tr.steps;
  if (i >= steps.length) { ANIM.playing = false; ANIM.i = steps.length - 1; renderAnim(); toast('这段代码跑完了'); return; }
  if (i < 0) i = 0;
  ANIM.i = i;
  const st = steps[i];
  clearPlayMark();
  if (st.l > 0) {
    const row = document.querySelector('#codeBody .xl-row[data-line="' + st.l + '"]');
    if (row) {
      row.classList.add('playing');
      if (S.hideEx) revealEx(st.l, false);
      row.scrollIntoView({block: 'nearest', behavior: 'smooth'});
    }
  }
  renderAnim();
  clearTimeout(ANIM.timer);
  if (ANIM.playing) ANIM.timer = setTimeout(() => animGo(ANIM.i + 1), 700 / ANIM.rate);
}
function animToggle(){ ANIM.playing = !ANIM.playing; if (ANIM.playing) animGo(ANIM.i + 1); else { clearTimeout(ANIM.timer); renderAnim(); } }

/* value rendering */
function isPrim(v){ return v === null || typeof v === 'number' || typeof v === 'string' || typeof v === 'boolean'; }
function primHTML(v){
  if (v === null) return '<span class="v-null">None</span>';
  if (typeof v === 'boolean') return '<span class="v-bool">' + (v ? 'True' : 'False') + '</span>';
  if (typeof v === 'string') return '<span class="v-str">' + esc(JSON.stringify(v)) + '</span>';
  return '<span class="v-num">' + esc(String(v)) + '</span>';
}
function shortVal(v){
  if (isPrim(v)) return typeof v === 'string' ? JSON.stringify(v) : String(v);
  if (Array.isArray(v)) return '[' + v.map(shortVal).join(', ') + ']';
  if (v && v.__t === 'tuple') return '(' + (v.v || []).map(shortVal).join(', ') + ')';
  if (v && v.__t === 'set') return '{' + (v.v || []).map(shortVal).join(', ') + '}';
  if (v && v.__t === 'dict') return '{' + Object.keys(v.v || {}).map(k => k + ': ' + shortVal(v.v[k])).join(', ') + '}';
  if (v && v.__t === 'llist') return (v.v || []).join(' → ') + (v.cyc ? ' → …(环)' : '');
  if (v && v.__t === 'tree') return '树 ' + JSON.stringify(v.v || []);
  if (v && v.__t === 'interval') return '[' + (v.v || []).join(', ') + ']';
  if (v && v.__t === 'ops') return (v.v || []).map(x => x[0] + ' → ' + shortVal(x[1])).join('；');
  return v && v.v !== undefined ? String(v.v) : '';
}
function boxesHTML(arr, marks){
  return '<div class="boxes">' + arr.map((x, i) => {
    const m = marks && marks[i];
    return '<div class="bx' + (m ? ' bx-mark' : '') + '"><span class="bx-i">' + i + '</span>' +
      '<span class="bx-v">' + (isPrim(x) ? primHTML(x) : esc(shortVal(x))) + '</span>' +
      (m ? '<span class="bx-p">' + esc(m.join(',')) + '</span>' : '') + '</div>';
  }).join('') + '</div>';
}
function gridHTML(rows, hi){
  return '<div class="gridv">' + rows.map((r, i) =>
    '<div class="gr">' + (r || []).map((c, j) =>
      '<span class="gc' + (hi && hi[0] === i && hi[1] === j ? ' hi' : '') + '">' + esc(shortVal(c)) + '</span>').join('') + '</div>').join('') + '</div>';
}
function llistHTML(v){
  const parts = (v.v || []).map(x => '<span class="nd">' + esc(shortVal(x)) + '</span>');
  return '<div class="llist">' + parts.join('<span class="ar">→</span>') + (v.cyc ? '<span class="ar">↺ 有环</span>' : '') + '</div>';
}
function treeHTML(v){
  const vals = v.v || [];
  if (!vals.length) return '<span class="anim-empty">空树</span>';
  const depth = Math.floor(Math.log2(vals.length)) + 1;
  const W = Math.min(640, Math.pow(2, depth - 1) * 60 + 40), H = depth * 54 + 16;
  let out = '<div class="treev"><svg viewBox="0 0 ' + W + ' ' + H + '" width="' + W + '" height="' + H + '" role="img">';
  const pos = i => {
    const d = Math.floor(Math.log2(i + 1)), slot = i - (Math.pow(2, d) - 1), slots = Math.pow(2, d);
    return [(slot + 0.5) / slots * W, d * 54 + 22];
  };
  vals.forEach((val, i) => {
    if (val === null || val === undefined) return;
    const [x, y] = pos(i);
    if (i > 0) {
      const p = pos(Math.floor((i - 1) / 2));
      out += '<line x1="' + p[0] + '" y1="' + (p[1] + 12) + '" x2="' + x + '" y2="' + (y - 12) + '" stroke="var(--line)" stroke-width="1.5"/>';
    }
    out += '<circle cx="' + x + '" cy="' + y + '" r="14" fill="var(--surface-2)" stroke="var(--accent)" stroke-width="1.5"/>';
    out += '<text x="' + x + '" y="' + (y + 4) + '" text-anchor="middle" font-size="12" font-family="var(--mono)" fill="var(--ink)">' + esc(String(val)) + '</text>';
  });
  return out + '</svg></div>';
}
function pointerMarks(state, self, arr){
  const marks = {};
  if (arr.length > 30) return marks;
  for (const k in state) {
    if (k === self || k.indexOf('self.') === 0) continue;
    const v = state[k];
    if (typeof v === 'number' && Number.isInteger(v) && v >= 0 && v < arr.length && k.length <= 6) {
      (marks[v] = marks[v] || []).push(k);
    }
  }
  return marks;
}
function gridFocus(state){
  const pick = names => { for (const n of names) if (typeof state[n] === 'number') return state[n]; return null; };
  const r = pick(['r', 'i', 'row', 'x']), c = pick(['c', 'j', 'col', 'y']);
  return (r !== null && c !== null) ? [r, c] : null;
}
function valueHTML(name, v, state){
  if (isPrim(v)) return primHTML(v);
  if (Array.isArray(v)) {
    if (!v.length) return '<span class="anim-empty">[]（空）</span>';
    if (v.every(x => Array.isArray(x) && x.every(isPrim))) return gridHTML(v, gridFocus(state));
    if (v.every(isPrim)) return boxesHTML(v, pointerMarks(state, name, v));
    return '<div class="chips">' + v.map(x => '<span class="chip-v">' + esc(shortVal(x)) + '</span>').join('') + '</div>';
  }
  if (!v || typeof v !== 'object') return esc(String(v));
  if (v.__t === 'tuple') return '<div class="chips">' + (v.v || []).map(x => '<span class="chip-v">' + esc(shortVal(x)) + '</span>').join('') + '</div>';
  if (v.__t === 'set') return (v.v || []).length ? '<div class="chips">' + v.v.map(x => '<span class="chip-v">' + esc(shortVal(x)) + '</span>').join('') + '</div>' : '<span class="anim-empty">空集合</span>';
  if (v.__t === 'deque') return (v.v || []).length ? boxesHTML(v.v, null) : '<span class="anim-empty">空队列</span>';
  if (v.__t === 'dict') {
    const keys = Object.keys(v.v || {});
    return keys.length ? '<div class="kv">' + keys.map(k => '<span><b>' + esc(k) + '</b>: ' + esc(shortVal(v.v[k])) + '</span>').join('') + '</div>' : '<span class="anim-empty">空字典</span>';
  }
  if (v.__t === 'llist') return (v.v || []).length ? llistHTML(v) : '<span class="anim-empty">空链表</span>';
  if (v.__t === 'tree') return treeHTML(v);
  if (v.__t === 'interval') return '<span class="chip-v">[' + (v.v || []).join(', ') + ']</span>';
  if (v.__t === 'ops') return '<div class="chips">' + (v.v || []).map(x => '<span class="chip-v">' + esc(x[0] + ' → ' + shortVal(x[1])) + '</span>').join('') + '</div>';
  return '<span class="chip-v">' + esc(shortVal(v)) + '</span>';
}
function renderAnim(){
  const el = $('#anim'); if (!el || !ANIM.on || !ANIM.tr) return;
  el.hidden = false;
  const b = $('#animBtn'); if (b) b.textContent = '结束动画';
  const tr = ANIM.tr, steps = tr.steps, st = steps[ANIM.i] || {};
  const state = animState(ANIM.i), changed = st.d || {};
  const argTxt = Object.keys(tr.args || {}).map(k => k + '=' + shortVal(tr.args[k])).join(', ');
  const names = ANIM.order.filter(n => n in state);
  const locals = names.filter(n => n.indexOf('self.') !== 0), selfs = names.filter(n => n.indexOf('self.') === 0);
  const varRow = n => '<div class="vr' + (n in changed ? ' hot' : '') + '"><div class="vr-n">' + esc(n) + '</div><div class="vr-v">' + valueHTML(n, state[n], state) + '</div></div>';
  el.innerHTML =
    '<div class="anim-h"><span class="tag">运行动画</span>' +
      (argTxt ? '<span>输入 <code>' + esc(argTxt) + '</code></span>' : '<span>按 NeetCode 的 Example 1 运行</span>') +
      (tr.ret !== undefined && tr.ret !== null ? '<span>返回 <code>' + esc(shortVal(tr.ret)) + '</code></span>' : '') +
    '</div>' +
    '<div class="anim-bar">' +
      '<button type="button" id="anPrev" aria-label="上一步">◀◀</button>' +
      '<button type="button" id="anToggle">' + (ANIM.playing ? '⏸ 暂停' : '▶ 播放') + '</button>' +
      '<button type="button" id="anNext" aria-label="下一步">▶▶</button>' +
      '<span class="pos">' + (ANIM.i + 1) + ' / ' + steps.length + ' 步</span>' +
      '<input type="range" id="anSeek" min="0" max="' + (steps.length - 1) + '" value="' + ANIM.i + '" aria-label="进度">' +
      '<label>速度 <select id="anRate">' + [0.5, 1, 2, 4].map(r => '<option value="' + r + '"' + (r === ANIM.rate ? ' selected' : '') + '>' + r + '×</option>').join('') + '</select></label>' +
      '<button type="button" id="anStop">结束</button>' +
    '</div>' +
    (st.op ? '<div class="anim-op">▶ ' + esc(st.op) + '</div>' : '') +
    '<div class="anim-vars">' + (locals.length || selfs.length
      ? locals.map(varRow).join('') + (selfs.length ? '<div class="anim-note">对象里保存的状态</div>' + selfs.map(varRow).join('') : '')
      : '<span class="anim-empty">这一步还没有变量</span>') + '</div>' +
    (tr.trunc ? '<p class="anim-note">这题步数很多，动画只录了前 ' + steps.length + ' 步。</p>' : '');
  $('#anPrev').onclick = () => { ANIM.playing = false; animGo(ANIM.i - 1); };
  $('#anNext').onclick = () => { ANIM.playing = false; animGo(ANIM.i + 1); };
  $('#anToggle').onclick = animToggle;
  $('#anStop').onclick = stopAnim;
  $('#anSeek').oninput = e => { ANIM.playing = false; clearTimeout(ANIM.timer); animGo(+e.target.value); };
  $('#anRate').onchange = e => { ANIM.rate = Number(e.target.value) || 1; ls.set('animRate', ANIM.rate); };
}
JS
rep!(t, "/* ---------- 播放讲解 ---------- */", ANIM_JS + "\n/* ---------- 播放讲解 ---------- */")

# keyboard: A runs / stops the animation
rep!(t, "  else if ((k === 'p' || k === 'P') && detailShown)",
        "  else if ((k === 'a' || k === 'A') && detailShown) { if (!ANIM.on) startAnim(); else animToggle(); }\n" \
        "  else if ((k === 'p' || k === 'P') && detailShown)")
rep!(t, "<span><kbd>P</kbd> 播放讲解</span>", "<span><kbd>P</kbd> 播放讲解</span><span><kbd>A</kbd> 运行动画</span>")

File.write("template.html", t)
puts "patched"
