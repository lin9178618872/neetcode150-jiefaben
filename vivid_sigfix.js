/* ---------- the right first line in the answer box (v80: the user's 🔀 变式 box could not run — it started with 「我的解法」,
   whose method still has the original's name (hasDuplicate) while the variant calls hasNearbyDuplicate(nums, k); 1434 of
   the 1995 variant cards were like that). A variant's box now starts with the solution whose signature lines — the class
   the variant tests, the method it calls (renamed, or with other parameters) — are already the variant's own, as LeetCode's
   editor starts with them; a box left exactly as it started gets the new start. When ▶ 运行我的代码 still finds no such
   function or other parameters, it shows the line the card needs and offers ✏️ 帮我改好这一行，再运行. ---------- */
/** the parameter names of a one-line def (without self; *args → args), or null when the ( does not close on that line */
function pySigParams(line){
  const a = line.indexOf('(');
  if (a < 0) return null;
  const parts = [];
  let depth = 0, cur = '', q = '';
  for (let i = a + 1; i < line.length; i++) {
    const ch = line[i];
    if (q) { if (ch === q) q = ''; cur += ch; continue; }
    if (ch === '"' || ch === "'") { q = ch; cur += ch; continue; }
    if (ch === ')' && depth === 0) {
      parts.push(cur);
      return parts.map(x => x.split(/[:=]/)[0].replace(/^\s*\*+/, '').trim()).filter(x => x && x !== 'self' && x !== '/');
    }
    if ('([{'.includes(ch)) depth++;
    else if (')]}'.includes(ch)) depth--;
    if (ch === ',' && depth === 0) { parts.push(cur); cur = ''; } else cur += ch;
  }
  return null;
}
/** the classes of some Python code and their methods: [{name, i, ind, methods: [{name, i, ind, params}]}] (i = line index) */
function pyClasses(code){
  const out = [];
  let cur = null, mInd = -1;
  String(code).split('\n').forEach((l, i) => {
    const c = l.match(/^(\s*)class\s+(\w+)/);
    if (c) { cur = {name: c[2], i: i, ind: c[1].length, methods: []}; mInd = -1; out.push(cur); return; }
    const d = l.match(/^(\s*)def\s+(\w+)\s*\(/);
    if (!d) return;
    if (!cur || d[1].length <= cur.ind) { cur = null; return; }
    if (mInd < 0) mInd = d[1].length;
    if (d[1].length === mInd) cur.methods.push({name: d[2], i: i, ind: mInd, params: pySigParams(l)});
  });
  return out;
}
/** code with the variant m's signature lines: its class (a design problem's, or Solution), every method it has under the
    same name but with other parameters, the method it calls renamed when the code has it under another name — and the
    methods the runner will call that the code does not have (the one it calls; a design problem's operations and its
    __init__) added empty (the variant's def line + pass) where the variant has them →
    {code, lines: the line numbers that changed, added: [{line, name}]} */
function varySign(code, m){
  const lines = String(code).split('\n'), want = String(m.code || '').split('\n'), changed = [], added = [];
  const A = pyClasses(code), B = pyClasses(m.code);
  const done = () => ({code: lines.join('\n'), lines: changed.sort((x, y) => x - y), added: added.sort((x, y) => x.line - y.line)});
  const put = (a, b, def) => {
    if (def && (a.params === null || b.params === null)) return;            // written over several lines: leave it
    const line = ' '.repeat(a.ind) + want[b.i].trim();
    if (lines[a.i] !== line) { lines[a.i] = line; changed.push(a.i + 1); }
  };
  const bMain = B.find(c => c.name === m.fn) || B.find(c => c.name === 'Solution');
  if (!bMain) return done();
  const otherA = A.filter(c => !B.some(x => x.name === c.name));
  const aMain = A.find(c => c.name === bMain.name) || (otherA.length === 1 ? otherA[0] : null);
  if (!aMain) return done();
  if (aMain.name !== bMain.name) put(aMain, bMain, false);
  const am = aMain.methods, bm = bMain.methods;
  bm.forEach(b => { const a = am.find(x => x.name === b.name); if (a && a.params && b.params && a.params.join() !== b.params.join()) put(a, b, true); });
  const ua = am.filter(a => !bm.some(b => b.name === a.name)), ub = bm.filter(b => !am.some(a => a.name === b.name));
  const tb = ub.find(b => b.name === m.fn) || (ub.length === 1 ? ub[0] : null);
  const ta = ua.length === 1 ? ua[0] : tb && tb.name === m.fn && ua.length ? ua[0] : null;
  if (ta && tb && ta.params !== null && tb.params !== null) {
    put(ta, tb, true);
    if (ta.name !== tb.name) {                             // its calls to itself (recursion) get the new name too
      const re = new RegExp('\\bself\\.' + ta.name + '\\b', 'g');
      lines.forEach((l, i) => { if (i !== ta.i && re.test(l)) { lines[i] = l.replace(re, 'self.' + tb.name); if (!changed.includes(i + 1)) changed.push(i + 1); } re.lastIndex = 0; });
    }
  }
  // what the runner calls and the code still lacks: put its first line where the variant has it, empty
  const ops = new Set();
  (m.tests || []).forEach(t => (t.ops || []).forEach(o => ops.add(o)));
  const design = bMain.name === m.fn;
  const need = bm.filter(b => b.params !== null && (design ? (b.name === '__init__' ? b.params.length > 0 : ops.has(b.name)) : b.name === m.fn)).map(f => [bMain, f]);
  B.forEach(bc => {
    if (bc === bMain || !A.some(c => c.name === bc.name)) return;
    bc.methods.forEach(f => { if (f.params !== null && !f.name.startsWith('_')) need.push([bc, f]); });
  });
  need.forEach(([bc, f]) => {
    const bm = bc.methods, cls = pyClasses(lines.join('\n')).find(c => c.name === bc.name);
    if (!cls || cls.methods.some(a => a.name === f.name)) return;
    const k = bm.indexOf(f), ind = cls.methods.length ? cls.methods[0].ind : cls.ind + 4, sp = ' '.repeat(ind);
    const def = [sp + want[f.i].trim(), sp + '    pass  # 这道题要新加的方法：在这里写'];
    const before = bm.slice(k + 1).map(b => cls.methods.find(a => a.name === b.name)).find(Boolean);
    let at, ins;
    if (before) {                                          // before the method that follows it in the variant
      at = before.i;
      while (at > 0 && /^\s*@/.test(lines[at - 1])) at--;
      ins = def.concat(['']);
    } else {                                               // at the end of the class
      at = cls.i + 1;
      for (let i = cls.i + 1; i < lines.length; i++) {
        if (lines[i].trim() && (lines[i].length - lines[i].trimStart().length) <= cls.ind) break;
        if (lines[i].trim()) at = i + 1;
      }
      ins = [''].concat(def);
    }
    lines.splice(at, 0, ...ins);
    for (let j = 0; j < changed.length; j++) if (changed[j] > at) changed[j] += ins.length;
    added.forEach(x => { if (x.line > at) x.line += ins.length; });
    added.push({line: at + ins.indexOf(def[0]) + 1, name: f.name});
  });
  return done();
}
/** what a variant's box started with before v80 (the solution as it is): a box still exactly like it gets the new start */
function varyOldStub(p){
  const s = varySol(p);
  return s && s.l === 'py' ? s.c.replace(/\s+$/, '') + '\n' : null;
}
/** the answer box starts with the solution itself (a Python one) with the variant's signature lines, else the variant's first lines */
function varyStub(p, m){
  const s = varySol(p);
  return s && s.l === 'py' ? varySign(s.c.replace(/\s+$/, ''), m).code + '\n' : m.code.split('\n').slice(0, 2).join('\n') + '\n        ';
}
/** the note under a variant's box: which lines already say what the variant needs */
function varyNote(p, m, fresh){
  const s = varySol(p), r = fresh && s && s.l === 'py' ? varySign(s.c.replace(/\s+$/, ''), m) : {lines: [], added: []};
  const bits = (r.lines.length ? ['第 ' + r.lines.join('、') + ' 行已经换成这道题要的' + (pyClasses(m.code).some(c => c.name === m.fn) ? '类名和方法' : '函数名和参数')] : [])
    .concat(r.added.length ? ['第 ' + r.added.map(x => x.line).join('、') + ' 行起是这道题要新加的 ' + r.added.map(x => x.name).join('、') + '，里面先空着'] : []);
  return '框里先放好了「我的解法」' + (bits.length ? '（' + bits.join('；') + '）' : '') + '，在它上面改一改；';
}
/** the parameters the card's own answer takes: names (变式, called by name) or the list (热身, called in order); null: not checked */
function pyWantParams(m, vary){
  if (!vary) return Array.isArray(m.args) ? m.args : null;
  const s = pyClasses(m.code).find(c => c.name === 'Solution'), f = s && s.methods.find(x => x.name === m.fn);
  return f && f.params ? f.params : null;
}
/** the line the card needs: a design problem's class line, the variant's def line, or the 热身 / 宝宝题 def line */
function pyWantLine(m, lv){
  if (!MINI_LV[lv].vary) return miniHead(m).typed;
  const B = pyClasses(m.code), want = String(m.code || '').split('\n'), d = B.find(c => c.name === m.fn);
  if (d) return want[d.i].trim();
  const s = B.find(c => c.name === 'Solution'), f = s && s.methods.find(x => x.name === m.fn);
  return f ? want[f.i].trim() : '';
}
/** the box's code with that line put right, or null when it cannot tell which line to change */
function pyFixed(m, lv, code){
  if (MINI_LV[lv].vary) { const r = varySign(code, m); return r.lines.length || r.added.length ? r.code : null; }
  const want = pyWantLine(m, lv), lines = String(code).split('\n');
  const tops = lines.map((l, i) => [l.match(/^def\s+(\w+)\s*\(/), i]).filter(x => x[0]);
  const t = tops.find(x => x[0][1] === m.fn) || (tops.length === 1 ? tops[0] : null);
  if (!t || !want || lines[t[1]] === want || (lines[t[1]].match(/\(/g) || []).length !== (lines[t[1]].match(/\)/g) || []).length) return null;
  lines[t[1]] = want;
  return lines.join('\n');
}
/** ▶ 运行我的代码 found no function / class the card calls, or it takes other parameters */
function pySigHTML(m, lv, fail, code){
  const want = pyWantLine(m, lv), vary = MINI_LV[lv].vary, design = vary && pyClasses(m.code).some(c => c.name === m.fn);
  const what = design ? '类' : '函数', have = (fail.have || []).filter(h => !(h.cls && h.name === 'Solution' && !design));
  const sig = h => esc(h.name + (h.cls ? '' : '(' + (h.params || []).join(', ') + ')'));
  const fixable = pyFixed(m, lv, code) !== null;
  let body;
  if (fail.type === 'Params') {
    body = '<p>你第 ' + (fail.line || '?') + ' 行的 <code>' + esc(m.fn) + '</code> 接的参数是 <code>' + esc((fail.got || []).join(', ') || '（没有）') + '</code>，' +
      '题目会给它 <code>' + esc((fail.want || []).join(', ')) + '</code>' + (vary ? '' : '（一共 ' + (fail.want || []).length + ' 个）') + '。</p>';
  } else {
    body = have.length ? '<p>框里只有：' + have.map(h => '<code>' + sig(h) + '</code>' + (h.line ? '（第 ' + h.line + ' 行）' : '')).join('、') + '。</p>'
      : '<p>框里还没有' + (design ? '这个类' : '任何函数') + '。</p>';
  }
  return '<div class="pr-head bad">代码跑不起来：' + (fail.type === 'Params' ? '参数对不上' : '找不到题目要的' + what) + '</div>' +
    '<div class="pr-sig"><span>这道题要的是这一行：</span><pre class="pr-ln">' + hlLine(want, 'py') + '</pre></div>' + body +
    '<p class="pr-tip">' + (vary ? '变式的' + what + '名和参数和原题不一样：先把那一行换成上面这一行，再照新的条件改下面的代码。'
      : what + '名和参数要和题目给的一模一样，运行器才找得到它。') + '</p>' +
    (fixable ? '<div><button type="button" class="btn primary pr-fix">✏️ 帮我改好这一行，再运行</button></div>' : '');
}
/** the parameters of the original's method the variant's box started from (the one class Solution calls) */
function varyOrigParams(p, m){
  const s = varySol(p);
  if (!s || s.l !== 'py') return [];
  const sol = pyClasses(s.c).find(c => c.name === 'Solution');
  if (!sol || !sol.methods.length) return [];
  const bs = pyClasses(m.code).find(c => c.name === 'Solution'), bn = new Set(bs ? bs.methods.map(x => x.name) : []);
  const f = sol.methods.find(x => x.name === m.fn) || sol.methods.find(x => !bn.has(x.name)) || sol.methods[0];
  return f.params || [];
}
/** a NameError in a variant's box on a parameter of the original that the variant no longer gives: say so */
function pyNameHint(m, lv, e){
  if (!lv || !MINI_LV[lv].vary || !e || e.type !== 'NameError') return '';
  const nm = (String(e.msg).match(/name '(\w+)'/) || [])[1], p = curP(), now = pyWantParams(m, true) || [];
  if (!nm || !p || !now.length || now.includes(nm) || !varyOrigParams(p, m).includes(nm)) return '';
  return '<p class="pr-hint2"><b>小提示：</b><code>' + esc(nm) + '</code> 是原题给的参数，这道题不再给它了——这道题给的是 <code>' + esc(now.join(', ')) + '</code>。' +
    (e.line ? '第 ' + e.line + ' 行还在用 ' + esc(nm) + '，' : '') + '照上面「改成」说的新条件，换成用这道题给的东西。</p>';
}
if (typeof document !== 'undefined') document.addEventListener('click', e => {
  const b = e.target.closest && e.target.closest('.pr-fix');
  if (!b) return;
  const sec = b.closest('.mini'), p = curP(), m = sec && miniOf(p, sec), pad = sec && sec.querySelector('.mini-pad');
  if (!m || !pad) return;
  const fixed = pyFixed(m, miniLvOf(sec), pad.value);
  if (fixed === null) return;
  pad.value = fixed;
  pad.dispatchEvent(new Event('input', {bubbles: true}));
  const run = sec.querySelector('.mini-run-b');
  if (run) pyRunCard(run);
});
