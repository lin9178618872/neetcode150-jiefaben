/* ---------- 🍼 宝宝题：比热身小题还简单的一小步。三级台阶：① 🍼 宝宝题 → ② 🧩 热身小题 → ③ 原题 ----------
   Data: p.baby = {title, ask, fn, args, tests, hint, code, bridge, idea, ex, tr} (tiyi/baby/<id>.json, every answer run on its
   tests by tiyi/verify_baby.py; tr from tiyi/trace_mini.py baby). The same card draws both (miniHTML(p, 'baby') above
   miniHTML(p)): the card says which one it is (data-lv), and everything on it — 🔊, 💡, 👀, 🎬 — reads its own data.
   What the reader writes is kept per card (ls 'baby.<id>' / 'mini.<id>'). */
const MINI_LV = {
  baby: {name: '宝宝题', icon: '🍼', sub: '第 ① 级：最简单的一小步，会了它，热身小题就不难', pad: 'babyPad', key: 'baby.', bridge: '🔗 怎么用到热身小题'},
  mini: {name: '热身小题', icon: '🧩', sub: '第 ② 级：会了它，原题就解决一大半', pad: 'miniPad', key: 'mini.', bridge: '🔗 怎么用到原题'}
};
/** which card: 'baby' or 'mini' — from a level's name, or from anything inside a card */
function miniLvOf(x){
  if (x === 'baby' || x === 'mini') return x;
  const sec = x && x.closest ? x.closest('.mini') : null;
  return sec && sec.dataset.lv === 'baby' ? 'baby' : 'mini';
}
function miniOf(p, x){ return p ? (miniLvOf(x) === 'baby' ? p.baby : p.mini) || null : null; }
/** the three steps, at the top of the 宝宝题 card */
function miniLadder(){
  return '<div class="mini-steps" aria-label="三级台阶：先做宝宝题，再做热身小题，最后做原题">' +
    '<span class="ms on">① 🍼 宝宝题</span><span class="ms-arr" aria-hidden="true">→</span>' +
    '<span class="ms">② 🧩 热身小题</span><span class="ms-arr" aria-hidden="true">→</span><span class="ms">③ 原题</span></div>';
}
/** 🎬 one stage at a time (its ids are unique on the page): close the one on the other card */
function maCloseOthers(sec){
  document.querySelectorAll('#detail .mini').forEach(s => {
    if (s === sec) return;
    const host = s.querySelector('.ma-host'), b = s.querySelector('.mini-b[data-mini="run"]');
    if (host && !host.hidden) { host.hidden = true; host.innerHTML = ''; }
    if (b && b.getAttribute('aria-expanded') === 'true') { b.setAttribute('aria-expanded', 'false'); b.textContent = '🎬 答案动画'; }
  });
}
