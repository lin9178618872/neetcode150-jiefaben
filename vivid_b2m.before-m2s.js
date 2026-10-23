/* ---------- 🔍 从宝宝题到热身小题：两份答案一行一行对着看，哪里一样、哪里改了、哪里新加、哪里拿掉 ----------
   Data: p.mini.b2m = {rows: [{b: [宝宝题答案的行号], m: [热身小题答案的行号], why}]} (tiyi/b2m/<id>.json, checked by
   tiyi/verify_b2m.py). The rows follow the 热身小题 answer from top to bottom. A row is 一样 (one line each, the same words),
   改了 (both sides, different), 新加 (only the 热身小题 side) or 拿掉 (only the 宝宝题 side); in a changed row the words that
   are not shared are marked on both sides. */
const B2M_KIND = {same: '一样', chg: '改了', new: '新加', gone: '拿掉'};
function b2mKind(r, bl, ml){
  if (!r.m.length) return 'gone';
  if (!r.b.length) return 'new';
  return r.b.length === 1 && r.m.length === 1 && bl[r.b[0] - 1].trim() === ml[r.m[0] - 1].trim() ? 'same' : 'chg';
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
/** the lines of one side; the indent is drawn as room on the left (1ch = one space of the code font), so a long line that
    wraps goes on under its own start instead of breaking right after the spaces */
function b2mLines(lines, nums, side, marks){
  if (!nums.length) return '<div class="b2m-none">' + (side === 'b' ? '（宝宝题里没有）' : '（热身小题不要了）') + '</div>';
  return nums.map((n, k) => {
    const s = lines[n - 1], ind = s.length - s.trimStart().length, r = marks && marks[k];
    return '<div class="b2m-ln"><span class="n">' + n + '</span><code' + (ind ? ' style="padding-left:' + ind + 'ch"' : '') + '>' +
      b2mMark(hlLine(s.slice(ind), 'py'), r && r.map(([a, b]) => [a - ind, b - ind])) + '</code></div>';
  }).join('');
}
/** the rows with their kind, and how many lines of each kind */
function b2mRows(p){
  const m = p && p.mini, d = m && m.b2m, b = p && p.baby;
  if (!d || !b) return null;
  const bl = b.code.split('\n'), ml = m.code.split('\n');
  const rows = d.rows.map(r => Object.assign({}, r, {k: b2mKind(r, bl, ml)}));
  const count = {same: 0, chg: 0, new: 0, gone: 0};
  rows.forEach(r => { count[r.k] += r.k === 'gone' ? r.b.length : r.m.length; });
  return {rows, count, bl, ml};
}
function b2mSum(c){
  return '一样的 ' + c.same + ' 行，改了 ' + c.chg + ' 行，新加 ' + c.new + ' 行' + (c.gone ? '，拿掉 ' + c.gone + ' 行' : '');
}
function b2mSay(k, label){
  return speechOK() ? '<button type="button" class="say say-ln" data-say="mini-b2m" data-k="' + k + '" aria-pressed="false" aria-label="' + esc(label) +
    '" title="' + esc(label) + '，再点一下停止">🔊</button>' : '';
}
function b2mHTML(p){
  const R = b2mRows(p);
  if (!R) return '';
  const {rows, count, bl, ml} = R;
  const tag = k => '<span class="b2m-tag ' + k + '">' + B2M_KIND[k] + '</span>';
  const body = rows.map((r, i) => {
    let mb = null, mm = null;
    if (r.k === 'chg') {
      const d = b2mDiff(r.b.map(n => bl[n - 1]), r.m.map(n => ml[n - 1]));
      if (d) { mb = d.old; mm = d.new; }
    }
    return '<div class="b2m-row ' + r.k + '" data-r="' + i + '">' +
      '<div class="b2m-c b" data-who="🍼 宝宝题">' + b2mLines(bl, r.b, 'b', mb) + '</div>' +
      '<div class="b2m-c m" data-who="🧩 热身小题">' + b2mLines(ml, r.m, 'm', mm) + '</div>' +
      '<div class="b2m-x">' + tag(r.k) + (r.why ? '<span class="b2m-t" data-e="' + i + '">' + fmtEx(r.why) + '</span>' + b2mSay(i, '朗读这一处变化') : '') + '</div>' +
    '</div>';
  }).join('');
  return '<div class="mini-b2m" hidden>' +
    '<div class="evo-h"><h4>🔍 从宝宝题到热身小题，代码变了什么</h4>' +
      (speechOK() ? '<button type="button" class="say" data-say="mini-b2m" data-k="all" aria-pressed="false" aria-label="朗读全部变化" title="从上到下读一遍，再点一下停止">🔊 朗读全部</button>' : '') + '</div>' +
    '<p class="b2m-sum"><span class="b2m-t" data-e="sum">左边是宝宝题的答案，中间是热身小题的答案，一行一行对着看：' + tag('same') + ' ' + count.same + ' 行 · ' + tag('chg') + ' ' + count.chg + ' 行 · ' +
      tag('new') + ' ' + count.new + ' 行' + (count.gone ? ' · ' + tag('gone') + ' ' + count.gone + ' 行' : '') + '。改了的行里，<mark class="b2m-d">涂了底色</mark>的字就是变了的地方。</span></p>' +
    '<div class="b2m-tab"><div class="b2m-row hd"><div>🍼 宝宝题的答案</div><div>🧩 热身小题的答案</div><div>怎么变的</div></div>' + body + '</div>' +
  '</div>';
}
/** what 🔊 reads: every change from top to bottom, or one of them; the highlighter follows the voice */
function b2mParts(btn){
  const p = curP(), R = b2mRows(p), box = btn.closest('.mini-b2m');
  if (!R || !box) return [];
  const span = ns => ns.length > 1 ? ns[0] + ' 到 ' + ns[ns.length - 1] : '' + ns[0];
  const one = i => {
    const r = R.rows[i], el = box.querySelector('.b2m-t[data-e="' + i + '"]');
    return r && r.why && el ? [{el, text: (r.m.length ? '热身小题第 ' + span(r.m) + ' 行' : '宝宝题第 ' + span(r.b) + ' 行') + '，' + B2M_KIND[r.k] + '：' + r.why, sweep: true}] : [];
  };
  if (btn.dataset.k === 'all')
    return [{el: box.querySelector('.b2m-t[data-e="sum"]'), text: '从宝宝题到热身小题：' + b2mSum(R.count) + '。', sweep: true}].concat(...R.rows.map((r, i) => one(i)));
  return one(+btn.dataset.k);
}
if (typeof document !== 'undefined') document.addEventListener('click', e => {
  const b = e.target.closest && e.target.closest('.mini-b[data-mini="b2m"]');
  if (!b) return;
  const box = b.closest('.mini'), part = box && box.querySelector('.mini-b2m');
  if (!part) return;
  part.hidden = !part.hidden;
  b.setAttribute('aria-expanded', String(!part.hidden));
  b.textContent = part.hidden ? '🔍 和宝宝题比' : '🙈 收起对比';
});
