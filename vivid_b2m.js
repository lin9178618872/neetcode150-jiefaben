/* ---------- 🔍 两份答案一行一行对着看：哪里一样、哪里改了、哪里新加、哪里拿掉 ----------
   Two tables on the 🧩 热身小题 card: 宝宝题 → 热身小题 (p.mini.b2m = {rows: [{b, m, why}]}, tiyi/b2m, checked by
   tiyi/verify_b2m.py) and 热身小题 → 原题 (p.mini.m2s = {rows: [{m, s, why}]}, tiyi/m2s, checked by tiyi/verify_m2s.py; the
   solution is the one 🪜 talks about, evoSol). The rows follow the newer code from top to bottom. A row is 一样 (one line each,
   the same words), 改了 (both sides, different), 新加 (only the newer side) or 拿掉 (only the older side); in a changed row the
   words that are not shared are marked on both sides. */
const B2M_KIND = {same: '一样', chg: '改了', new: '新加', gone: '拿掉'};
const CMP = {
  b2m: {a: 'b', b: 'm', aName: '宝宝题', bName: '热身小题', aHead: '🍼 宝宝题的答案', bHead: '🧩 热身小题的答案', btn: '🔍 和宝宝题比',
        data: p => p.mini && p.baby && p.mini.b2m, aSol: p => p.baby && {c: p.baby.code, l: 'py'}, bSol: p => p.mini && {c: p.mini.code, l: 'py'}},
  m2s: {a: 'm', b: 's', aName: '热身小题', bName: '原题', aHead: '🧩 热身小题的答案', bHead: '📘 原题的解法', btn: '🔍 和原题比',
        data: p => p.mini && p.mini.m2s, aSol: p => p.mini && {c: p.mini.code, l: 'py'}, bSol: p => evoSol(p)}
};
function b2mKind(r, al, bl, C){
  if (!r[C.b].length) return 'gone';
  if (!r[C.a].length) return 'new';
  return r[C.a].length === 1 && r[C.b].length === 1 && al[r[C.a][0] - 1].trim() === bl[r[C.b][0] - 1].trim() ? 'same' : 'chg';
}
/** the words of some lines (names, numbers, single signs), each with its line and where it starts */
function b2mToks(lines){
  const out = [];
  lines.forEach((s, k) => s.replace(/\w+|[^\w\s]/g, (t, i) => { out.push({t, i, k}); return t; }));
  return out;
}
/** the words of the old lines and of the new lines that are not shared (what stays is the longest common run of words):
    per line, the [from, to) places to mark — touching ones joined. null when hardly anything is shared (no use marking) */
function b2mDiff(olds, news){
  const A = b2mToks(olds), B = b2mToks(news), n = A.length, m = B.length;
  if (!n || !m || n * m > 60000) return null;
  const dp = Array.from({length: n + 1}, () => new Uint16Array(m + 1));
  for (let i = n - 1; i >= 0; i--) for (let j = m - 1; j >= 0; j--) dp[i][j] = A[i].t === B[j].t ? dp[i + 1][j + 1] + 1 : Math.max(dp[i + 1][j], dp[i][j + 1]);
  const keepA = new Set(), keepB = new Set();
  for (let i = 0, j = 0; i < n && j < m;) {
    if (A[i].t === B[j].t) { keepA.add(i); keepB.add(j); i++; j++; }
    else if (dp[i + 1][j] >= dp[i][j + 1]) i++;
    else j++;
  }
  if (keepB.size < m * 0.3) return null;
  const marks = (T, keep, lines) => lines.map((s, k) => {
    const r = [];
    T.forEach((x, i) => {
      if (x.k !== k || keep.has(i)) return;
      const last = r[r.length - 1];
      if (last && !s.slice(last[1], x.i).trim()) last[1] = x.i + x.t.length;
      else r.push([x.i, x.i + x.t.length]);
    });
    return r;
  });
  return {old: marks(A, keepA, olds), new: marks(B, keepB, news)};
}
/** a highlighted line with some places marked (the highlighter keeps the words, so the places still fit) */
function b2mMark(html, ranges){
  if (!ranges || !ranges.length || typeof document === 'undefined') return html;
  const t = document.createElement('template');
  t.innerHTML = html;
  const w = document.createTreeWalker(t.content, NodeFilter.SHOW_TEXT), nodes = [];
  for (let x = w.nextNode(); x; x = w.nextNode()) nodes.push(x);
  let off = 0;
  nodes.forEach(node => {
    const s = node.nodeValue, a0 = off, a1 = off + s.length;
    off = a1;
    const cut = ranges.filter(([x, y]) => y > a0 && x < a1);
    if (!cut.length) return;
    const frag = document.createDocumentFragment();
    let at = a0;
    cut.forEach(([x, y]) => {
      x = Math.max(x, a0); y = Math.min(y, a1);
      if (x > at) frag.appendChild(document.createTextNode(s.slice(at - a0, x - a0)));
      const mk = document.createElement('mark');
      mk.className = 'b2m-d';
      mk.textContent = s.slice(x - a0, y - a0);
      frag.appendChild(mk);
      at = y;
    });
    if (at < a1) frag.appendChild(document.createTextNode(s.slice(at - a0)));
    node.parentNode.replaceChild(frag, node);
  });
  return t.innerHTML;
}
/** the lines of one side; the indent is drawn as room on the left — half a space per space, so a solution's lines inside
    `class Solution` keep their shape but not 12 spaces of a narrow column — and a long line that wraps goes on under its own
    start instead of breaking right after the spaces (an arrow -> is never broken in two) */
