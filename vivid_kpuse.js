/* ---------- 🔗 知识点还在哪些题用到 (v79, the user asked: for this problem, which problems of the site use the points it
   teaches). Every 🆕 explanation now ends with the problems of all three 题单 that use the point (by 题单, in the order each list
   shows them, the one that teaches it marked 🆕, a review-status dot like the list). And a 知识点 row under the problem's tags
   sums up the points of all its cards — 🆕 first taught here / 学过的 / 基础写法 — as chips with how many other problems use
   each; a chip opens the same explanation. Data: p.kp of every problem (no new data). */
const KPU = {map: null, open: ls.get('kpuOpen', false) === true};
const KPU_CARDS = ['baby', 'mini', 'sol', 'v0', 'v1', 'v2'], KPU_SHOW = 8;
/** the problems that use key on any card: NeetCode 150 → 代码随想录 → 接着刷, each in the order its list shows them */
function kpUsers(key){
  if (!KPU.map) {
    KPU.map = new Map();
    ['nc', 'carl', 'ext'].forEach(src => ALL_CATS[src].forEach(c => c.items.forEach(q => {
      const keys = new Set();
      Object.values(q.kp || {}).forEach(k => { k.n.forEach(x => keys.add(x[0])); k.o.forEach(x => keys.add(x)); });
      keys.forEach(k => { if (!KPU.map.has(k)) KPU.map.set(k, []); KPU.map.get(k).push(q); });
    })));
  }
  return KPU.map.get(key) || [];
}
/** a point used by at least half of all problems (def, return, for …) */
function kpuBase(key){ return kpUsers(key).length * 2 >= DATA.length; }
function kpuLink(q, teaches, hide){
  return '<a class="kpu-p" href="#/' + esc(q.id) + '"' + (hide ? ' hidden' : '') + ' title="' + esc((q.n ? '#' + q.n + ' ' : '') + q.name + (q.cn ? ' · ' + q.cn : '') +
    (teaches ? '（' + LISTS[q.src].label + ' 在这道题第一次学它）' : '')) + '"><span class="dot s-' + statusOf(q.id) + '"></span>' +
    (teaches ? '🆕 ' : '') + esc((q.n ? q.n + '. ' : '') + (q.cn || q.name)) + '</a>';
}
/** 🔗 the other problems of the site that use key, by 题单 (the first KPU_SHOW of each, the rest behind 再显示) */
function kpUsersHTML(p, key){
  const us = kpUsers(key).filter(q => q.id !== p.id);
  if (!us.length) return '<p class="kpu-none">🔗 网站里只有这道题用到它。</p>';
  return '<div class="kpu-users"><b class="kpu-uh">🔗 网站里还有 ' + us.length + ' 道题用到它' + (kpuBase(key) ? '（大多数题都用到）' : '') + '</b>' +
    ['nc', 'carl', 'ext'].map(src => {
      const qs = us.filter(q => q.src === src), first = KP.first && KP.first[src] && KP.first[src][key];
      return qs.length ? '<div class="kpu-list"><span class="kpu-ll">' + esc(LISTS[src].label) + ' · ' + qs.length + ' 道</span>' +
        qs.map((q, i) => kpuLink(q, !!first && first[0] === q.id, i >= KPU_SHOW)).join('') +
        (qs.length > KPU_SHOW ? '<button type="button" class="kpu-all">再显示 ' + (qs.length - KPU_SHOW) + ' 道</button>' : '') + '</div>' : '';
    }).join('') + '</div>';
}
/** the points of all this problem's cards, in the order the cards show them: {key, card (where to explain it), fresh} —
    fresh = first taught here and no earlier 题单 taught it (the green 🆕 ones) */
