/* ---------- 🆕 新知识点：每张卡第一次见到的东西，像数学课本每一节的「本节新知识」 ----------
   Data: p.kp = {card: {n: [[key, [lines]], …], o: [key, …]}} for card baby / mini / sol / v0 / v1 / v2 (tiyi/kp_build.py: each 题单
   is its own course, in the order the list shows it; n = first seen here, o = seen before) and KP = {pts: {key: {name, group,
   what, code, out, why}}, first: {src: {key: [problem id, card]}}} (tiyi/kp_dict.json, in #nc-kp). A chip opens its explanation
   under the row: what it is, a tiny example and what it prints, when to use it, and where this card uses it (or where it was
   first seen). */
const KP = (() => { try { return JSON.parse(document.getElementById('nc-kp').textContent || '{}'); } catch (e) { return {}; } })();
const KP_CARD = {baby: '🍼 宝宝题', mini: '🧩 热身小题', sol: '📘 原题解法', v0: '🔀 变式 1', v1: '🔀 变式 2', v2: '🏢 大厂面试追问'};
function kpPt(k){ return (KP.pts && KP.pts[k]) || {name: k, group: ''}; }
function kpChip(k, cls, tip){
  return '<button type="button" class="kp-chip ' + cls + '" data-kp="' + esc(k) + '" aria-expanded="false" title="' + (tip || '点开看讲解') + '">' + esc(kpPt(k).name) + '</button>';
}
/* the 题单 are done in this order: NeetCode 150 → 代码随想录 → 接着刷. A point new to this list that an earlier list already
   taught is shown red (the user does not want to learn it a second time) */
const KP_BEFORE = {nc: [], carl: ['nc'], ext: ['nc', 'carl']};
/** where an earlier 题单 first showed key: [list, problem id, card], or null */
function kpEarlier(p, key){
  for (const s of KP_BEFORE[p.src] || []) { const f = KP.first && KP.first[s] && KP.first[s][key]; if (f) return [s, f[0], f[1]]; }
  return null;
}
/** a link to the card where a point was first shown: (list 的) #n name 的 card */
function kpLink(id, card, withList){
  const q = byId.get(id);
  return q ? (withList && LISTS[q.src] ? esc(LISTS[q.src].label) + ' 的 ' : '') + '<a href="#/' + esc(q.id) + '">' + esc((q.n ? '#' + q.n + ' ' : '') + q.name) + '</a> 的 ' + KP_CARD[card] : '';
}
/** the row on a card: what is new here (or that nothing is), the ones seen before folded away, and the place for an explanation */
function kpHTML(p, card, label){
  const k = p && p.kp && p.kp[card];
  if (!k || (!k.n.length && !k.o.length)) return '';
  return '<div class="kp" data-card="' + card + '">' +
    '<div class="kp-row"><span class="kp-l' + (k.n.length ? '' : ' none') + '">' + (label ? label + ' ' : '') + (k.n.length ? '🆕 第一次见到' : '🆕 这里没有新知识点，用到的都学过了') + '</span>' +
      k.n.filter(x => !kpEarlier(p, x[0])).map(x => kpChip(x[0], 'new')).join('') +
      k.n.filter(x => kpEarlier(p, x[0])).map(x => kpChip(x[0], 'new seen', '前面的题单已经学过了，点开看在哪学的')).join('') +
      (k.n.some(x => kpEarlier(p, x[0])) ? '<span class="kp-seen-note">红色的在前面的题单学过了，不用再学</span>' : '') + '</div>' +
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
  const fp = first && byId.get(first[0]), early = here && kpEarlier(p, key);
  const at = here ? here[1].slice(0, 3).map(n => '<span class="kp-ln"><span class="n">第 ' + n + ' 行</span><code>' + hlLine((lines[n - 1] || '').trim(), 'py') + '</code></span>').join('') : '';
  return '<div class="kp-card" data-key="' + esc(key) + '">' +
    '<div class="kp-h"><b class="kp-t">' + esc(x.name) + '</b>' + (x.group ? '<span class="kp-g">' + esc(x.group) + '</span>' : '') +
      (speechOK() && x.what ? '<button type="button" class="say say-ln" data-say="kp" aria-pressed="false" aria-label="朗读这个知识点" title="朗读这个知识点，再点一下停止">🔊</button>' : '') + '</div>' +
    (x.what ? '<p class="kp-what" data-e="what">' + fmtEx(x.what) + '</p>' : '') +
    (x.code ? '<div class="kp-eg"><div class="kp-c"><span class="kp-cap">小例子</span><pre><code>' + kpEgHTML(x.code) + '</code></pre></div>' +
      '<div class="kp-o"><span class="kp-cap">打出来</span><pre>' + esc(x.out || '') + '</pre></div></div>' : '') +
    (x.why ? '<p class="kp-why" data-e="why"><b>什么时候用：</b>' + fmtEx(x.why) + '</p>' : '') +
    (here ? '<div class="kp-here"><b>在' + KP_CARD[card].slice(3) + '里：</b>' + at + '</div>' +
        (early ? '<p class="kp-from kp-learned"><b>已经学过了：</b>在 ' + kpLink(early[1], early[2], true) + ' 第一次见到</p>' : '')
      : fp ? '<p class="kp-from"><b>第一次见到是在：</b>' + kpLink(fp.id, first[1], false) + '</p>' : '') +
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
