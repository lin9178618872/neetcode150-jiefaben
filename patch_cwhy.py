"""v155 🤔 代码为什么这样写 on the cards (the user: 「你把里面前三个主题的宝宝题，热身小题还有高频的变形题都写成为什么代码这样写吧，然后把这个
为什么隐藏吧」): every 🍼 / 🧩 / ⭐ card with m.cwhy (tiyi/cwhy, tiyi/verify_cwhy.py) gets a folded 🤔 box under its answer area — the
same inside as the problem's (whyBody, patch_why.py); a 「第 N 行」 chip opens the card's answer and lights those rows of its
line-by-line table. Always folded at first (the user: hidden)."""
t = open('template.html', encoding='utf-8').read()

def sub(a, b, n=1):
    global t
    assert t.count(a) == n, (t.count(a), a[:90])
    t = t.replace(a, b)

sub("(L.vary ? varyTalkHTML(m) : '') + '</div>' +\n", "(L.vary ? varyTalkHTML(m) : '') + '</div>' + cwhyHTML(m) +\n")
sub("/** v155: the inside of a 🤔 box", r"""/** v155 🤔 on a card (m.cwhy): folded; its 「第 N 行」 chips light rows of the card's own answer */
function cwhyHTML(m){
  const w = m.cwhy;
  if (!w || !(w.points || []).length) return '';
  return '<details class="whyc cwhy"><summary><span class="tag">🤔 代码为什么这样写</span>' +
    '<span class="why-sub">这道题的每条要求 → 答案里负责它的代码 → 为什么这样写</span></summary>' + whyBody(w) + '</details>';
}
if (typeof document !== 'undefined') document.addEventListener('click', e => {
  const b = e.target.closest && e.target.closest('.cwhy .why-ln');
  if (!b) return;
  const sec = b.closest('section.mini');
  if (!sec) return;
  const ans = sec.querySelector('.mini-ans');
  if (ans && ans.hidden) { const ab = sec.querySelector('.mini-b[data-mini="ans"]'); if (ab) ab.click(); }
  const want = new Set(b.dataset.ln.split(',').map(Number));
  const rows = [...sec.querySelectorAll('.mini-ans .mini-xl .xl-row[data-mline]')];
  let first = null;
  rows.forEach(r => {
    const on = want.has(+r.dataset.mline);
    r.classList.toggle('why-lit', on);
    if (on && !first && r.offsetParent) first = r;
  });
  (first || sec.querySelector('.mini-ans .ans-clean') || ans || sec).scrollIntoView({block: 'center'});
  setTimeout(() => rows.forEach(r => r.classList.remove('why-lit')), 4000);
});
/** v155: the inside of a 🤔 box""")
sub(".ostmt{", ".mini .cwhy{margin:12px 0 0;padding:8px 14px 12px}.mini .cwhy .why-sub{font-size:12px}.ostmt{")
open('template.html', 'w', encoding='utf-8').write(t)
print('patched template.html (🤔 on the cards)')