function kpuOf(p){
  const out = new Map();
  KPU_CARDS.forEach(card => {
    const k = p.kp && p.kp[card];
    if (!k) return;
    k.n.forEach(x => { if (!out.has(x[0])) out.set(x[0], {key: x[0], card: card, fresh: !kpEarlier(p, x[0])}); });
    k.o.forEach(x => { if (!out.has(x)) out.set(x, {key: x, card: card, fresh: false}); });
  });
  return [...out.values()];
}
function kpuChip(p, x, cls){
  const n = kpUsers(x.key).filter(q => q.id !== p.id).length;
  return '<button type="button" class="kp-chip kpu-chip ' + cls + '" data-kp="' + esc(x.key) + '" data-card="' + x.card + '" aria-expanded="false" title="点开看讲解，和还有哪些题用到它">' +
    esc(kpPt(x.key).name) + ' <b class="kpu-n">' + n + '</b></button>';
}
function kpuPanel(p){
  const all = kpuOf(p), fresh = all.filter(x => x.fresh), base = all.filter(x => !x.fresh && kpuBase(x.key)), old = all.filter(x => !x.fresh && !kpuBase(x.key));
  const g = (cls, label, xs) => xs.length ? '<div class="kpu-g ' + cls + '"><span class="kpu-l">' + label + '</span>' + xs.map(x => kpuChip(p, x, cls)).join('') + '</div>' : '';
  return '<p class="kpu-tip">点一个知识点：看它的讲解，和网站里（三个题单都算）还有哪些题用到它。数字 = 还有几道题用到。</p>' +
    g('new', '🆕 这题第一次学', fresh) + g('old', '📚 前面学过、这题又用到', old) + g('base', '基础写法 · 大多数题都用', base) +
    '<div class="kp-box kpu-box" hidden></div>';
}
/** the 知识点 row under the problem's tags */
function kpuHTML(p){
  const all = kpuOf(p);
  if (!all.length) return '';
  const fresh = all.filter(x => x.fresh).length;
  return '<div class="kpu">' +
    '<div class="kpu-top"><span class="tag">知识点</span><span class="kpu-sum">这题一共用到 <b>' + all.length + '</b> 个知识点' +
      (fresh ? '，其中 <b>' + fresh + '</b> 个是第一次学' : '，都在前面学过') + '</span>' +
      '<button type="button" class="kpu-more" aria-expanded="' + KPU.open + '">' + (KPU.open ? '收起 ▴' : '哪些题也用到 ▾') + '</button>' +
      (speechOK() ? '<button type="button" class="say say-ln" data-say="kpu" aria-pressed="false" aria-label="朗读这题的知识点" title="朗读这题的知识点，再点一下停止">🔊</button>' : '') +
    '</div>' +
    '<div class="kpu-panel"' + (KPU.open ? '' : ' hidden') + '>' + (KPU.open ? kpuPanel(p) : '') + '</div>' +
  '</div>';
}
/** 🔊 the sum-up, then the names of each group */
function kpuParts(btn){
  const p = curP(), box = btn.closest('.kpu');
  if (!p || !box) return [];
  const all = kpuOf(p), names = xs => xs.map(x => kpPt(x.key).name).join('、');
  const fresh = all.filter(x => x.fresh), rest = all.filter(x => !x.fresh && !kpuBase(x.key));
  return [{el: box.querySelector('.kpu-top'), text: box.querySelector('.kpu-sum').textContent + '。' +
    (fresh.length ? '第一次学的是：' + names(fresh) + '。' : '') + (rest.length ? '前面学过、这题又用到的有：' + names(rest) + '。' : '') +
    '点开「哪些题也用到」，再点一个知识点，就能看到网站里还有哪些题用到它。'}];
}
function kpuSet(box, open){
  KPU.open = open; ls.set('kpuOpen', open);
  const panel = box.querySelector('.kpu-panel'), b = box.querySelector('.kpu-more'), p = curP();
  if (open && p && !panel.innerHTML) panel.innerHTML = kpuPanel(p);
  if (!open && SAY.btn && panel.contains(SAY.btn)) sayStop();
  panel.hidden = !open;
  b.setAttribute('aria-expanded', open); b.textContent = open ? '收起 ▴' : '哪些题也用到 ▾';
}
if (typeof document !== 'undefined') document.addEventListener('click', e => {
  const t = e.target.closest && e.target;
  if (!t) return;
  const more = t.closest('.kpu-more');
  if (more) { kpuSet(more.closest('.kpu'), !KPU.open); return; }
  const all = t.closest('.kpu-all');
  if (all) { all.parentElement.querySelectorAll('.kpu-p[hidden]').forEach(a => { a.hidden = false; }); all.remove(); return; }
  const b = t.closest('.kpu-chip'), p = curP();
  if (!b || !p) return;
  const panel = b.closest('.kpu-panel'), box = panel && panel.querySelector('.kpu-box');
  if (!box) return;
  const open = b.getAttribute('aria-expanded') === 'true';
  panel.querySelectorAll('.kpu-chip').forEach(x => x.setAttribute('aria-expanded', 'false'));
  if (SAY.btn && box.contains(SAY.btn)) sayStop();
  if (open) { box.hidden = true; box.innerHTML = ''; return; }
  box.innerHTML = kpExplain(p, b.dataset.card, b.dataset.kp);
  box.hidden = false;
  b.setAttribute('aria-expanded', 'true');
});
