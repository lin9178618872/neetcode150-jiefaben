"""v162 🎬 题目动画 on the 🍼 / 🧩 / ⭐ cards (the user: 「你把前三个主题的宝宝题，热身小题，原题跟高频率变形题的题目全部加上动画」):
m.tanim (tiyi/canim, verify_canim.py; build.rb moves them to zt/canim.js, merged back here when a problem opens, like 🏆 best).
A card with one gets 「🎬 看题目动画」 under its question; it opens the same 题意动画 stage as the problem's (taStageHTML …): the
stage plays TA.card when set, else the problem's p.ti.anim. One stage at a time — opening one closes the other."""
t = open('template.html', encoding='utf-8').read()

def sub(a, b, n=1):
    global t
    assert t.count(a) == n, (t.count(a), a[:90])
    t = t.replace(a, b)

# the data: zt/canim.js, put on the cards when the problem's details are unpacked
sub("/** one problem's details, unpacked", r"""/** 🎬 v162: the cards' 题目动画, from zt/canim.js, put on the cards of a problem's details */
function ncCanimMerge(p, h){
  const B = window.NC_CANIM, z = B && B.i && B.i[p.id];
  if (!z) return;
  try {
    if (!B.bin) B.bin = ncB64(B.h);
    const c = JSON.parse(NCZ_TD.decode(nczInflate(B.bin.subarray(z[0], z[0] + z[1]), NCZ.dict, z[2])));
    Object.keys(c).forEach(lv => {
      const m = lv === 'baby' || lv === 'mini' ? h[lv] : (lv[0] === 'u' ? h.up : h.vary || [])[+lv.slice(1)];
      if (m) m.tanim = c[lv];
    });
  } catch (e) { console.warn('卡片的题目动画没能读出来', e); }
}
/** one problem's details, unpacked""")
sub("  ncBestMerge(p, h);\n", "  ncBestMerge(p, h);\n  ncCanimMerge(p, h);\n")
# the stage plays a card's steps when one is open
sub("function taSteps(){ const p = curP(); return p && p.ti && Array.isArray(p.ti.anim) && p.ti.anim.length ? p.ti.anim : null; }",
    "function taSteps(){\n  if (TA.card) return TA.card.length ? TA.card : null;                  // v162: a card's 🎬 题目动画 is open\n"
    "  const p = curP(); return p && p.ti && Array.isArray(p.ti.anim) && p.ti.anim.length ? p.ti.anim : null;\n}")
sub("function taShow(open, byUser){\n", "function taShow(open, byUser){\n  if (open) { ctaClose(); TA.card = null; }                          // v162: one stage at a time\n")
sub("  if (ls.get('tyAnim', false) === true && taSteps()) taShow(true);",
    "  TA.card = null;                                                      // v162: a new page has no card stage open\n"
    "  if (ls.get('tyAnim', false) === true && taSteps()) taShow(true);")
# the button on the card, under its question
sub("'</p>' + plainHTML(m) + ex + kpHTML(p, lv) +", "'</p>' + plainHTML(m) + canimHTML(m, lv) + ex + kpHTML(p, lv) +")
sub("/** open / close the stage inside the card (remembered); it opens on step 1 and waits for ▶ */", r"""/* ---------- 🎬 v162 题目动画 on the cards: the same stage, in the card ---------- */
function canimHTML(m, lv){
  return Array.isArray(m.tanim) && m.tanim.length ? '<div class="cta"><button type="button" class="cta-btn" data-lv="' + esc(lv) + '" aria-expanded="false" title="照着这道题的例子，一步一步演给你看：题目要你做什么">🎬 看题目动画</button>' +
    '<div class="ty-stage cta-host" hidden></div></div>' : '';
}
/** close a card's stage (and say so on its button) */
function ctaClose(){
  document.querySelectorAll('#detail .cta-host').forEach(h => {
    if (h.hidden && !h.innerHTML) return;
    if (TA.card) taStop();
    h.hidden = true; h.innerHTML = '';
    const b = h.parentNode.querySelector('.cta-btn'); if (b) { b.setAttribute('aria-expanded', 'false'); b.textContent = '🎬 看题目动画'; }
  });
  TA.card = null;
}
function ctaOpen(btn){
  const sec = btn.closest('section.mini'), host = btn.parentNode.querySelector('.cta-host'), p = curP();
  const m = p && sec ? miniOf(p, sec.dataset.lv) : null;
  if (!host || !m || !Array.isArray(m.tanim) || !m.tanim.length) return;
  taStop();
  const ph = document.querySelector('#detail .tiyi .ty-stage');                     // the problem's stage: put away, its setting kept
  if (ph && ph.querySelector('#taBox')) {
    ph.hidden = true; ph.innerHTML = '';
    const pb = document.querySelector('#detail .tiyi .ty-anim'); if (pb) { pb.setAttribute('aria-expanded', 'false'); pb.textContent = '🎬 看动画'; }
  }
  ctaClose();
  TA.card = m.tanim;
  btn.setAttribute('aria-expanded', 'true'); btn.textContent = '🎬 收起动画';
  host.hidden = false;
  host.innerHTML = taStageHTML();
  TA.i = 0;
  taRender(false);
  taFit();
  fitIntoView(host.querySelector('#taBox'));
}
if (typeof document !== 'undefined') document.addEventListener('click', e => {
  const b = e.target.closest && e.target.closest('.cta-btn');
  if (!b) return;
  if (b.getAttribute('aria-expanded') === 'true') ctaClose(); else ctaOpen(b);
});
/** open / close the stage inside the card (remembered); it opens on step 1 and waits for ▶ */""")
css = (".cta{display:grid;gap:10px;justify-items:start}.cta .cta-host{justify-self:stretch}"
       ".cta-btn{padding:5px 12px;border:1px solid var(--accent);border-radius:99px;background:var(--surface);color:var(--accent);font:600 13px/1.4 var(--sans);cursor:pointer}"
       ".cta-btn:hover,.cta-btn[aria-expanded=\"true\"]{background:var(--accent);color:var(--accent-ink)}")
sub(".side-btn{height:30px;", css + ".side-btn{height:30px;")
open('template.html', 'w', encoding='utf-8').write(t)
print('patched template.html (🎬 题目动画 on the cards)')
