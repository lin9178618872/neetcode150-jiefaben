/* ---------- 🍼 宝宝题：比热身小题还简单的一小步。三级台阶：① 🍼 宝宝题 → ② 🧩 热身小题 → ③ 原题 ----------
   Data: p.baby = {title, ask, fn, args, tests, hint, code, bridge, idea, ex, tr} (tiyi/baby/<id>.json, every answer run on its
   tests by tiyi/verify_baby.py; tr from tiyi/trace_mini.py baby). The same card draws both (miniHTML(p, 'baby') above
   miniHTML(p)): the card says which one it is (data-lv), and everything on it — 🔊, 💡, 👀, 🎬 — reads its own data.
   What the reader writes is kept per card (ls 'baby.<id>' / 'mini.<id>'). */
const MINI_LV = {
  baby: {name: '宝宝题', icon: '🍼', sub: '第 ① 级：最简单的一小步，会了它，热身小题就不难', pad: 'babyPad', key: 'baby.', bridge: '🔗 怎么用到热身小题'},
  mini: {name: '热身小题', icon: '🧩', sub: '第 ② 级：会了它，原题就解决一大半', pad: 'miniPad', key: 'mini.', bridge: '🔗 怎么用到原题'},
  // 🔀 一题多变 (vivid_vary.js): two variants, each the solution with a few lines changed
  v0: {name: '变式 1', icon: '🔀', sub: '改一个条件，变成一道新题', pad: 'varyPad0', key: 'vary0.', bridge: '🔗 和原题的解法比', vary: true},
  v1: {name: '变式 2', icon: '🔀', sub: '再改一个条件，变成另一道新题', pad: 'varyPad1', key: 'vary1.', bridge: '🔗 和原题的解法比', vary: true},
  // 🏢 the follow-up interviewers often ask once the original is solved (tiyi/vary3), also the solution with a few lines changed
  v2: {name: '大厂面试追问', icon: '🏢', sub: '写完原题，面试官常会接着这样追问', pad: 'varyPad2', key: 'vary2.', bridge: '🔗 和原题的解法比', vary: true}
};
/** which card: 'baby', 'mini', 'v0', 'v1' or 'v2' — from a level's name, or from anything inside a card */
function miniLvOf(x){
  if (typeof x === 'string' && MINI_LV[x]) return x;
  const sec = x && x.closest ? x.closest('.mini') : null;
  return sec && MINI_LV[sec.dataset.lv] ? sec.dataset.lv : 'mini';
}
function miniOf(p, x){
  if (!p) return null;
  const lv = miniLvOf(x);
  return (lv === 'baby' ? p.baby : lv === 'mini' ? p.mini : (p.vary || [])[+lv.slice(1)]) || null;
}
/** the answer box starts with the answer's own def line, types and all: def came_before(seen: list[str], people: list[str]) -> list[bool]: */
function miniHead(m){
  const plain = 'def ' + m.fn + '(' + (m.args || []).join(', ') + '):';
  return {plain, typed: String(m.code || '').split('\n').find(l => l.startsWith('def ' + m.fn + '(')) || plain};
}
/** a box written in before the headers had types keeps everything written in it; only its untouched header line gets the types */
function miniTypedPad(m, s){
  const h = miniHead(m);
  return typeof s === 'string' && (s === h.plain || s.startsWith(h.plain + '\n')) ? h.typed + s.slice(h.plain.length) : s;
}
/** the steps, at the top of the 宝宝题 card (④ when the problem has its 一题多变) */
function miniLadder(p){
  const four = p && p.vary && p.vary.length;
  return '<div class="mini-steps" aria-label="' + (four ? '台阶：先做宝宝题，再做热身小题，然后做原题，最后做一题多变' : '三级台阶：先做宝宝题，再做热身小题，最后做原题') + '">' +
    '<span class="ms on">① 🍼 宝宝题</span><span class="ms-arr" aria-hidden="true">→</span>' +
    '<span class="ms">② 🧩 热身小题</span><span class="ms-arr" aria-hidden="true">→</span><span class="ms">③ 原题</span>' +
    (four ? '<span class="ms-arr" aria-hidden="true">→</span><span class="ms">④ 🔀 一题多变</span>' : '') + '</div>';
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
