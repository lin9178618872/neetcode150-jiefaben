/* ---------- 🆕 新知识点：每张卡第一次见到的东西，像数学课本每一节的「本节新知识」 ----------
   Data: p.kp = {card: {n: [[key, [lines]], …], o: [key, …]}} for card baby / mini / sol / v0 / v1 / v2 (tiyi/kp_build.py: each 题单
   is its own course, in the order the list shows it; n = first seen here, o = seen before) and KP = {pts: {key: {name, group,
   what, code, out, why}}, first: {src: {key: [problem id, card]}}} (tiyi/kp_dict.json, in #nc-kp). A chip opens its explanation
   under the row: what it is, a tiny example and what it prints, when to use it, and where this card uses it (or where it was
   first seen). */
const KP = (() => { try { return JSON.parse(document.getElementById('nc-kp').textContent || '{}'); } catch (e) { return {}; } })();
const KP_CARD = {baby: '🍼 宝宝题', mini: '🧩 热身小题', sol: '📘 原题解法', v0: '🔀 变式 1', v1: '🔀 变式 2', v2: '🏢 大厂面试追问'};
function kpPt(k){ return (KP.pts && KP.pts[k]) || {name: k, group: ''}; }
function kpChip(k, cls){
  return '<button type="button" class="kp-chip ' + cls + '" data-kp="' + esc(k) + '" aria-expanded="false" title="点开看讲解">' + esc(kpPt(k).name) + '</button>';
}
/** the row on a card: what is new here (or that nothing is), the ones seen before folded away, and the place for an explanation */
function kpHTML(p, card, label){
  const k = p && p.kp && p.kp[card];
  if (!k || (!k.n.length && !k.o.length)) return '';
  return '<div class="kp" data-card="' + card + '">' +
    '<div class="kp-row"><span class="kp-l' + (k.n.length ? '' : ' none') + '">' + (label ? label + ' ' : '') + (k.n.length ? '🆕 第一次见到' : '🆕 这里没有新知识点，用到的都学过了') + '</span>' +
      k.n.map(x => kpChip(x[0], 'new')).join('') + '</div>' +
    (k.o.length ? '<details class="kp-old"><summary>复习：这里还用到 ' + k.o.length + ' 个学过的</summary><div class="kp-row">' + k.o.map(x => kpChip(x, 'old')).join('') + '</div></details>' : '') +
    '<div class="kp-box" hidden></div>' +
  '</div>';
}
/** the code a card's line numbers refer to */
function kpCode(p, card){
  const m = card === 'sol' ? evoSol(p) : miniOf(p, card);
  return m ? String(m.c || m.code || '') : '';
}
/** the tiny example, a line at a time: a long line wraps under its own start, a little further in (not back at the left edge) */
function kpEgHTML(code){
  return String(code).split('\n').map(l => {
    const s = l.trimEnd(), ind = s.length - s.trimStart().length;
    return '<span class="kp-cl" style="--ind:' + ind + '">' + (s ? hlLine(s.slice(ind), 'py') : ' ') + '</span>';
  }).join('');
}
function kpExplain(p, card, key){
  const x = kpPt(key), k = p.kp[card], here = k.n.find(n => n[0] === key);
  const lines = kpCode(p, card).split('\n'), first = KP.first && KP.first[p.src] && KP.first[p.src][key];
  const fp = first && byId.get(first[0]);
  const at = here ? here[1].slice(0, 3).map(n => '<span class="kp-ln"><span class="n">第 ' + n + ' 行</span><code>' + hlLine((lines[n - 1] || '').trim(), 'py') + '</code></span>').join('') : '';
  return '<div class="kp-card" data-key="' + esc(key) + '">' +
    '<div class="kp-h"><b class="kp-t">' + esc(x.name) + '</b>' + (x.group ? '<span class="kp-g">' + esc(x.group) + '</span>' : '') +
      (speechOK() && x.what ? '<button type="button" class="say say-ln" data-say="kp" aria-pressed="false" aria-label="朗读这个知识点" title="朗读这个知识点，再点一下停止">🔊</button>' : '') + '</div>' +
    (x.what ? '<p class="kp-what" data-e="what">' + fmtEx(x.what) + '</p>' : '') +
    (x.code ? '<div class="kp-eg"><div class="kp-c"><span class="kp-cap">小例子</span><pre><code>' + kpEgHTML(x.code) + '</code></pre></div>' +
      '<div class="kp-o"><span class="kp-cap">打出来</span><pre>' + esc(x.out || '') + '</pre></div></div>' : '') +
    (x.why ? '<p class="kp-why" data-e="why"><b>什么时候用：</b>' + fmtEx(x.why) + '</p>' : '') +
    (here ? '<div class="kp-here"><b>在' + KP_CARD[card].slice(3) + '里：</b>' + at + '</div>'
      : fp ? '<p class="kp-from"><b>第一次见到是在：</b><a href="#/' + esc(fp.id) + '">' + esc((fp.n ? '#' + fp.n + ' ' : '') + fp.name) + '</a> 的 ' + KP_CARD[first[1]] + '</p>' : '') +
  '</div>';
}
/** 🔊 a knowledge point: its name, what it is, when to use it */
function kpParts(btn){
  const c = btn.closest('.kp-card');
  if (!c) return [];
  const x = kpPt(c.dataset.key), el = s => c.querySelector('[data-e="' + s + '"]');
  return [{el: el('what'), text: x.name + '。' + (x.what || ''), sweep: true}].concat(x.why ? [{el: el('why'), text: '什么时候用：' + x.why, sweep: true}] : []);
}
if (typeof document !== 'undefined') document.addEventListener('click', e => {
  const b = e.target.closest && e.target.closest('.kp-chip');
  if (!b) return;
  const row = b.closest('.kp'), box = row && row.querySelector('.kp-box'), p = curP();
  if (!box || !p) return;
  const open = b.getAttribute('aria-expanded') === 'true';
  row.querySelectorAll('.kp-chip').forEach(x => x.setAttribute('aria-expanded', 'false'));
  if (SAY.btn && box.contains(SAY.btn)) sayStop();
  if (open) { box.hidden = true; box.innerHTML = ''; return; }
  box.innerHTML = kpExplain(p, row.dataset.card, b.dataset.kp);
  box.hidden = false;
  b.setAttribute('aria-expanded', 'true');
});
