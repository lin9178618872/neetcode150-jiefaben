/* value rendering — the 生动 version.
   Every piece that can move carries data-fk (a key that stays the same from one step to the next) and data-fv (its
   value). flipPlay() slides each piece from where it was a step ago, bounces it when its value changed, brings in what
   is new and floats away what is gone (data-fe / data-fx pick how). The pictures follow the 小学生 explanations:
   a list is a row of numbered boxes with 👆 fingers, a stack is a pile of plates, a queue is a line, a set is a bag,
   a dict is a notebook, a linked list is a train, a grid is a map and a tree is a family tree. */
function isPrim(v){ return v === null || typeof v === 'number' || typeof v === 'string' || typeof v === 'boolean'; }
function isInfStr(v){ return v === 'inf' || v === '-inf'; }   // float('inf') is recorded as the string "inf"
function primHTML(v){
  if (v === null) return '<span class="v-null">None</span>';
  if (typeof v === 'boolean') return '<span class="v-bool ' + (v ? 'yes' : 'no') + '">' + (v ? 'True' : 'False') + '</span>';
  if (isInfStr(v)) return '<span class="v-num" title="无穷大">' + (v === 'inf' ? '∞' : '−∞') + '</span>';
  if (typeof v === 'string') return '<span class="v-str">' + esc(JSON.stringify(v)) + '</span>';
  return '<span class="v-num">' + esc(String(v)) + '</span>';
}
function shortVal(v){
  if (isInfStr(v)) return v === 'inf' ? '∞' : '−∞';
  if (isPrim(v)) return typeof v === 'string' ? JSON.stringify(v) : String(v);
  if (Array.isArray(v)) return '[' + v.map(itemLabel).join(', ') + ']';
  if (v && v.__t === 'tuple') return '(' + (v.v || []).map(itemLabel).join(', ') + ')';
  if (v && v.__t === 'set') return '{' + (v.v || []).map(itemLabel).join(', ') + '}';
  if (v && v.__t === 'deque') return 'deque([' + (v.v || []).map(itemLabel).join(', ') + '])';
  if (v && v.__t === 'dict') return '{' + Object.keys(v.v || {}).map(k => k + ': ' + itemLabel(v.v[k])).join(', ') + '}';
  if (v && v.__t === 'llist') return (v.v || []).map(itemLabel).join(' → ') + (v.cyc ? ' → …(环)' : '');
  if (v && v.__t === 'tree') return '树 ' + JSON.stringify(v.v || []);
  if (v && v.__t === 'interval') return '[' + (v.v || []).join(', ') + ']';
  if (v && v.__t === 'node') return '节点 ' + shortVal(v.v);
  if (v && v.__t === 'ops') return (v.v || []).map(x => x[0] + ' → ' + shortVal(x[1])).join('；');
  return v && v.v !== undefined ? String(v.v) : '';
}
/** One item inside a container: a whole tree or train would be too long, so name its first node. */
function itemLabel(x){
  if (x && x.__t === 'tree') return x.v && x.v.length && x.v[0] !== null ? '节点 ' + shortVal(x.v[0]) : 'None';
  if (x && x.__t === 'llist') return x.v && x.v.length ? '车厢 ' + shortVal(x.v[0]) : 'None';
  return shortVal(x);
}
const STACK_NAME = /stack|^stk$|^st$/i, QUEUE_NAME = /queue|^q\d?$|^dq$|^que$/i, HEAP_NAME = /heap|^pq$|^h$/i;
function vkind(name, v, ctx){
  const base = String(name).replace(/^self\./, ''), cu = ctx && ctx.cu;
  if (v === null) return 'none';
  if (typeof v === 'boolean') return 'bool';
  if (typeof v === 'number' || isInfStr(v)) return 'num';
  if (typeof v === 'string') return 'str';
  if (Array.isArray(v)) {
    if (v.length && v.every(x => Array.isArray(x))) return 'grid';
    if (cu && cu.heaps.has(name)) return 'list';
    if (cu && cu.queues.has(name)) return 'queue';
    if (STACK_NAME.test(base) || (cu && cu.stacks.has(name))) return 'stack';
    if (QUEUE_NAME.test(base)) return 'queue';
    return 'list';
  }
  if (!v || typeof v !== 'object') return 'other';
  if (v.__t === 'deque') return STACK_NAME.test(base) ? 'stack' : 'queue';
  return ({set: 'set', dict: 'dict', llist: 'llist', tree: 'tree', tuple: 'tuple'})[v.__t] || 'other';
}
/** What the code does with square brackets: which names index which lists (nums[i], grid[r][c]) and which functions it defines. */
const CU_CACHE = new Map();
function codeUse(code){
  const key = String(code || '');
  if (CU_CACHE.has(key)) return CU_CACHE.get(key);
  const src = key.replace(/#.*$/gm, ''), use = new Map(), any = new Set(), two = [], fns = [];
  let m;
  const re1 = /([A-Za-z_][\w.]*)\s*\[\s*([A-Za-z_]\w*)/g;
  while ((m = re1.exec(src))) { if (!use.has(m[1])) use.set(m[1], new Set()); use.get(m[1]).add(m[2]); any.add(m[2]); }
  const re2 = /([A-Za-z_][\w.]*)\s*\[\s*([A-Za-z_]\w*)[^\[\]\n]*\]\s*\[\s*([A-Za-z_]\w*)/g;
  while ((m = re2.exec(src))) two.push([m[1], m[2], m[3]]);
  const re3 = /\bdef\s+([A-Za-z_]\w*)/g;
  while ((m = re3.exec(src))) fns.push(m[1]);
  const loops = new Set(), re4 = /^\s*for\s+(.+?)\s+in\s/gm;          // names a for loop hands out one by one: they are not "added to"
  while ((m = re4.exec(src))) m[1].replace(/[()\[\]]/g, '').split(',').forEach(n => { n = n.trim(); if (n) loops.add(n); });
  // how a list is used tells what it is: .pop() from the back = a stack, .popleft() / .pop(0) = a queue, heapq = a heap
  const stacks = new Set(), queues = new Set(), heaps = new Set();
  const re5 = /([A-Za-z_][\w.]*)\.pop\(\s*\)/g, re6 = /([A-Za-z_][\w.]*)\.(?:popleft\(\s*\)|pop\(\s*0\s*\))/g, re7 = /heapq\.\w+\(\s*([A-Za-z_][\w.]*)/g;
  while ((m = re5.exec(src))) if (!/path|cur|comb|sub|res|ans|out|seq|perm|part|word|stones/i.test(m[1])) stacks.add(m[1]);
  while ((m = re6.exec(src))) queues.add(m[1]);
  while ((m = re7.exec(src))) heaps.add(m[1]);
  const out = {use: use, any: any, two: two, fns: fns, loops: loops, stacks: stacks, queues: queues, heaps: heaps};
  if (CU_CACHE.size > 60) CU_CACHE.clear();
  CU_CACHE.set(key, out);
  return out;
}
function animCtx(code, state, order, prev){
  const ctx = {state: state || {}, order: order || Object.keys(state || {}), cu: codeUse(code), prev: prev || null};
  ctx.pointed = pointedNames(ctx);
  return ctx;
}
/* 👆 fingers: whole numbers that point at a box of a list */
const IDX_NAMES = /^(i|j|k|l|r|lo|hi|low|high|mid|left|right|idx|index|start|end|p|q|fast|slow|cur|curr|ptr|pos|top|head|tail|p1|p2)$/;
function ptrsFor(name, len, ctx, strict){
  const out = {}, st = ctx.state || {};
  if (!len || len > 80) return out;
  const cu = ctx.cu, mine = cu && cu.use.get(name);
  for (const k of (ctx.order && ctx.order.length ? ctx.order : Object.keys(st))) {
    if (k === name || !(k in st) || k.indexOf('self.') === 0) continue;
    const v = st[k];
    if (typeof v !== 'number' || !Number.isInteger(v) || v < 0 || v >= len) continue;
    const here = !!(mine && mine.has(k)), elsewhere = !here && !!(cu && cu.any.has(k));
    if (here || (!strict && !elsewhere && IDX_NAMES.test(k))) (out[v] = out[v] || []).push(k);
  }
  return out;
}
function pointedNames(ctx){
  const out = new Set(), st = ctx.state || {};
  for (const n in st) {
    const v = st[n], kind = vkind(n, v, ctx);
    let m = null;
    if (kind === 'list' && v.length) m = ptrsFor(n, v.length, ctx, false);
    else if (kind === 'str' && v.length && v.length <= 60) m = ptrsFor(n, [...v].length, ctx, true);
    if (m) Object.keys(m).forEach(i => m[i].forEach(k => out.add(k)));
  }
  return out;
}
const PTR_FIXED = {l: 0, left: 0, lo: 0, low: 0, start: 0, i: 0, slow: 0, r: 1, right: 1, hi: 1, high: 1, end: 1, j: 1, fast: 1, mid: 2, m: 2, k: 3};
const PTR_COLORS = ['var(--accent)', 'var(--fuzzy)', 'var(--got)', 'var(--forgot)', 'var(--tk-kw)', 'var(--tk-bi)'];
function ptrColor(k, ctx){
  if (Object.prototype.hasOwnProperty.call(PTR_FIXED, k)) return PTR_COLORS[PTR_FIXED[k]];
  const i = ((ctx && ctx.order) || []).indexOf(k);
  return PTR_COLORS[i < 0 ? 4 : 3 + i % 3];
}
function ptrTag(owner, k, ctx){
  return '<span class="ptr" style="--pc:' + ptrColor(k, ctx) + '" data-fk="' + esc(owner + '^' + k) + '" data-fe="fade"><i>👆</i>' + esc(k) + '</span>';
}
/* two fingers such as l and r mark a stretch of boxes: the sliding window, or the part binary search still looks at */
const PAIRS = [['l', 'r'], ['left', 'right'], ['lo', 'hi'], ['low', 'high'], ['start', 'end'], ['L', 'R'], ['i', 'j']];
function bandOf(marks, st){
  const on = new Set();
  Object.keys(marks).forEach(i => marks[i].forEach(n => on.add(n)));
  for (const [a, b] of PAIRS) if (on.has(a) && on.has(b) && st[a] <= st[b]) return [st[a], st[b]];
  return null;
}
function sameBag(a, b){
  if (!Array.isArray(a) || !Array.isArray(b) || a.length !== b.length || a.length < 2) return false;
  const c = {};
  a.forEach(x => { const k = keyOf(x); c[k] = (c[k] || 0) + 1; });
  for (const x of b) { const k = keyOf(x); if (!c[k]) return false; c[k]--; }
  return a.some((x, i) => keyOf(x) !== keyOf(b[i]));
}
/** keys that follow the value (the 2nd "3" stays the 2nd "3"): used when a list was only rearranged, so boxes slide */
function occKeys(owner, arr){
  const occ = {};
  return arr.map(x => { const k = keyOf(x); occ[k] = (occ[k] || 0) + 1; return owner + '{' + k + '}#' + occ[k]; });
}
/** a row of numbered boxes (a list, or a string that the code reads letter by letter) */
function cellsHTML(name, arr, ctx, chars){
  const marks = ptrsFor(name, arr.length, ctx, chars), band = bandOf(marks, ctx.state || {});
  const np = Math.max(0, ...Object.keys(marks).map(i => marks[i].length));
  const pv = ctx.prev ? ctx.prev[name] : undefined;
  const perm = sameBag(chars && typeof pv === 'string' ? [...pv] : pv, arr), k2 = occKeys(name, arr);
  const heap = !chars && (HEAP_NAME.test(String(name).replace(/^self\./, '')) || !!(ctx.cu && ctx.cu.heaps.has(name)));
  return '<div class="cells' + (chars ? ' chars' : '') + (np ? ' has-p' : '') + '"' + (np ? ' style="--np:' + np + '"' : '') + (perm ? ' data-perm="1"' : '') + '>' +
    arr.map((x, i) => {
      const ps = marks[i] || [];
      const cls = 'cell' + (typeof x === 'boolean' ? (x ? ' c-yes' : ' c-no') : '') + (band && i >= band[0] && i <= band[1] ? ' in-win' : '') +
        (ps.length ? ' pointed' : '') + (ctx.hi && ctx.hi.has(i) ? ' added' : '');
      const shown = chars ? '<span class="v-ch">' + esc(x === ' ' ? '␣' : x) + '</span>' : isPrim(x) ? primHTML(x) : esc(itemLabel(x));
      return '<div class="' + cls + '" data-fk="' + esc(name + '[' + i + ']') + '" data-fk2="' + esc(k2[i]) + '" data-fv="' + esc(keyOf(x)) + '" data-fe="drop" data-fx="lift">' +
        '<span class="cell-i">' + i + '</span><span class="cell-v fv">' + shown + '</span>' +
        (heap && i === 0 ? '<span class="cell-crown">👑 堆顶</span>' : '') +
        (ps.length ? '<span class="cell-p">' + ps.map(k => ptrTag(name, k, ctx)).join('') + '</span>' : '') + '</div>';
    }).join('') + '</div>';
}
/** a stack is a pile of plates: the last one put on is on top */
function platesHTML(name, arr, ctx){
  const n = arr.length;
  let h = '<div class="plates">';
  for (let i = n - 1; i >= 0; i--) {
    const x = arr[i];
    h += '<div class="plate' + (i === n - 1 ? ' top' : '') + (ctx.hi && ctx.hi.has(i) ? ' added' : '') + '" data-fk="' + esc(name + '[' + i + ']') + '" data-fv="' + esc(keyOf(x)) + '" data-fe="drop" data-fx="lift">' +
      '<span class="plate-v fv">' + (isPrim(x) ? primHTML(x) : esc(itemLabel(x))) + '</span>' +
      (i === n - 1 ? '<span class="plate-tag" data-fk="' + esc(name + '^top') + '" data-fe="fade">← 最上面</span>' : '') + '</div>';
  }
  return h + '<div class="plates-base"></div></div>';
}
/** a queue is a line of people: they join at the back and leave from the front */
function queueHTML(name, arr, ctx){
  const occ = {}, keys = [];
  for (let i = arr.length - 1; i >= 0; i--) { const k = keyOf(arr[i]); occ[k] = (occ[k] || 0) + 1; keys[i] = name + '{' + k + '}#' + occ[k]; }
  return '<div class="queue"><span class="q-end">队头</span>' + arr.map((x, i) =>
    '<span class="q-item' + (i === 0 ? ' first' : '') + (ctx.hi && ctx.hi.has(i) ? ' added' : '') + '" data-fk="' + esc(keys[i]) + '" data-fv="' + esc(keyOf(x)) + '" data-fe="slideL" data-fx="leaveL">' +
      '<span class="fv">' + (isPrim(x) ? primHTML(x) : esc(itemLabel(x))) + '</span></span>').join('') +
    '<span class="q-end">队尾</span></div>';
}
/** a set is a bag that never holds the same thing twice */
function bagHTML(name, items, ctx){
  return '<div class="bag">' + items.map(x => {
    const k = keyOf(x);
    return '<span class="bag-item' + (ctx.hi && ctx.hi.has(k) ? ' added' : '') + '" data-fk="' + esc(name + '{' + k + '}') + '" data-fe="drop" data-fx="fade">' + esc(itemLabel(x)) + '</span>';
  }).join('') + '</div>';
}
/** a dict is a notebook of 「key → value」 lines */
function notebookHTML(name, d, ctx){
  return '<div class="nbk">' + Object.keys(d).map(k => {
    const val = itemLabel(d[k]), wide = [...k].length + [...val].length > 20;   // a long line gets the whole width of the page
    return '<div class="nbk-row' + (wide ? ' wide' : '') + (ctx.hi && ctx.hi.has(k) ? ' added' : '') + '" data-fk="' + esc(name + '{' + k + '}') + '" data-fv="' + esc(keyOf(d[k])) + '" data-fe="write" data-fx="fade">' +
      '<b class="nbk-k">' + esc(k) + '</b><span class="nbk-ar">→</span><span class="nbk-v fv">' + esc(val) + '</span></div>';
  }).join('') + '</div>';
}
/** a linked list is a train; cars keep their key when the train gets longer at the front or shorter at the back */
function trainHTML(name, v){
  const vals = v.v || [], occ = {}, keys = [];
  for (let i = vals.length - 1; i >= 0; i--) { const k = keyOf(vals[i]); occ[k] = (occ[k] || 0) + 1; keys[i] = name + '#' + k + '#' + occ[k]; }
  return '<div class="train">' + vals.map((x, i) => (i ? '<span class="coupler"></span>' : '') +
    '<span class="car' + (i === 0 ? ' head' : '') + '" data-fk="' + esc(keys[i]) + '" data-fv="' + esc(keyOf(x)) + '" data-fe="pop" data-fx="fade"><span class="car-v fv">' + esc(itemLabel(x)) + '</span></span>').join('') +
    '<span class="coupler"></span>' + (v.cyc ? '<span class="car-end cyc">↺ 又接回前面（有环）</span>' : '<span class="car-end">None</span>') + '</div>';
}
/* a grid is a map: every square keeps its place, the square being looked at wears a ring that slides along */
function gridFocus(name, rows, ctx){
  const st = ctx.state || {}, R = rows.length;
  const ok = (r, c) => Number.isInteger(st[r]) && Number.isInteger(st[c]) && st[r] >= 0 && st[r] < R && st[c] >= 0 && st[c] < (rows[st[r]] || []).length;
  if (ctx.cu) for (const [a, r, c] of ctx.cu.two) if (a === name && ok(r, c)) return [st[r], st[c]];
  for (const [r, c] of [['r', 'c'], ['i', 'j'], ['row', 'col'], ['x', 'y']]) if (ok(r, c)) return [st[r], st[c]];
  return null;
}
function gridPal(name, rows){
  const vals = new Set();
  for (const r of rows) for (const c of (r || [])) { vals.add(keyOf(c)); if (vals.size > 6) return null; }
  const a = [...vals];
  if (a.every(k => k === 'true' || k === 'false')) return {'true': 'g-yes'};
  if (a.every(k => k === '"1"' || k === '"0"' || k === '1' || k === '0')) return {'"1"': 'g-one', '1': 'g-one', '"0"': 'g-zero', '0': 'g-zero'};
  if (a.length > 5 || /dp|memo|cache|dist|cost|count|cnt|res|ans/i.test(name)) return null;
  const pal = {};
  a.slice().sort().forEach((k, i) => { pal[k] = 'g-c' + i; });
  return pal;
}
function gridPlain(c){
  if (c === 2147483647 || c === 'inf') return '∞';
  if (c === '-inf') return '−∞';
  if (typeof c === 'string' && [...c].length === 1) return c === ' ' ? '␣' : c;
  if (typeof c === 'boolean') return c ? 'T' : 'F';
  return itemLabel(c);
}
function gridCell(c){ return esc(gridPlain(c)); }
function gridHTML(name, rows, ctx){
  const f = gridFocus(name, rows, ctx), pal = gridPal(name, rows);
  const cols = Math.max(0, ...rows.map(r => (r || []).length));
  const nums = rows.length <= 14 && cols <= 14 && cols > 1 && rows.every(r => (r || []).every(c => [...gridPlain(c)].length <= 2));   // row / column numbers line up only over narrow squares
  return '<div class="gmap">' +
    (nums ? '<div class="gm-r gm-head"><span class="gm-n"></span>' + Array.from({length: cols}, (_, j) => '<span class="gm-n">' + j + '</span>').join('') + '</div>' : '') +
    rows.map((r, i) => '<div class="gm-r">' + (nums ? '<span class="gm-n">' + i + '</span>' : '') + (r || []).map((c, j) => {
      const k = keyOf(c), on = !!f && f[0] === i && f[1] === j;
      const cls = 'gm-c' + (pal && pal[k] ? ' ' + pal[k] : c === -1 ? ' g-wall' : '') + (on ? ' focus' : '');
      return '<span class="' + cls + '" data-fk="' + esc(name + '[' + i + '][' + j + ']') + '" data-fv="' + esc(k) + '"><span class="fv">' + gridCell(c) + '</span>' +
        (on ? '<span class="gm-ring" data-fk="' + esc(name + '@focus') + '" data-fe="fade"></span>' : '') + '</span>';
    }).join('') + '</div>').join('') + '</div>';
}
/* a tree is a family tree. The recorded list is LeetCode's level order (a missing child is null), so build the real
   tree first; x = the node's place in left-to-right (in-order) reading, y = its depth — no two nodes can overlap */
function treeParse(vals){
  if (!vals || !vals.length || vals[0] === null || vals[0] === undefined) return null;
  const root = {v: vals[0], l: null, r: null}, q = [root];
  let i = 1;
  while (q.length && i < vals.length) {
    const n = q.shift();
    if (i < vals.length) { if (vals[i] !== null && vals[i] !== undefined) { n.l = {v: vals[i], l: null, r: null}; q.push(n.l); } i++; }
    if (i < vals.length) { if (vals[i] !== null && vals[i] !== undefined) { n.r = {v: vals[i], l: null, r: null}; q.push(n.r); } i++; }
  }
  return root;
}
function treeLayout(name, vals){
  const root = treeParse(vals);
  if (!root) return null;
  const list = [];
  let maxD = 0;
  (function walk(n, d){ if (!n) return; walk(n.l, d + 1); n.x = list.length; n.d = d; list.push(n); if (d > maxD) maxD = d; walk(n.r, d + 1); })(root, 0);
  const occ = {};
  list.forEach(n => { const k = keyOf(n.v); occ[k] = (occ[k] || 0) + 1; n.key = name + '@' + k + '#' + occ[k]; });
  return {root: root, list: list, maxD: maxD};
}
/** the same list the recorder makes for a subtree (level order, at most 63 entries, trailing nulls dropped) */
function treeSer(node){
  const out = [], q = [node];
  let count = 0;
  while (q.length && count < 63) { const n = q.shift(); count++; if (!n) { out.push(null); continue; } out.push(n.v); q.push(n.l, n.r); }
  while (out.length && out[out.length - 1] === null) out.pop();
  return JSON.stringify(out);
}
function treeHTML(name, v, ctx, at){
  const T = treeLayout(name, v.v || []);
  if (!T) return '<span class="anim-empty">空树（None）</span>';
  const labels = at || {}, maxLab = Math.max(0, ...Object.keys(labels).map(k => labels[k].length));
  const GX = 40, GY = 54, W = T.list.length * GX + 8 + (maxLab ? 46 : 0), H = (T.maxD + 1) * GY + 4 + Math.max(0, maxLab - 2) * 12;
  const X = n => n.x * GX + GX / 2 + 4, Y = n => n.d * GY + 20;
  let edges = '', nodes = '', tags = '';
  T.list.forEach(n => {
    [n.l, n.r].forEach(c => { if (c) edges += '<line class="t-edge" x1="' + X(n) + '" y1="' + (Y(n) + 14) + '" x2="' + X(c) + '" y2="' + (Y(c) - 14) + '"/>'; });
    const who = labels[n.key] || [];
    nodes += '<g transform="translate(' + X(n) + ' ' + Y(n) + ')"><g class="t-node' + (who.length ? ' pointed' : '') + '" data-fk="' + esc(n.key) + '" data-fv="' + esc(keyOf(n.v)) + '" data-fe="pop">' +
      '<g class="fv"><circle r="14"/><text y="4">' + esc(String(n.v)) + '</text></g></g></g>';
    who.forEach((w, i) => {
      tags += '<g transform="translate(' + (X(n) + 17) + ' ' + (Y(n) + 4 + (i - (who.length - 1) / 2) * 12) + ')"><g class="t-ptr" data-fk="' + esc(name + '^' + w) + '" data-fe="fade">' +
        '<text style="fill:' + ptrColor(w, ctx) + '">👈' + esc(w) + '</text></g></g>';
    });
  });
  return '<div class="treev"><svg viewBox="0 0 ' + W + ' ' + H + '" width="' + W + '" height="' + H + '" role="img" aria-label="树">' + edges + nodes + tags + '</svg></div>';
}
/** In recursion the names only see their own part of the tree, so keep the whole input tree on screen and put a 👆
    on the node each tree name stands on now. Worth it only if some step really stands inside the tree. */
function wholeTree(tr){
  if (tr.__whole !== undefined) return tr.__whole;
  tr.__whole = null;
  const args = tr.args || {};
  const nm = Object.keys(args).find(k => args[k] && args[k].__t === 'tree' && (args[k].v || []).filter(x => x !== null).length >= 3);
  if (!nm) return null;
  const vals = args[nm].v, T = treeLayout('__whole', vals);
  if (!T) return null;
  const bySer = new Map();
  T.list.forEach(n => { const s = treeSer(n); if (!bySer.has(s)) bySer.set(s, n.key); });
  const all = JSON.stringify(vals);
  const inside = tr.steps.some(step => Object.keys(step.d || {}).some(k => {
    const x = step.d[k];
    if (!x || x.__t !== 'tree' || !x.v || !x.v.length) return false;
    const s = JSON.stringify(x.v);
    return s !== all && bySer.has(s);
  }));
  if (inside) tr.__whole = {name: nm, vals: vals, bySer: bySer};
  return tr.__whole;
}
function wholeTreeRow(tr, state, names, ctx){
  const W = wholeTree(tr);
  if (!W) return '';
  const at = {};
  names.forEach(n => {
    const x = state[n];
    if (!x || x.__t !== 'tree' || !x.v || !x.v.length) return;
    const k = W.bySer.get(JSON.stringify(x.v));
    if (k) (at[k] = at[k] || []).push(n);
  });
  return '<div class="vr ctx" data-fk="row:__whole" data-fe="fade" data-fx="fade"><div class="vr-n">🌳 整棵树<small>一开始输入的样子；👈 是每个名字现在站在哪个节点</small></div>' +
    '<div class="vr-v">' + treeHTML('__whole', {__t: 'tree', v: W.vals}, ctx, at) + '</div></div>';
}
function valueHTML(name, v, state, hi, ctx){
  ctx = Object.assign({state: state || {}, order: null, cu: null, prev: null}, ctx || {}, {hi: hi || null});
  const kind = vkind(name, v, ctx);
  if (kind === 'none' || kind === 'bool' || kind === 'num' || kind === 'str') {
    if (kind === 'str' && v.length && v.length <= 60) {
      const chars = [...v];
      if (Object.keys(ptrsFor(name, chars.length, ctx, true)).length) return cellsHTML(name, chars, ctx, true);
    }
    const counts = typeof v === 'number' && !(ctx.cu && ctx.cu.loops.has(name));
    return '<span class="pv" data-fk="' + esc('v:' + name) + '" data-fv="' + esc(keyOf(v)) + '"' + (counts ? ' data-fn="' + v + '"' : '') + '>' +
      '<span class="fv">' + primHTML(v) + '</span></span>';
  }
  if (kind === 'grid') return gridHTML(name, v, ctx);
  if (kind === 'list') return v.length ? cellsHTML(name, v, ctx) : '<span class="anim-empty">[]（一排空格子）</span>';
  if (kind === 'stack') {
    const a = Array.isArray(v) ? v : (v.v || []);
    return !a.length ? '<span class="anim-empty">空的（一个盘子也没有）</span>' : a.length <= 16 ? platesHTML(name, a, ctx) : cellsHTML(name, a, ctx);
  }
  if (kind === 'queue') {
    const a = Array.isArray(v) ? v : (v.v || []);
    return !a.length ? '<span class="anim-empty">队伍是空的</span>' : a.length <= 30 ? queueHTML(name, a, ctx) : cellsHTML(name, a, ctx);
  }
  if (kind === 'set') return (v.v || []).length ? bagHTML(name, v.v, ctx) : '<span class="anim-empty">空袋子（什么都没装）</span>';
  if (kind === 'dict') return Object.keys(v.v || {}).length ? notebookHTML(name, v.v, ctx) : '<span class="anim-empty">空记事本（还没写东西）</span>';
  if (kind === 'llist') return (v.v || []).length ? trainHTML(name, v) : '<span class="anim-empty">没有车厢（None）</span>';
  if (kind === 'tree') {
    // when the whole input tree is on screen with 👈 marks, a name standing on one of its nodes is just a small tag
    // (drawing its subtree again would make the panel grow and shrink at every step)
    if (ctx.whole && v.v && v.v.length && ctx.whole.bySer.has(JSON.stringify(v.v)))
      return '<span class="chip-v tree-ref" data-fk="' + esc('v:' + name) + '" data-fv="' + esc(keyOf(v.v[0])) + '"><span class="fv">🌳 节点 ' + esc(shortVal(v.v[0])) + '</span></span>' +
        '<span class="tree-ref-tip">在上面整棵树里找 👈' + esc(name) + '</span>';
    return treeHTML(name, v, ctx);
  }
  if (kind === 'tuple') return '<div class="chips">' + (v.v || []).map((x, i) => '<span class="chip-v" data-fk="' + esc(name + '(' + i + ')') + '" data-fv="' + esc(keyOf(x)) + '"><span class="fv">' + esc(itemLabel(x)) + '</span></span>').join('') + '</div>';
  if (v && v.__t === 'interval') return '<span class="chip-v">[' + (v.v || []).join(', ') + ']</span>';
  if (v && v.__t === 'ops') return '<div class="chips">' + (v.v || []).map(x => '<span class="chip-v">' + esc(x[0] + ' → ' + shortVal(x[1])) + '</span>').join('') + '</div>';
  return '<span class="chip-v">' + esc(shortVal(v)) + '</span>';
}
function animLayout(on){
  const card = document.querySelector('#detail .sols'), sheet = document.querySelector('#detail .sheet');
  if (card) card.classList.toggle('anim-on', !!on);
  if (sheet) sheet.classList.toggle('wide', !!on);
}
function listOf(v){
  if (Array.isArray(v)) return {kind: 'list', items: v};
  if (v && (v.__t === 'deque' || v.__t === 'tuple')) return {kind: 'list', items: v.v || []};
  if (v && v.__t === 'set') return {kind: 'set', items: v.v || []};
  return null;
}
function keyOf(x){ try { return JSON.stringify(x); } catch (e) { return String(x); } }

/* ---------- 刚刚发生了什么: said the way the explanations say it ---------- */
const KIND_ICON = {num: '🔢', str: '🔤', bool: '🔘', none: '∅', list: '📦', grid: '🗺️', stack: '🍽️', queue: '🚶', set: '👜', dict: '📒', llist: '🚃', tree: '🌳', tuple: '📦', other: '•'};
function fmtNum(x){ return Number.isInteger(x) ? String(x) : String(Math.round(x * 10000) / 10000); }
function gridTxt(c){ return c === 2147483647 ? '∞' : itemLabel(c); }
function listChange(kind, a, b, nm, I, S){
  const ka = a.map(keyOf), kb = b.map(keyOf), la = a.length, lb = b.length, ic = (KIND_ICON[kind] || '📦') + ' ';
  const same = (xo, yo, n) => { for (let t = 0; t < n; t++) if (ka[xo + t] !== kb[yo + t]) return false; return true; };
  if (kind === 'set') {
    const add = b.filter((x, i) => ka.indexOf(kb[i]) < 0), del = a.filter((x, i) => kb.indexOf(ka[i]) < 0);
    if (add.length && !del.length) return '👜 ' + nm + ' 袋子里放进 ' + I(add.map(itemLabel).join('、'));
    if (del.length && !add.length) return '👜 ' + nm + ' 从袋子里拿出 ' + S(del.map(itemLabel).join('、'));
    if (add.length) return '👜 ' + nm + ' 放进 ' + I(add.map(itemLabel).join('、')) + '，拿出 ' + S(del.map(itemLabel).join('、'));
    return '👜 ' + nm + ' 里的东西更新了';
  }
  if (lb === la + 1 && same(0, 0, la)) {
    const x = itemLabel(b[lb - 1]);
    return kind === 'stack' ? '🍽️ ' + nm + ' 放上一个盘子 ' + I(x) : kind === 'queue' ? '🚶 ' + nm + ' 队尾来了 ' + I(x) : ic + nm + ' 最后面放进 ' + I(x);
  }
  if (lb === la - 1 && same(0, 0, lb)) {
    const x = itemLabel(a[la - 1]);
    return kind === 'stack' ? '🍽️ ' + nm + ' 拿走最上面的盘子 ' + S(x) : kind === 'queue' ? '🚶 ' + nm + ' 队尾的 ' + S(x) + ' 走了' : ic + nm + ' 拿走最后一个 ' + S(x);
  }
  if (lb === la - 1 && same(1, 0, lb)) return kind === 'queue' ? '🚶 ' + nm + ' 队头的 ' + S(itemLabel(a[0])) + ' 出队了' : ic + nm + ' 拿走最前面的 ' + S(itemLabel(a[0]));
  if (lb === la + 1 && same(0, 1, la)) return kind === 'queue' ? '🚶 ' + nm + ' 队头插进 ' + I(itemLabel(b[0])) : ic + nm + ' 最前面放进 ' + I(itemLabel(b[0]));
  if (la === lb) {
    const diff = [];
    for (let i = 0; i < la; i++) if (ka[i] !== kb[i]) diff.push(i);
    if (diff.length === 2 && ka[diff[0]] === kb[diff[1]] && ka[diff[1]] === kb[diff[0]]) return '🔁 ' + nm + ' 第 ' + diff[0] + ' 格和第 ' + diff[1] + ' 格换了位置';
    if (diff.length && diff.length <= 3) return ic + nm + ' ' + diff.map(i => '第 ' + i + ' 格：' + S(itemLabel(a[i])) + ' → ' + I(itemLabel(b[i]))).join('；');
    if (diff.length && sameBag(a, b)) return '🔀 ' + nm + ' 里的东西重新排了顺序';
    if (diff.length) return ic + nm + ' 有 ' + diff.length + ' 格变了';
  }
  return ic + nm + ' 现在有 ' + I(String(lb)) + ' 个：' + I(shortVal(b));
}
function gridChange(o, n, nm, I, S){
  const ko = o.map(keyOf), kn = n.map(keyOf);
  if (n.length > o.length && ko.every((k, i) => k === kn[i])) return '📦 ' + nm + ' 多了一行 ' + I(shortVal(n[n.length - 1]));
  if (n.length < o.length && kn.every((k, i) => k === ko[i])) return '📦 ' + nm + ' 拿走了最后一行 ' + S(shortVal(o[o.length - 1]));
  if (n.length === o.length) {
    const ch = [];
    n.forEach((r, i) => (r || []).forEach((c, j) => { const oc = (o[i] || [])[j]; if (keyOf(oc) !== keyOf(c)) ch.push([i, j, oc, c]); }));
    if (ch.length && ch.length <= 3) return '🗺️ ' + nm + ' ' + ch.map(([i, j, oc, c]) => '第 ' + i + ' 行第 ' + j + ' 列：' + (oc === undefined ? '' : S(gridTxt(oc)) + ' → ') + I(gridTxt(c))).join('；');
    if (ch.length) return '🗺️ ' + nm + ' 有 ' + ch.length + ' 格变了';
  }
  return '🗺️ ' + nm + ' 现在有 ' + I(String(n.length)) + ' 行';
}
/** What changed between two values of the same name, in the words of the explanations. */
function describeChange(name, oldV, newV, ctx){
  const nm = '<b>' + esc(name) + '</b>', I = x => '<i>' + esc(x) + '</i>', S = x => '<s>' + esc(x) + '</s>';
  const kind = vkind(name, newV === undefined || newV === null ? oldV : newV, ctx);
  if (oldV === undefined) {
    if (isPrim(newV)) return '🆕 准备好 ' + nm + ' = ' + I(shortVal(newV));
    const l0 = listOf(newV);
    const empty = (l0 && !l0.items.length) || (newV && newV.__t === 'dict' && !Object.keys(newV.v || {}).length);
    if (empty) return '🆕 ' + nm + ' 准备好了：' + ({stack: '一摞空盘子', queue: '一条空队伍', set: '一个空袋子', dict: '一本空记事本', list: '一排空格子'}[kind] || '现在是空的');
    if (kind === 'llist') return '🆕 ' + nm + ' 指着一列火车：' + I(shortVal(newV));
    if (kind === 'tree') return '🆕 ' + nm + ' 指着一棵树，树根是 ' + I(itemLabel(newV).replace('节点 ', ''));
    if (kind === 'grid') return '🆕 ' + nm + ' 建好了：' + I(newV.length + ' 行 × ' + ((newV[0] || []).length) + ' 列') + ' 的格子';
    return '🆕 ' + nm + ' 建好了：' + I(shortVal(newV));
  }
  if (newV === null && !isPrim(oldV)) return '∅ ' + nm + ' 变成 ' + I('None') + '（什么都没有了）';
  if (isPrim(oldV) && isPrim(newV)) {
    if (typeof oldV === 'number' && typeof newV === 'number') {
      const d = newV - oldV;
      if (ctx && ctx.pointed && ctx.pointed.has(name) && Math.abs(d) === 1) return '👆 ' + nm + (d > 0 ? ' 往右挪一格：' : ' 往左挪一格：') + S(shortVal(oldV)) + ' → ' + I(shortVal(newV));
      const loop = ctx && ctx.cu && ctx.cu.loops.has(name);
      return '🔢 ' + nm + '：' + S(shortVal(oldV)) + ' → ' + I(shortVal(newV)) + (!loop && isFinite(d) && d ? (d > 0 ? '（加了 ' + fmtNum(d) + '）' : '（减了 ' + fmtNum(-d) + '）') : '');
    }
    if (typeof newV === 'boolean') return '🔘 ' + nm + ' 变成 ' + I(newV ? 'True' : 'False') + (newV ? '（是）' : '（不是）');
    if (typeof oldV === 'string' && typeof newV === 'string' && newV.length > oldV.length && newV.indexOf(oldV) === 0)
      return '🔤 ' + nm + ' 后面接上 ' + I(JSON.stringify(newV.slice(oldV.length))) + '，现在是 ' + I(JSON.stringify(newV));
    return (KIND_ICON[kind] || '•') + ' ' + nm + '：' + S(shortVal(oldV)) + ' → ' + I(shortVal(newV));
  }
  if (kind === 'grid' && Array.isArray(oldV) && Array.isArray(newV)) return gridChange(oldV, newV, nm, I, S);
  const a = listOf(oldV), b = listOf(newV);
  if (a && b && a.kind === b.kind) return listChange(kind, a.items, b.items, nm, I, S);
  if (oldV && newV && oldV.__t === 'dict' && newV.__t === 'dict') {
    const ov = oldV.v || {}, nv = newV.v || {};
    const addK = Object.keys(nv).filter(k => !(k in ov)), chK = Object.keys(nv).filter(k => k in ov && keyOf(ov[k]) !== keyOf(nv[k])), goneK = Object.keys(ov).filter(k => !(k in nv));
    const parts = [];
    if (addK.length) parts.push('记事本上写下 ' + I(addK.map(k => k + ' → ' + itemLabel(nv[k])).join('、')));
    if (chK.length) parts.push('把 ' + chK.map(k => I(k) + ' 从 ' + S(itemLabel(ov[k])) + ' 改成 ' + I(itemLabel(nv[k]))).join('、'));
    if (goneK.length) parts.push('擦掉了 ' + S(goneK.join('、')));
    if (parts.length) return '📒 ' + nm + ' ' + parts.join('；');
  }
  if (newV && newV.__t === 'llist') {
    const o = oldV && oldV.__t === 'llist' ? (oldV.v || []) : null, n = newV.v || [];
    if (o) {
      const ko = o.map(keyOf).join('|'), kn = n.map(keyOf).join('|');
      if (n.length === o.length - 1 && o.slice(1).map(keyOf).join('|') === kn) return '🚃 ' + nm + ' 往后走了一节车厢，现在指着 ' + I(itemLabel(n[0]));
      if (n.length === o.length + 1 && n.slice(1).map(keyOf).join('|') === ko) return '🚃 ' + nm + ' 前面接上了一节车厢 ' + I(itemLabel(n[0]));
    }
    return '🚃 ' + nm + ' 现在是：' + I(shortVal(newV));
  }
  if (newV && newV.__t === 'tree') {
    const r0 = x => x && x.__t === 'tree' && x.v && x.v.length ? x.v[0] : undefined;
    if (oldV && oldV.__t === 'tree' && keyOf(r0(oldV)) === keyOf(r0(newV))) return '🌳 ' + nm + ' 这棵树变了：' + I(JSON.stringify(newV.v));
    return '🌳 ' + nm + ' 现在指着节点 ' + I(shortVal(r0(newV)));
  }
  return (KIND_ICON[kind] || '•') + ' ' + nm + ' 变成 ' + I(shortVal(newV));
}
/** Which entries are new, so the renderer can outline them. */
function addedMarks(oldV, newV){
  const out = new Set();
  const a = listOf(oldV), b = listOf(newV);
  if (b) {
    const ak = a ? a.items.map(keyOf) : [];
    b.items.forEach((x, i) => { if (ak.indexOf(keyOf(x)) < 0) out.add(b.kind === 'set' ? keyOf(x) : i); });
    return out;
  }
  if (newV && newV.__t === 'dict') {
    const ov = (oldV && oldV.__t === 'dict' && oldV.v) || {}, nv = newV.v || {};
    Object.keys(nv).forEach(k => { if (!(k in ov) || keyOf(ov[k]) !== keyOf(nv[k])) out.add(k); });
  }
  return out;
}
function sameVal(a, b){
  try { return a !== undefined && b !== undefined && JSON.stringify(a) === JSON.stringify(b); } catch (e) { return false; }
}

/* ---------- if / while / for: did the condition hold? (read from where the run went next) ---------- */
function lineIndent(s){ return /^[ \t]*/.exec(s)[0].replace(/\t/g, '    ').length; }
function headerOf(text){
  const m = /^\s*(if|elif|while|for)\b(.*)$/.exec(text || '');
  if (!m) return null;
  const rest = m[2];
  let depth = 0, q = null, colon = -1;
  for (let i = 0; i < rest.length; i++) {
    const ch = rest[i];
    if (q) { if (ch === '\\') i++; else if (ch === q) q = null; continue; }
    if (ch === '"' || ch === "'") q = ch;
    else if ('([{'.indexOf(ch) >= 0) depth++;
    else if (')]}'.indexOf(ch) >= 0) depth--;
    else if (ch === '#') break;
    else if (ch === ':' && depth === 0) { if (rest[i + 1] === '=') { i++; continue; } colon = i; break; }
  }
  if (colon < 0) return null;
  return {kw: m[1], cond: rest.slice(0, colon).trim(), inline: !!rest.slice(colon + 1).replace(/#.*/, '').trim()};
}
function blockEnd(lines, p){
  const ind = lineIndent(lines[p - 1]);
  let end = p;
  for (let k = p + 1; k <= lines.length; k++) {
    const t = lines[k - 1];
    if (!t.trim() || /^\s*#/.test(t)) continue;
    if (lineIndent(t) <= ind) break;
    end = k;
  }
  return end;
}
/** P = the line that just ran, L = the line the run went to next. */
function flowNote(lines, P, L, state, fns){
  if (!(P > 0) || P > lines.length || P === L) return null;
  const t = lines[P - 1].trim(), code = s => '<code>' + esc(s.length > 46 ? s.slice(0, 44) + '…' : s) + '</code>';
  const h = headerOf(lines[P - 1]);
  if (!h) {
    if (/^return\b/.test(t)) return {cls: 'info', badge: '↩️ 交出', icon: '↩️', text: '执行了 <code>return</code>：交出结果，这一层做完了' + (L > 0 ? '，回到叫它的地方接着做' : '')};
    if (/^break\b/.test(t)) return {cls: 'info', badge: '⏹ 跳出', icon: '⏹', text: '<code>break</code>：马上跳出这个循环'};
    if (/^continue\b/.test(t)) return {cls: 'info', badge: '⏭ 下一圈', icon: '⏭', text: '<code>continue</code>：这一圈剩下的不做了，直接开始下一圈'};
    return null;
  }
  if (h.inline) return null;
  if ((fns || []).some(f => new RegExp('\\b' + f + '\\s*\\(').test(h.cond))) return null;   // it calls our own function: the next line may be inside that function
  const inside = L > P && L <= blockEnd(lines, P);
  if (h.kw === 'for') {
    if (!inside) return {cls: 'info', badge: '🔚 拿完了', icon: '🔚', text: '全部拿完了，' + code('for') + ' 循环结束'};
    const tm = /^\s*for\s+(.+?)\s+in\s/.exec(lines[P - 1]);
    const vars = tm ? tm[1].replace(/[()\[\]]/g, '').split(',').map(s => s.trim()).filter(s => s && s in state) : [];
    return {cls: 'ok', badge: '➡️ 下一个', icon: '➡️', vars: vars, text: '拿出下一个' + (vars.length ? '：' + vars.map(n => '<code>' + esc(n) + ' = ' + esc(itemLabel(state[n])) + '</code>').join('，') : '')};
  }
  if (h.kw === 'while') return inside
    ? {cls: 'ok', badge: '✅ 再转一圈', icon: '✅', text: code(h.cond) + ' 还成立，再转一圈'}
    : {cls: 'no', badge: '❌ 结束循环', icon: '❌', text: code(h.cond) + ' 不成立了，' + code('while') + ' 循环结束'};
  return inside
    ? {cls: 'ok', badge: '✅ 成立', icon: '✅', text: code(h.cond) + ' 成立，进去执行里面的代码'}
    : {cls: 'no', badge: '❌ 不成立', icon: '❌', text: code(h.cond) + ' 不成立，跳过里面的代码'};
}

/* ---------- 动起来 (FLIP): remember where every piece was, draw the new step, then slide pieces over from their old places ---------- */
const RMOTION = (() => { try { return window.matchMedia('(prefers-reduced-motion: reduce)'); } catch (e) { return {matches: false}; } })();
function animDur(rate){ return Math.max(140, Math.min(560, 700 / (rate || 1) * 0.55)); }
function flipBox(root){ const b = root.getBoundingClientRect(); return {x: b.left + root.clientLeft - root.scrollLeft, y: b.top + root.clientTop - root.scrollTop}; }
function flipSnap(root){
  const m = new Map();
  if (!root || RMOTION.matches) return m;
  const o = flipBox(root), els = root.querySelectorAll('[data-fk]'), keepHTML = els.length <= 600;
  els.forEach(el => {
    const k = el.dataset.fk;
    if (m.has(k)) return;
    const r = el.getBoundingClientRect(), par = el.parentElement && el.parentElement.closest('[data-fk]');
    const rec = {x: r.left - o.x, y: r.top - o.y, w: r.width, h: r.height, v: el.dataset.fv, n: el.dataset.fn, vis: r.width > 0 || r.height > 0,
                 pk: par && root.contains(par) ? par.dataset.fk : null, html: keepHTML && el.dataset.fx && !(el instanceof SVGElement) ? el.outerHTML : null, fx: el.dataset.fx};
    m.set(k, rec);
    if (el.dataset.fk2) m.set('§' + el.dataset.fk2, rec);
  });
  return m;
}
function flipPlay(root, before, dur){
  if (!root || !before || !before.size || RMOTION.matches || !root.animate) return;
  // read every position first, then start every animation: mixing the two makes the browser lay the page out again for each piece
  const o = flipBox(root), seen = new Set(), moved = new Map(), fresh = new Set(), acts = [];
  root.querySelectorAll('[data-fk]').forEach(el => {
    const k = el.dataset.fk;
    if (seen.has(k)) return;
    seen.add(k);
    const r = el.getBoundingClientRect();
    if (!r.width && !r.height) return;
    const x = r.left - o.x, y = r.top - o.y;
    const perm = el.dataset.fk2 && el.parentElement && el.parentElement.dataset.perm === '1';
    const was = perm ? before.get('§' + el.dataset.fk2) : before.get(k);
    const par = el.parentElement && el.parentElement.closest('[data-fk]');
    if (!was || !was.vis) {                                   // new: comes in (unless its box is new too)
      fresh.add(el);
      if (!(par && fresh.has(par)) && el.dataset.fe !== 'none') acts.push({el: el, enter: el.dataset.fe || 'pop'});
      return;
    }
    let dx = was.x - x, dy = was.y - y;
    moved.set(el, [dx, dy]);
    const pd = par && moved.get(par);                        // the box around it slides already: only add the difference
    if (pd) { dx -= pd[0]; dy -= pd[1]; }
    const zb = el.closest('[data-zoom]'), zf = zb ? Number(zb.dataset.zoom) || 1 : 1;   // a shrunk picture (vivid_fit.js)
    if (zf !== 1) { dx /= zf; dy /= zf; }
    const svg = el.ownerSVGElement;
    if (svg && (Math.abs(dx) > 0.5 || Math.abs(dy) > 0.5) && svg.viewBox && svg.viewBox.baseVal && svg.viewBox.baseVal.width) {
      const sc = svg.getBoundingClientRect().width / svg.viewBox.baseVal.width || 1;
      dx /= sc; dy /= sc;
    }
    const chg = !perm && was.v !== undefined && el.dataset.fv !== undefined && was.v !== el.dataset.fv;
    const a = Number(was.n), b = Number(el.dataset.fn);
    const delta = chg && was.n !== undefined && el.dataset.fn !== undefined && isFinite(a) && isFinite(b) && a !== b ? b - a : 0;
    if (Math.abs(dx) > 0.5 || Math.abs(dy) > 0.5 || chg) acts.push({el: el, dx: dx, dy: dy, chg: chg, delta: delta, x: x + r.width, y: y});
  });
  const ease = 'cubic-bezier(.22,.9,.3,1)';
  acts.forEach(a => {
    if (a.enter) { enterAnim(a.el, a.enter, dur); return; }
    if (Math.abs(a.dx) > 0.5 || Math.abs(a.dy) > 0.5) a.el.animate([{transform: 'translate(' + a.dx + 'px,' + a.dy + 'px)'}, {transform: 'none'}], {duration: dur, easing: ease});
    if (!a.chg) return;
    const t = a.el.querySelector('.fv');
    if (t) t.animate([{transform: 'scale(1.45)'}, {transform: 'scale(1)'}], {duration: Math.max(260, dur), easing: 'cubic-bezier(.3,1.6,.5,1)'});
    a.el.classList.add('fl-chg');
    if (a.delta) deltaTag(root, a.x, a.y, a.delta, dur);
  });
  const gone = new Set();
  before.forEach((w, k) => { if (k[0] !== '§' && !seen.has(k)) gone.add(k); });
  gone.forEach(k => {
    const w = before.get(k);
    if (!w.html || !w.vis || (w.pk && gone.has(w.pk))) return;       // its whole box left: that box floats away instead
    ghostOut(root, w, dur);
  });
}
/** the old picture is about to be thrown away: end its animations too, or they pile up in the browser */
function stopMotion(root){
  try { if (root && root.getAnimations) root.getAnimations({subtree: true}).forEach(a => a.cancel()); } catch (e) {}
}
function enterAnim(el, kind, dur){
  if (kind === 'write') { el.animate([{clipPath: 'inset(0 100% 0 0)', opacity: .4}, {clipPath: 'inset(0 0 0 0)', opacity: 1}], {duration: dur * 1.2, easing: 'ease-out'}); return; }
  const from = kind === 'drop' ? 'translateY(-22px)' : kind === 'slideL' ? 'translateX(30px)' : kind === 'fade' ? 'translateY(6px)' : 'scale(.3)';
  el.animate([{opacity: 0, transform: from}, {opacity: 1, transform: 'none'}], {duration: dur, easing: kind === 'pop' ? 'cubic-bezier(.3,1.5,.5,1)' : 'cubic-bezier(.22,.9,.3,1)'});
}
function ghostOut(root, w, dur){
  const holder = document.createElement('div');
  holder.innerHTML = w.html;
  const g = holder.firstElementChild;
  if (!g) return;
  g.removeAttribute('data-fk'); g.removeAttribute('data-fk2');
  g.querySelectorAll('[data-fk]').forEach(e => e.removeAttribute('data-fk'));
  g.classList.add('fl-ghost');
  g.setAttribute('aria-hidden', 'true');
  g.style.left = w.x + 'px'; g.style.top = w.y + 'px'; g.style.width = w.w + 'px'; g.style.height = w.h + 'px';
  root.appendChild(g);
  const to = w.fx === 'lift' ? 'translateY(-26px) scale(.9)' : w.fx === 'leaveL' ? 'translateX(-36px)' : 'scale(.7)';
  const an = g.animate([{opacity: 1, transform: 'none'}, {opacity: 0, transform: to}], {duration: dur, easing: 'ease-in', fill: 'forwards'});
  an.onfinish = () => g.remove();
  setTimeout(() => g.remove(), dur + 500);
}
function deltaTag(root, x, y, d, dur){
  const t = document.createElement('span');
  t.className = 'fl-delta ' + (d > 0 ? 'up' : 'down');
  t.setAttribute('aria-hidden', 'true');
  t.textContent = (d > 0 ? '+' : '−') + fmtNum(Math.abs(d));
  t.style.left = (x + 4) + 'px'; t.style.top = y + 'px';
  root.appendChild(t);
  const an = t.animate([{opacity: 0, transform: 'translateY(4px)'}, {opacity: 1, transform: 'translateY(-8px)', offset: .3}, {opacity: 0, transform: 'translateY(-24px)'}],
    {duration: Math.max(800, dur * 2), easing: 'ease-out', fill: 'forwards'});
  an.onfinish = () => t.remove();
  setTimeout(() => t.remove(), Math.max(800, dur * 2) + 500);
}
/** the ▶ in the code's left margin slides to the line that runs next */
function moveCursor(row, dur){
  const body = $('#codeBody');
  if (!body) return;
  let c = body.querySelector('.run-cur');
  if (!row) { if (c) c.remove(); return; }
  if (!c) { c = document.createElement('span'); c.className = 'run-cur'; c.setAttribute('aria-hidden', 'true'); c.textContent = '▶'; body.appendChild(c); }
  c.style.transitionDuration = Math.round(dur || 300) + 'ms';
  c.style.transform = 'translateY(' + Math.max(0, row.offsetTop + Math.min(row.offsetHeight, 30) / 2 - 8) + 'px)';
}
/** a little ✅ / ❌ on the if / while / for line that just ran */
function markFlow(root, row, flow){
  (root || document).querySelectorAll('.br-badge').forEach(e => e.remove());
  if (!row || !flow || !flow.badge) return;
  const at = row.querySelector('.xl-code') || row;
  at.insertAdjacentHTML('beforeend', '<span class="br-badge ' + flow.cls + '" aria-hidden="true">' + flow.badge + '</span>');
}
function confetti(box){
  if (!box || RMOTION.matches || !box.animate) return;
  const colors = ['var(--accent)', 'var(--got)', 'var(--fuzzy)', 'var(--forgot)', 'var(--key-line)', 'var(--tk-kw)'];
  for (let k = 0; k < 22; k++) {
    const s = document.createElement('i');
    s.className = 'cf';
    s.style.background = colors[k % colors.length];
    box.appendChild(s);
    const ang = k / 22 * Math.PI * 2 + Math.random() * .3, dist = 46 + Math.random() * 60;
    const an = s.animate([
      {transform: 'translate(0,0) rotate(0deg) scale(1)', opacity: 1},
      {transform: 'translate(' + (Math.cos(ang) * dist).toFixed(1) + 'px,' + (Math.sin(ang) * dist * .7 - 18).toFixed(1) + 'px) rotate(' + Math.round(Math.random() * 540) + 'deg) scale(.7)', opacity: 0}
    ], {duration: 900 + Math.random() * 500, easing: 'cubic-bezier(.15,.7,.3,1)', fill: 'forwards'});
    an.onfinish = () => s.remove();
  }
}

/** the lines under 刚刚发生了什么. prevState may also hold the last values of names from other layers (see animKeep),
    so a name that just came back unchanged says nothing, and one changed meanwhile is compared with what it was. */
function stepNotes(flow, changed, prevState, state, ctx, short, frame){
  // the flow line already names what the for loop handed out; keep a separate line only for a 👆 finger that moved
  const skip = new Set(flow && flow.vars ? flow.vars.filter(n => prevState[n] === undefined || !(ctx.pointed && ctx.pointed.has(n))) : []);
  const out = flow ? ['<span class="flow ' + flow.cls + '">' + flow.icon + ' ' + flow.text + '</span>'] : [];
  if (frame && frame.html) out.push('<span class="flow info">' + frame.html + '</span>');
  Object.keys(changed).filter(k => !skip.has(k)).forEach(k => {
    if (changed[k] && changed[k].__del) { if (!frame) out.push('👋 <b>' + esc(k) + '</b> 用完了' + (short ? '' : '，不再需要')); return; }
    if (prevState[k] !== undefined && sameVal(prevState[k], state[k])) return;
    out.push(describeChange(k, prevState[k], state[k], ctx));
  });
  return out;
}
/** comment lines and the lines of a """docstring""" are notes for people: the computer never runs them */
function noteLines(lines){
  const out = new Set();
  let inDoc = false;
  lines.forEach((ln, i) => {
    const t = ln.trim(), q = (t.match(/"""|'''/g) || []).length;
    if (inDoc || q || /^#/.test(t)) out.add(i + 1);
    if (q % 2) inDoc = !inDoc;
  });
  return out;
}
/* ---------- 函数的「层」: the recording only sees the function that is running right now, so when the code steps into
   a call (a helper, or recursion) the other layer's names vanish, and they come back when it returns. ---------- */
function defOf(lines, L){
  // walk up through the blocks that contain line L (each one less indented than the last); the first def met is its function.
  // A def that merely sits above, at the same level as one of those blocks, is a neighbour, not the container.
  let ind = lineIndent(lines[L - 1] || '');
  for (let k = L - 1; k >= 1; k--) {
    const t = lines[k - 1];
    if (!t.trim() || /^\s*#/.test(t)) continue;
    const i = lineIndent(t);
    if (i >= ind) continue;
    ind = i;
    const m = /^[ \t]*def\s+([A-Za-z_]\w*)/.exec(t);
    if (!m) continue;
    let end = k;
    while (end < lines.length && !/:\s*(#.*)?$/.test(lines[end - 1])) end++;       // a def header can span lines
    const notes = noteLines(lines);
    let body = end + 1;
    while (body <= lines.length && (!lines[body - 1].trim() || notes.has(body))) body++;
    return {name: m[1], line: k, body: body};
  }
  return null;
}
function frameNote(lines, P, L, dels, flow){
  if (!(L > 0)) return null;
  const d = defOf(lines, L);
  if (d && L === d.body && P !== d.line) {
    const from = P > 0 ? defOf(lines, P) : null, rec = !!from && from.line === d.line;
    return {kind: 'call', html: '📞 进入 <code>' + esc(d.name) + '</code>' + (rec ? '：请更小的自己帮忙（递归），开始新的一层' : '：开始新的一层') +
      (dels.length ? '，别的层的名字先放一边（变灰）' : '')};
  }
  if (dels.length) return {kind: 'back', html: flow && flow.badge === '↩️ 交出' ? '' : '↩️ 这一层做完了，回到叫它的地方接着做'};
  return null;
}
function keepOf(steps, upto){
  const keep = {};
  for (let k = 0; k <= upto && k < steps.length; k++) {
    const d = steps[k].d || {};
    for (const key in d) if (!(d[key] && d[key].__del)) keep[key] = d[key];
  }
  return keep;
}
/** a row for a name that belongs to another layer right now: greyed, same size, so nothing jumps */
function goneRow(n, v, keep, ctx){
  return '<div class="vr gone" data-fk="' + esc('row:' + n) + '" data-fe="fade" data-fx="fade" title="代码现在在别的一层函数里（比如递归的下一层），这个名字属于另一层，回去以后还能用">' +
    '<div class="vr-n">' + esc(n) + '<small>不在这一层</small></div><div class="vr-v">' + valueHTML(n, v, keep, null, ctx) + '</div></div>';
}

/** On wide screens the panel sticks to the top of the scrolling detail pane beside the code: give it that pane's whole
    height, so once it sticks, everything in it fits on screen (content taller than that scrolls inside and follows the change). */
function scrollerOf(el){ return el.closest('#detail') || null; }
function fitPanel(){
  const el = $('#anim');
  if (!el || el.hidden) return;
  if (getComputedStyle(el).position !== 'sticky') { el.style.maxHeight = ''; return; }
  const sc = scrollerOf(el), room = sc ? sc.clientHeight : window.innerHeight;
  el.style.maxHeight = Math.max(300, room - 16) + 'px';
}
/** When playing starts, bring the whole panel into view at once instead of leaving its lower part below the window. */
function panelIntoView(el){
  const sc = el && scrollerOf(el);
  if (!sc) return;
  const r = el.getBoundingClientRect(), s = sc.getBoundingClientRect();
  const h = Math.min(el.scrollHeight, el.clientHeight || el.scrollHeight);
  if (r.top < s.top + 4 || r.top + h <= s.bottom - 8) return;                    // already in full view
  sc.scrollBy({top: r.top - (s.top + 8), behavior: 'auto'});
}
if (typeof window !== 'undefined') window.addEventListener('resize', () => { const el = $('#anim'); if (el && !el.hidden) fitPanel(); });

/* ---------- compact pictures: numbers, True/False and short words sit side by side as small tiles ---------- */
function smallValue(name, v, ctx){
  const kind = vkind(name, v, ctx);
  if (kind === 'num' || kind === 'bool' || kind === 'none') return true;
  if (kind !== 'str') return false;
  const chars = [...v];
  if (chars.length > 18) return false;
  return !(chars.length && Object.keys(ptrsFor(name, chars.length, ctx, true)).length);   // a string read letter by letter is drawn as boxes
}
/** o = {names, state, keep, ctx, ctxKeep, hot, marks, ret}: all the name rows of one step */
function varsBlock(o){
  const hasRet = o.ret !== undefined && o.ret !== null && !(o.ret && o.ret.__t === 'ops');
  const tip = '代码现在在别的一层函数里（比如递归的下一层），这个名字属于另一层，回去以后还能用';
  const tile = n => {
    const gone = !(n in o.state), v = gone ? o.keep[n] : o.state[n], isAns = !gone && hasRet && sameVal(v, o.ret);
    return '<div class="vr sc' + (gone ? ' gone' : '') + (!gone && o.hot.has(n) ? ' hot' : '') + (isAns ? ' isans' : '') + '" data-fk="' + esc('row:' + n) + '" data-fe="fade" data-fx="fade"' + (gone ? ' title="' + tip + '"' : '') + '>' +
      '<span class="vr-n">' + esc(n) + '</span><span class="sc-eq">=</span><span class="vr-v">' + valueHTML(n, v, gone ? o.keep : o.state, null, gone ? o.ctxKeep : o.ctx) + '</span>' +
      (isAns ? '<span class="badge">答案</span>' : '') + '</div>';
  };
  const row = n => {
    if (!(n in o.state)) return goneRow(n, o.keep[n], o.keep, o.ctxKeep);
    const isAns = hasRet && sameVal(o.state[n], o.ret);
    return '<div class="vr' + (o.hot.has(n) ? ' hot' : '') + (isAns ? ' isans' : '') + '" data-fk="' + esc('row:' + n) + '" data-fe="fade" data-fx="fade">' +
      '<div class="vr-n">' + esc(n) + (isAns ? '<span class="badge">答案</span>' : '') + '</div>' +
      '<div class="vr-v">' + valueHTML(n, o.state[n], o.state, o.marks[n], o.ctx) + '</div></div>';
  };
  const part = list => {
    const small = list.filter(n => { const g = !(n in o.state); return smallValue(n, g ? o.keep[n] : o.state[n], g ? o.ctxKeep : o.ctx); });
    const big = list.filter(n => small.indexOf(n) < 0);
    return (small.length ? '<div class="scalars">' + small.map(tile).join('') + '</div>' : '') + big.map(row).join('');
  };
  const locals = o.names.filter(n => n.indexOf('self.') !== 0), selfs = o.names.filter(n => n.indexOf('self.') === 0);
  return part(locals) + (selfs.length ? '<div class="anim-note">self 这个盒子里记着的东西</div>' + part(selfs) : '');
}
/** the answer at the end, in one line */
function finalHTML(ret){
  return '<div class="anim-final pop"><span class="lbl">🎉 跑完啦 · 最终答案</span><code class="fin">' + esc(shortVal(ret)) + '</code></div>';
}
/** one line on top: what the example feeds in (cut short with … if long: the whole thing is in the tooltip) and what comes out */
function inputLine(tag, args, ret, fallback){
  const a = Object.keys(args || {}).map(k => k + '=' + shortVal(args[k])).join(', ');
  const r = ret !== undefined && ret !== null && !(ret && ret.__t === 'ops') ? shortVal(ret) : '';
  return '<div class="anim-h"><span class="tag">' + tag + '</span>' +
    (a ? '<span class="inp" title="' + esc(a) + '">输入 <code>' + esc(a) + '</code></span>' : '<span class="inp">' + fallback + '</span>') +
    (r ? '<span class="outp" title="' + esc(r) + '">返回 <span class="ret">' + esc(r) + '</span></span>' : '') + '</div>';
}
