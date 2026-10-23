/* ---------- 🪜 从宝宝题到热身小题：宝宝题的答案一步一步长成热身小题的答案 ----------
   The user asked (2026-10-13) for a button on the 🍼 card like 🧩's 「🪜 怎么变成原题」. No new writing (they chose the free way):
   it is built from the 🔍 和宝宝题比 rows (p.mini.b2m) — the 一样 lines are the 起点, every 改了 / 新加 / 拿掉 row is one step
   with its own explanation, and the end shows the whole 热身小题 answer with the step each line came from. */
function b2evoOf(p){
  const R = b2mRows(p, 'b2m');
  if (!R) return null;
  const base = [], steps = [];
  R.rows.forEach(r => { if (r.k === 'same') base.push(...r.m); else steps.push(r); });
  return steps.length ? {R, base, steps} : null;
}
function b2evoShort(lines, ns){
  const t = ns.map(n => (lines[n - 1] || '').trim()).find(x => x) || '';
  return '`' + (t.length > 38 ? t.slice(0, 36) + '…' : t).replace(/`/g, "'") + '`';
}
function b2evoTitle(r, R){
  return r.k === 'new' ? '新加 ' + b2evoShort(R.bl, r.m) : r.k === 'chg' ? '改成 ' + b2evoShort(R.bl, r.m) : '拿掉 ' + b2evoShort(R.al, r.b);
}
function b2evoSay(k, label){
  return speechOK() ? '<button type="button" class="say say-ln" data-say="b2evo" data-k="' + k + '" aria-pressed="false" aria-label="' + esc(label) +
    '" title="' + esc(label) + '，再点一下停止">🔊</button>' : '';
}
/** some lines of one answer with their own line explanations beside them (who: B 宝宝题 / M 热身小题, for 🔊) */
function b2evoCode(lines, ns, ex, who, label){
  ns = [...new Set(ns)].filter(n => n >= 1 && n <= lines.length && lines[n - 1].trim()).sort((a, b) => a - b);
  if (!ns.length) return '';
  const ind = Math.min(...ns.map(n => lines[n - 1].match(/^\s*/)[0].length));
  let out = '', prev = 0;
  ns.forEach(n => {
    if (prev && n > prev + 1 && lines.slice(prev, n - 1).some(x => x.trim())) out += '<div class="evo-row gap"><span class="n"></span><code>⋯</code></div>';
    const x = (ex && ex[n - 1]) || '';
    out += '<div class="evo-row"><span class="n">' + n + '</span><pre class="evo-c"><code>' + hlLine(lines[n - 1].slice(ind), 'py') + '</code></pre>' +
      '<div class="evo-x">' + (x ? '<span class="ex-text">' + fmtEx(x) + '</span>' + b2evoSay(who + n, '朗读第 ' + n + ' 行的解析') : '') + '</div></div>';
    prev = n;
  });
  return (label ? '<div class="b2evo-lbl">' + label + '</div>' : '') + '<div class="evo-code">' + out + '</div>';
}
function b2evoHTML(p){
  const E = b2evoOf(p);
  if (!E) return '';
  const {R, base, steps} = E, bx = (p.baby && p.baby.ex) || [], mx = (p.mini && p.mini.ex) || [], owner = {};
  base.forEach(n => { owner[n] = 0; });
  steps.forEach((r, k) => r.m.forEach(n => { owner[n] = k + 1; }));
  const tag = k => '<span class="b2m-tag ' + k + '">' + B2M_KIND[k] + '</span>';
  return '<div class="mini-evo b2evo" hidden>' +
    '<div class="evo-h"><h4>🪜 从宝宝题一步一步变成热身小题</h4><span class="evo-sub">' + esc(b2mSum(R.count)) + '</span>' +
      (speechOK() ? '<button type="button" class="say" data-say="b2evo" data-k="all" aria-pressed="false" aria-label="朗读整个演变" title="从起点读到终点，再点一下停止">🔊 朗读全部</button>' : '') + '</div>' +
    '<ol class="evo-list">' +
      '<li class="evo-st"><div class="evo-k"><span class="evo-b b0">起</span><b class="evo-title">起点：宝宝题已经会的</b>' + b2evoSay('start', '朗读起点') + '</div>' +
        '<p class="evo-p"><span class="evo-t" data-e="start">' + (base.length
          ? '下面这几行，热身小题的答案和宝宝题一模一样，直接拿过来用。'
          : '宝宝题的想法还在，只是每一行都要改一改，下面一步一步看。') + '</span></p>' + b2evoCode(R.bl, base, mx, 'M') + '</li>' +
      steps.map((r, k) =>
        '<li class="evo-st"><div class="evo-k"><span class="evo-b b' + ((k % 5) + 1) + '">' + (k + 1) + '</span><b class="evo-title"><span class="evo-t" data-e="t' + k + '">第 ' + (k + 1) + ' 步：' + fmtEx(b2evoTitle(r, R)) + '</span></b>' + tag(r.k) + b2evoSay(k, '朗读第 ' + (k + 1) + ' 步') + '</div>' +
          (r.why ? '<p class="evo-p"><span class="evo-t" data-e="w' + k + '"><b class="evo-l">怎么变：</b>' + fmtEx(r.why) + '</span></p>' : '') +
          (r.k === 'new' ? b2evoCode(R.bl, r.m, mx, 'M', '🧩 热身小题新加的')
            : r.k === 'gone' ? b2evoCode(R.al, r.b, bx, 'B', '🍼 宝宝题里有、热身小题不要了的')
            : b2evoCode(R.al, r.b, bx, 'B', '🍼 宝宝题原来是') + b2evoCode(R.bl, r.m, mx, 'M', '🧩 热身小题改成')) + '</li>').join('') +
      '<li class="evo-st end"><div class="evo-k"><span class="evo-b bend">终</span><b class="evo-title">终点：合起来就是热身小题的答案</b>' + b2evoSay('end', '朗读终点') + '</div>' +
        '<p class="evo-p"><span class="evo-t" data-e="end">每一行前面的小圆圈，是它从哪一步来的（「起」是宝宝题本来就会的）。</span></p>' +
        evoCode(R.bl, R.bl.map((x, i) => i + 1), 'py', mx, owner) + '</li>' +
    '</ol></div>';
}
/** what 🔊 reads: the whole way, or one part of it; the highlighter follows the voice */
function b2evoParts(btn){
  const p = curP(), E = p && b2evoOf(p), box = btn.closest('.b2evo');
  if (!E || !box) return [];
  const el = k => box.querySelector('[data-e="' + k + '"]'), k = btn.dataset.k;
  const part = (key, pre) => { const x = el(key); return x ? [{el: x, text: (pre || '') + plainText(x.textContent.replace(/^怎么变：/, '')), sweep: true}] : []; };
  const step = i => part('t' + i).concat(part('w' + i, '怎么变：'));
  if (k[0] === 'B' || k[0] === 'M') {
    const n = +k.slice(1), x = ((k[0] === 'B' ? p.baby : p.mini) || {}).ex;
    return x && x[n - 1] ? [{el: btn.closest('.evo-row').querySelector('.ex-text'), text: x[n - 1], sweep: true}] : [];
  }
  if (k === 'all') return part('start', '起点：').concat(...E.steps.map((r, i) => step(i)), part('end', '终点：合起来就是热身小题的答案。'));
  return k === 'start' ? part('start', '起点：') : k === 'end' ? part('end', '终点：合起来就是热身小题的答案。') : step(+k);
}
if (typeof document !== 'undefined') document.addEventListener('click', e => {
  const b = e.target.closest && e.target.closest('.mini-b[data-mini="b2evo"]');
  if (!b) return;
  const box = b.closest('.mini'), part = box && box.querySelector('.b2evo');
  if (!part) return;
  part.hidden = !part.hidden;
  b.setAttribute('aria-expanded', String(!part.hidden));
  b.textContent = part.hidden ? '🪜 怎么变成热身小题' : '🙈 收起演变';
});
