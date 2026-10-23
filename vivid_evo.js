/* ---------- 🪜 从热身小题到原题：热身小题的答案一步一步长成原题的完整解法 ----------
   Data: p.mini.evo = {start, base: [lines], steps: [{title, why, how, lines}], end} (tiyi/evo/<id>.json). The line numbers
   are lines of the solution the warm-up was made from: build.rb marks it with s.m (the one with a recording, else the first
   Python one). Every line of that solution belongs to the start or to exactly one step (tiyi/verify_evo.py). */
function evoSol(p){ return (p.sols || []).find(s => s.m) || null; }
/** the name of that solution on the tabs below (「PY 最新」「PY 第 3 版」「参考解法」) */
function evoSolName(p, s){
  const sols = solsFor(p), i = sols.indexOf(s), lang = s.l === 'py' ? 'PY' : 'JAVA';
  if (p.src !== 'nc') return lang + ' 参考解法';
  return i < 0 ? lang + ' 解法' : lang + ' ' + (i === 0 ? '最新' : '第 ' + (sols.length - i) + ' 版');
}
/** some lines of the solution, as they are in it (line numbers kept, indented as little as possible), each with its 小学生
    explanation beside it (the page's own line explanations, s.ex); ⋯ where lines are skipped. With owner: the whole solution,
    compact, each line marked with the step it came from (its explanation shows when you point at it) */
