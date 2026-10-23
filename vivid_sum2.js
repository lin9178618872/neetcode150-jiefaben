/* ---------- 📝 总结：一段话说清楚「怎么变成另一道题」 ----------
   The user asked (2026-10-13) for a button that gives a written summary of how one card becomes the next: on the 🍼 card how it
   becomes the 🧩 热身小题 (p.baby.s2), on each 🔀/🏢 card how 「我的解法」 becomes it (m.s2). Written ahead (tiyi/sum2/<id>.json),
   so it needs no Claude when read. */
function s2sumBtn(m, lv){
  if (!m || !m.s2) return '';
  return '<button type="button" class="mini-b" data-mini="s2sum" aria-expanded="false" title="' + (lv === 'baby' ? '一段话说清楚：宝宝题怎么变成热身小题' : '一段话说清楚：原题怎么变成这道题') + '">📝 总结</button>';
}
function s2sumHTML(m, lv){
  if (!m || !m.s2) return '';
  const L = MINI_LV[lv], to = lv === 'baby' ? '🍼 宝宝题 → 🧩 热身小题' : '📘 原题 → ' + L.icon + ' ' + L.name;
  return '<div class="mini-s2" hidden><div class="s2-h"><b>📝 总结：' + esc(to) + '</b>' +
    (speechOK() ? '<button type="button" class="say" data-say="s2sum" aria-pressed="false" aria-label="朗读总结" title="朗读总结，再点一下停止">🔊 朗读</button>' : '') + '</div>' +
    '<p class="s2-t"><span class="s2-x">' + fmtEx(m.s2) + '</span></p></div>';
}
function s2sumParts(btn){
  const box = btn.closest('.mini'), m = miniOf(curP(), box), el = box && box.querySelector('.mini-s2 .s2-x');
  return m && m.s2 && el ? [{el, text: m.s2, sweep: true}] : [];
}
if (typeof document !== 'undefined') document.addEventListener('click', e => {
  const b = e.target.closest && e.target.closest('.mini-b[data-mini="s2sum"]');
  if (!b) return;
  const box = b.closest('.mini'), part = box && box.querySelector('.mini-s2');
  if (!part) return;
  part.hidden = !part.hidden;
  b.setAttribute('aria-expanded', String(!part.hidden));
  b.textContent = part.hidden ? '📝 总结' : '🙈 收起总结';
});
