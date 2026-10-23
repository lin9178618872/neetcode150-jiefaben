/* ---------- 🪜 原题怎么变成这道题：「我的解法」一步一步改成 🏢 大厂面试追问 / 🔀 变式的答案 ----------
   The user asked (2026-10-13) for the same 🪜 on the 大厂变形题 cards, the free way: built from the card's own marks (改了 / 新加
   lines with 原来是, tiyi/vary_tr marks), the lines it dropped (gone) and its own line explanations. Neighbouring changed lines
   are one step. */
function s2vOf(m){
  if (!m || !m.code || !m.marks) return null;
  const lines = m.code.split('\n'), ns = Object.keys(m.marks).map(Number).filter(n => n >= 1 && n <= lines.length).sort((a, b) => a - b);
  if (!ns.length && !(m.gone && m.gone.length)) return null;
  const steps = [];
  ns.forEach(n => {
    const last = steps[steps.length - 1];
    // a step: changed lines next to each other (empty lines between them do not split it)
    if (last && lines.slice(last[last.length - 1], n - 1).every(x => !x.trim())) last.push(n); else steps.push([n]);
  });
  const same = lines.map((x, i) => i + 1).filter(n => !m.marks[n] && lines[n - 1].trim());
  return {lines, steps, same};
}
function s2vSay(k, label){
  return speechOK() ? '<button type="button" class="say say-ln" data-say="s2v" data-k="' + k + '" aria-pressed="false" aria-label="' + esc(label) +
    '" title="' + esc(label) + '，再点一下停止">🔊</button>' : '';
}
function s2vTitle(m, E, ns){
  const t = ns.map(n => E.lines[n - 1].trim()).find(x => x) || '', all = ns.every(n => m.marks[n].t === 'new');
  return (all ? '新加 ' : '改成 ') + '`' + (t.length > 38 ? t.slice(0, 36) + '…' : t).replace(/`/g, "'") + '`' + (ns.length > 1 ? ' 等 ' + ns.length + ' 行' : '');
}
function s2vHTML(p, m, lv){
  const E = s2vOf(m);
  if (!E) return '';
  const owner = {}, ex = m.ex || [];
  E.same.forEach(n => { owner[n] = 0; });
  E.steps.forEach((ns, k) => ns.forEach(n => { owner[n] = k + 1; }));
  const was = ns => ns.map(n => m.marks[n].was).filter(Boolean);
  const name0 = MINI_LV[lv] ? MINI_LV[lv].name : '这道题', name = /\d$/.test(name0) ? name0 + ' ' : name0;
  return '<div class="mini-evo s2v" hidden>' +
    '<div class="evo-h"><h4>🪜 从原题一步一步变成' + esc(name0) + '</h4><span class="evo-sub">一样的 ' + E.same.length + ' 行，改了 / 新加的分成 ' + E.steps.length + ' 步' + (m.gone && m.gone.length ? '，拿掉 ' + m.gone.length + ' 行' : '') + '</span>' +
      (speechOK() ? '<button type="button" class="say" data-say="s2v" data-k="all" aria-pressed="false" aria-label="朗读整个演变" title="从起点读到终点，再点一下停止">🔊 朗读全部</button>' : '') + '</div>' +
    '<ol class="evo-list">' +
      '<li class="evo-st"><div class="evo-k"><span class="evo-b b0">起</span><b class="evo-title">起点：「我的解法」已经会的</b>' + s2vSay('start', '朗读起点') + '</div>' +
        '<p class="evo-p"><span class="evo-t" data-e="start"><b class="evo-l">题目变了：</b>原题' + fmtEx(m.was || '') + '；这道题' + fmtEx(m.now || '') + '。</span></p>' +
        '<p class="evo-p"><span class="evo-t" data-e="start2">其余 ' + E.same.length + ' 行和「我的解法」一模一样，直接拿过来用；下面只看要改的地方。</span></p></li>' +
      E.steps.map((ns, k) => {
        const w = was(ns);
        return '<li class="evo-st"><div class="evo-k"><span class="evo-b b' + ((k % 5) + 1) + '">' + (k + 1) + '</span><b class="evo-title"><span class="evo-t" data-e="t' + k + '">第 ' + (k + 1) + ' 步：' + fmtEx(s2vTitle(m, E, ns)) + '</span></b>' + s2vSay(k, '朗读第 ' + (k + 1) + ' 步') + '</div>' +
          (w.length ? '<div class="b2evo-lbl">📘 原题原来是</div><div class="evo-code">' + w.map(x => '<div class="evo-ln"><span class="n"></span><code>' + hlLine(x, 'py') + '</code></div>').join('') + '</div>' : '') +
          b2evoCode(E.lines, ns, ex, 'V', (MINI_LV[lv] ? MINI_LV[lv].icon : '🏢') + (w.length ? ' 这道题改成' : ' 这道题新加的')) + '</li>';
      }).join('') +
      (m.gone && m.gone.length ? '<li class="evo-st"><div class="evo-k"><span class="evo-b">✂️</span><b class="evo-title"><span class="evo-t" data-e="gone">「我的解法」里不要了的 ' + m.gone.length + ' 行</span></b>' + s2vSay('gone', '朗读拿掉的') + '</div>' +
        '<div class="evo-code">' + m.gone.map(x => '<div class="evo-ln dim"><span class="n"></span><code>' + hlLine(x, 'py') + '</code></div>').join('') + '</div></li>' : '') +
      '<li class="evo-st end"><div class="evo-k"><span class="evo-b bend">终</span><b class="evo-title">终点：合起来就是' + esc(name) + '的答案</b>' + s2vSay('end', '朗读终点') + '</div>' +
        '<p class="evo-p"><span class="evo-t" data-e="end">每一行前面的小圆圈，是它从哪一步来的（「起」是「我的解法」本来就有的）。</span></p>' +
        evoCode(E.lines, E.lines.map((x, i) => i + 1), 'py', ex, owner) + '</li>' +
    '</ol></div>';
}
function s2vParts(btn){
  const p = curP(), card = btn.closest('.mini'), m = miniOf(p, card), E = s2vOf(m), box = btn.closest('.s2v');
  if (!E || !box) return [];
  const el = k => box.querySelector('[data-e="' + k + '"]'), k = btn.dataset.k, ex = m.ex || [];
  const part = (key, pre) => { const x = el(key); return x ? [{el: x, text: (pre || '') + plainText(x.textContent), sweep: true}] : []; };
  const step = i => part('t' + i).concat(...E.steps[i].map(n => {
    const row = box.querySelectorAll('.evo-list > .evo-st')[i + 1].querySelector('.evo-row [data-k="V' + n + '"]');
    return ex[n - 1] && row ? [{el: row.closest('.evo-row').querySelector('.ex-text'), text: ex[n - 1], sweep: true}] : [];
  }));
  if (k[0] === 'V') { const n = +k.slice(1); return ex[n - 1] ? [{el: btn.closest('.evo-row').querySelector('.ex-text'), text: ex[n - 1], sweep: true}] : []; }
  const start = part('start', '起点：').concat(part('start2'));
  if (k === 'all') return start.concat(...E.steps.map((x, i) => step(i)), part('gone'), part('end', '终点：'));
  return k === 'start' ? start : k === 'end' ? part('end', '终点：') : k === 'gone' ? part('gone') : step(+k);
}
if (typeof document !== 'undefined') document.addEventListener('click', e => {
  const b = e.target.closest && e.target.closest('.mini-b[data-mini="s2v"]');
  if (!b) return;
  const box = b.closest('.mini'), part = box && box.querySelector('.s2v');
  if (!part) return;
  part.hidden = !part.hidden;
  b.setAttribute('aria-expanded', String(!part.hidden));
  b.textContent = part.hidden ? '🪜 原题怎么变成这道' : '🙈 收起演变';
});