function evoCode(lines, nums, lang, ex, owner){
  const ns = [...new Set(nums)].filter(n => n >= 1 && n <= lines.length).sort((a, b) => a - b);
  if (!ns.length) return '';
  const ind = owner ? 0 : Math.min(...ns.map(n => lines[n - 1].match(/^\s*/)[0].length));
  let out = '', prev = 0;
  ns.forEach(n => {
    if (prev && n > prev + 1 && lines.slice(prev, n - 1).some(x => x.trim())) out += owner
      ? '<div class="evo-ln gap"><span class="n"></span><code>⋯</code></div>' : '<div class="evo-row gap"><span class="n"></span><code>⋯</code></div>';
    const t = lines[n - 1], x = (ex && ex[n - 1]) || '';
    if (owner) {
      const who = owner[n];
      out += '<div class="evo-ln' + (!t.trim() ? ' blank' : '') + (who === undefined && t.trim() ? ' dim' : '') + '"' + (x ? ' title="' + esc(plainText(x)) + '"' : '') + '>' +
        '<span class="evo-b' + (who === undefined ? ' none' : ' b' + who) + '" aria-hidden="true">' + (who === undefined ? '' : who === 0 ? '起' : who) + '</span>' +
        '<span class="n">' + n + '</span><code>' + hlLine(t, lang) + '</code></div>';
    } else {
      out += '<div class="evo-row" data-sl="' + n + '"><span class="n">' + n + '</span><pre class="evo-c"><code>' + hlLine(t.slice(ind), lang) + '</code></pre>' +
        '<div class="evo-x">' + (x ? '<span class="ex-text">' + fmtEx(x) + '</span>' + evoSayLine(n) : '') + '</div></div>';
    }
    prev = n;
  });
  return '<div class="evo-code' + (owner ? ' full' : '') + '">' + out + '</div>';
}
function evoSayLine(n){
  return speechOK() ? '<button type="button" class="say say-ln" data-say="mini-evo" data-k="L' + n + '" aria-pressed="false" aria-label="朗读第 ' + n + ' 行的解析" title="朗读第 ' + n + ' 行的解析，再点一下停止">🔊</button>' : '';
}
function evoSay(k, label){
  return speechOK() ? '<button type="button" class="say say-ln" data-say="mini-evo" data-k="' + k + '" aria-pressed="false" aria-label="' + esc(label) +
    '" title="' + esc(label) + '，再点一下停止">🔊</button>' : '';
}
function evoHTML(p){
  const m = p.mini, e = m && m.evo, s = e && evoSol(p);
  if (!s) return '';
  const lines = s.c.split('\n'), lang = s.l, ex = s.ex || [], owner = {};
  (e.base || []).forEach(n => { owner[n] = 0; });
  e.steps.forEach((st, k) => st.lines.forEach(n => { owner[n] = k + 1; }));
  const all = lines.map((x, i) => i + 1);
  return '<div class="mini-evo" hidden>' +
    '<div class="evo-h"><h4>🪜 从热身小题一步一步变成原题</h4><span class="evo-sub">讲的是下面「我的解法」里 ' + esc(evoSolName(p, s)) + ' 那一份</span>' +
      (speechOK() ? '<button type="button" class="say" data-say="mini-evo" data-k="all" aria-pressed="false" aria-label="朗读整个演变" title="从起点读到终点，再点一下停止">🔊 朗读全部</button>' : '') + '</div>' +
    '<ol class="evo-list">' +
      '<li class="evo-st"><div class="evo-k"><span class="evo-b b0">起</span><b class="evo-title">起点：热身小题已经会的</b>' + evoSay('start', '朗读起点') + '</div>' +
        '<p class="evo-p"><span class="evo-t" data-e="start"><b class="evo-l">起点：</b>' + fmtEx(e.start) + '</span></p>' + evoCode(lines, e.base, lang, ex) + '</li>' +
      e.steps.map((st, k) =>
        '<li class="evo-st"><div class="evo-k"><span class="evo-b b' + (k + 1) + '">' + (k + 1) + '</span><b class="evo-title"><span class="evo-t" data-e="t' + k + '">第 ' + (k + 1) + ' 步：' + fmtEx(st.title) + '</span></b>' + evoSay(k, '朗读第 ' + (k + 1) + ' 步') + '</div>' +
          '<p class="evo-p"><span class="evo-t" data-e="w' + k + '"><b class="evo-l">原题多了什么：</b>' + fmtEx(st.why) + '</span></p>' +
          '<p class="evo-p"><span class="evo-t" data-e="h' + k + '"><b class="evo-l">怎么改：</b>' + fmtEx(st.how) + '</span></p>' +
          evoCode(lines, st.lines, lang, ex) + '</li>').join('') +
      '<li class="evo-st end"><div class="evo-k"><span class="evo-b bend">终</span><b class="evo-title">终点：合起来就是原题</b>' + evoSay('end', '朗读终点') + '</div>' +
        '<p class="evo-p"><span class="evo-t" data-e="end"><b class="evo-l">终点：</b>' + fmtEx(e.end) + '</span></p>' +
        '<div class="evo-full-h">完整的原题解法：每一行前面的小圆圈，是它从哪一步长出来的（「起」是热身小题本来就会的）</div>' +
        evoCode(lines, all, lang, ex, owner) + '</li>' +
    '</ol></div>';
}
/** what 🔊 reads: the whole way, or one part of it; the highlighter follows the voice */
function evoParts(btn){
  const p = curP(), e = p && p.mini && p.mini.evo, box = btn.closest('.mini-evo');
  if (!e || !box) return [];
  const el = k => box.querySelector('[data-e="' + k + '"]');
  const start = [{el: el('start'), text: '起点：' + e.start, sweep: true}];
  const step = k => [{el: el('t' + k), text: '第 ' + (k + 1) + ' 步：' + e.steps[k].title, sweep: true},
    {el: el('w' + k), text: '原题多了什么：' + e.steps[k].why, sweep: true}, {el: el('h' + k), text: '怎么改：' + e.steps[k].how, sweep: true}];
  const end = [{el: el('end'), text: '终点：' + e.end, sweep: true}];
  const k = btn.dataset.k;
  if (k[0] === 'L') {                                     // one line of the solution
    const n = +k.slice(1), s = evoSol(p), x = s && s.ex && s.ex[n - 1];
    return x ? [{el: btn.closest('.evo-row').querySelector('.ex-text'), text: x, sweep: true}] : [];
  }
  if (k === 'all') return start.concat(...e.steps.map((st, i) => step(i)), end);
  return k === 'start' ? start : k === 'end' ? end : step(+k);
}
if (typeof document !== 'undefined') document.addEventListener('click', e => {
  const b = e.target.closest && e.target.closest('.mini-b[data-mini="evo"]');
  if (!b) return;
  const box = b.closest('.mini'), part = box && box.querySelector('.mini-evo');
  if (!part) return;
  part.hidden = !part.hidden;
  b.setAttribute('aria-expanded', String(!part.hidden));
  b.textContent = part.hidden ? '🪜 怎么变成原题' : '🙈 收起演变';
});
