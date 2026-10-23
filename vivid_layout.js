/* ---------- 🧭 v113 版面：the user asked to make each problem page clearer (all four agreed):
   (a) a sticky row of section chips on wide screens, the current section lit (phone mode keeps its own top bar);
   (b) the title block's 资料 (大厂考频, 知识点, 视频, 目标, 先看) folded into one 「ℹ️ 这题的资料」 row (remembered, ls 'tinfoOpen');
   (c) 我的解法's 「★ 这题的关键」 no longer repeats the ⭐ block — it points up to it (怎么学 / 同类题 stay);
   (d) the 🏢 大厂面试追问 card starts folded: only its title and the interviewer's question, 「展开」 shows the rest. ---------- */
function tinfoHTML(p, inner){
  if (!inner) return '';
  const has = [p.fq && '大厂考频', p.kp && '知识点', (VIDS.prob && VIDS.prob[p.id]) && '视频', p.rec && '目标'].filter(Boolean);
  return '<details class="tinfo"' + (ls.get('tinfoOpen', false) === true ? ' open' : '') + '><summary><span class="tag">ℹ️ 这题的资料</span>' +
    '<span class="tinfo-sub">' + esc((has.length ? has : ['考频', '知识点']).join(' · ')) + '</span></summary><div class="tinfo-body">' + inner + '</div></details>';
}
function dtocFill(){
  const nav = document.getElementById('dtoc');
  if (!nav) return;
  nav.innerHTML = MOB_SECS.filter(x => document.querySelector(x[1])).map(x => '<button type="button" data-sel="' + esc(x[1]) + '">' + esc(x[0]) + '</button>').join('');
  dtocLight();
}
function dtocLight(){
  const nav = document.getElementById('dtoc'), box = document.getElementById('detail');
  if (!nav || !box) return;
  const top = box.getBoundingClientRect().top + 80;
  let cur = null;
  nav.querySelectorAll('button').forEach(b => { const el = document.querySelector(b.dataset.sel); if (el && el.getBoundingClientRect().top <= top) cur = b; });
  nav.querySelectorAll('button').forEach(b => b.classList.toggle('on', b === cur));
}
if (typeof document !== 'undefined') {
  document.addEventListener('click', e => {
    const b = e.target.closest && e.target.closest('#dtoc button');
    if (b) { const el = document.querySelector(b.dataset.sel); if (el) { if (el.matches('.lv-v2')) el.classList.remove('v2-fold'); el.scrollIntoView({behavior: 'smooth', block: 'start'}); } return; }
    const o = e.target.closest && e.target.closest('.v2-open');
    if (o) { const s = o.closest('.mini'); if (s) s.classList.remove('v2-fold'); return; }
    const k = e.target.closest && e.target.closest('.kc-go');
    if (k) { const el = document.querySelector('#detail .keyfirst'); if (el) { el.open = true; el.scrollIntoView({behavior: 'smooth', block: 'start'}); } }
  });
  document.addEventListener('scroll', () => { if (!document.documentElement.classList.contains('m')) dtocLight(); }, {capture: true, passive: true});
  document.addEventListener('toggle', e => { if (e.target && e.target.classList && e.target.classList.contains('tinfo')) ls.set('tinfoOpen', e.target.open); }, true);
}