function b2mLines(lines, nums, none, marks, lang){
  if (!nums.length) return '<div class="b2m-none">' + none + '</div>';
  return nums.map((n, k) => {
    const s = lines[n - 1].trimEnd(), ind = s.length - s.trimStart().length, r = marks && marks[k];      // (some solutions end their lines with \r)
    return '<div class="b2m-ln"><span class="n">' + n + '</span><code' + (ind ? ' data-ind="' + ind + '" style="padding-left:' + ind / 2 + 'ch"' : '') + '>' +
      b2mMark(hlLine(s.slice(ind), lang).replace(/-&gt;/g, '<span class="b2m-nw">-&gt;</span>'), r && r.map(([a, b]) => [a - ind, b - ind])) + '</code></div>';
  }).join('');
}
/** one table: its rows with their kind, and how many lines of each kind (改了 / 新加 count the newer side's lines) */
function b2mRows(p, kind){
  const C = CMP[kind], d = p && C.data(p), A = d && C.aSol(p), B = d && C.bSol(p);
  if (!d || !A || !B) return null;
  const al = A.c.split('\n'), bl = B.c.split('\n');
  const rows = d.rows.map(r => Object.assign({}, r, {k: b2mKind(r, al, bl, C)}));
  const count = {same: 0, chg: 0, new: 0, gone: 0};
  rows.forEach(r => { count[r.k] += r.k === 'gone' ? r[C.a].length : r[C.b].length; });
  return {C, rows, count, al, bl, A, B};
}
function b2mSum(c){
  return '一样的 ' + c.same + ' 行，改了 ' + c.chg + ' 行，新加 ' + c.new + ' 行' + (c.gone ? '，拿掉 ' + c.gone + ' 行' : '');
}
function b2mSay(k, label){
  return speechOK() ? '<button type="button" class="say say-ln" data-say="mini-b2m" data-k="' + k + '" aria-pressed="false" aria-label="' + esc(label) +
    '" title="' + esc(label) + '，再点一下停止">🔊</button>' : '';
}
/** 热身小题 → 原题: which 🪜 step each line of the solution belongs to (起 = the 起点, the lines the 热身小题 already does) */
function b2mSteps(p){
  const e = p.mini && p.mini.evo, own = {};
  if (!e) return own;
  (e.base || []).forEach(n => { own[n] = {k: 0, t: '起点：热身小题已经会的'}; });
  e.steps.forEach((st, k) => st.lines.forEach(n => { own[n] = {k: k + 1, t: '第 ' + (k + 1) + ' 步：' + plainText(st.title)}; }));
  return own;
}
function b2mHTML(p, kind){
  const R = b2mRows(p, kind || 'b2m');
  if (!R) return '';
  const {C, rows, count, al, bl, A, B} = R, m2s = C === CMP.m2s, own = m2s ? b2mSteps(p) : {};
  const tag = k => '<span class="b2m-tag ' + k + '">' + B2M_KIND[k] + '</span>';
  const body = rows.map((r, i) => {
    let ma = null, mb = null;
    if (r.k === 'chg') {
      const d = b2mDiff(r[C.a].map(n => al[n - 1]), r[C.b].map(n => bl[n - 1]));
      if (d) { ma = d.old; mb = d.new; }
    }
    const st = r[C.b].length && own[r[C.b][0]];
    return '<div class="b2m-row ' + r.k + '" data-r="' + i + '">' +
      '<div class="b2m-c a" data-who="' + C.aHead.split('的')[0] + '">' + b2mLines(al, r[C.a], '（' + C.aName + '里没有）', ma, A.l) + '</div>' +
      '<div class="b2m-c b" data-who="' + C.bHead.split('的')[0] + '">' + b2mLines(bl, r[C.b], '（' + C.bName + '不要了）', mb, B.l) + '</div>' +
      '<div class="b2m-x">' + tag(r.k) + (st ? '<span class="evo-b b' + st.k + ' b2m-st" title="🪜 ' + esc(st.t) + '" aria-label="🪜 ' + esc(st.t) + '">' + (st.k ? st.k : '起') + '</span>' : '') +
        (r.why ? '<span class="b2m-t" data-e="' + i + '">' + fmtEx(r.why) + '</span>' + b2mSay(i, '朗读这一处变化') : '') + '</div>' +
    '</div>';
  }).join('');
  const which = m2s ? '原题的解法（下面「我的解法」里 ' + esc(evoSolName(p, B)) + ' 那一份）' : C.bName + '的答案';
  return '<div class="mini-b2m" data-cmp="' + (m2s ? 'm2s' : 'b2m') + '" hidden>' +
    '<div class="evo-h"><h4>🔍 从' + C.aName + '到' + C.bName + '，代码变了什么</h4>' +
      (speechOK() ? '<button type="button" class="say" data-say="mini-b2m" data-k="all" aria-pressed="false" aria-label="朗读全部变化" title="从上到下读一遍，再点一下停止">🔊 朗读全部</button>' : '') + '</div>' +
    '<p class="b2m-sum"><span class="b2m-t" data-e="sum">左边是' + C.aName + '的答案，中间是' + which + '，一行一行对着看：' + tag('same') + ' ' + count.same + ' 行 · ' + tag('chg') + ' ' + count.chg + ' 行 · ' +
      tag('new') + ' ' + count.new + ' 行' + (count.gone ? ' · ' + tag('gone') + ' ' + count.gone + ' 行' : '') + '。改了的行里，<mark class="b2m-d">涂了底色</mark>的字就是变了的地方。' +
      (m2s && p.mini.evo ? '标签后面的小圆圈，是这一行在「🪜 怎么变成原题」里属于哪一步（<span class="evo-b b0 b2m-st">起</span>是热身小题本来就会的）。' : '') + '</span></p>' +
    '<div class="b2m-tab"><div class="b2m-row hd"><div>' + C.aHead + '</div><div>' + C.bHead + '</div><div>怎么变的</div></div>' + body + '</div>' +
  '</div>';
}
/** what 🔊 reads: every change from top to bottom, or one of them; the highlighter follows the voice */
function b2mParts(btn){
  const p = curP(), box = btn.closest('.mini-b2m'), R = box && b2mRows(p, box.dataset.cmp);
  if (!R) return [];
  const C = R.C, span = ns => ns.length > 1 ? ns[0] + ' 到 ' + ns[ns.length - 1] : '' + ns[0];
  const one = i => {
    const r = R.rows[i], el = box.querySelector('.b2m-t[data-e="' + i + '"]');
    return r && r.why && el ? [{el, text: (r[C.b].length ? C.bName + '第 ' + span(r[C.b]) + ' 行' : C.aName + '第 ' + span(r[C.a]) + ' 行') + '，' + B2M_KIND[r.k] + '：' + r.why, sweep: true}] : [];
  };
  if (btn.dataset.k === 'all')
    return [{el: box.querySelector('.b2m-t[data-e="sum"]'), text: '从' + C.aName + '到' + C.bName + '：' + b2mSum(R.count) + '。', sweep: true}].concat(...R.rows.map((r, i) => one(i)));
  return one(+btn.dataset.k);
}
if (typeof document !== 'undefined') document.addEventListener('click', e => {
  const b = e.target.closest && e.target.closest('.mini-b[data-mini="b2m"], .mini-b[data-mini="m2s"]');
  if (!b) return;
  const kind = b.dataset.mini, box = b.closest('.mini'), part = box && box.querySelector('.mini-b2m[data-cmp="' + kind + '"]');
  if (!part) return;
  part.hidden = !part.hidden;
  b.setAttribute('aria-expanded', String(!part.hidden));
  b.textContent = part.hidden ? CMP[kind].btn : '🙈 收起对比';
});
