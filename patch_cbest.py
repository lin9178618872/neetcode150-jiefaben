"""v146 🏆 最优解 on the ⭐ variant cards (the user: 「…那些高频率的都增加最优解吧 我是指变形题」): a 「🏆 最优解」 button in the card's
对比 row (next to 🧠 思维导图) opens the same box as the problem's (bestBody, patch_best.py) inside the card; build.rb m["best"] from
tiyi/cbest/<problem>.json (checked by tiyi/verify_cbest.py against the card's own answer). Run after patch_best."""
t = open('template.html', encoding='utf-8').read()

def sub(a, b, n=1):
    global t
    assert t.count(a) == n, (t.count(a), a[:90])
    t = t.replace(a, b)

sub(""">🧠 思维导图</button>' : '') +""", """>🧠 思维导图</button>' : '') +
      (L.vary && m.best ? '<button type="button" class="mini-b mini-best-b" data-mini="best" aria-expanded="false" title="面试里最常用、新手也能看懂的最好写法，带逐行解析">🏆 最优解</button>' : '') +""")
sub("s2vHTML(p, m, lv) + cardMmHTML(p, m, lv) : ''", "s2vHTML(p, m, lv) + cardMmHTML(p, m, lv) + cardBestHTML(m) : ''")
sub("/* ---------- 📝 解题总结：", """/** 🏆 v146: a ⭐ card's best answer (opened by its 「🏆 最优解」 button) */
function cardBestHTML(m){
  const b = m && m.best;
  return b && b.code ? '<div class="mini-best" hidden><p class="mini-best-h"><b>🏆 最优解</b><span>新手也能看懂 · ' + esc(b.name) + ' · 时间 ' + esc(b.t) + ' · 空间 ' + esc(b.s) + '</span></p>' + bestBody(b, true) + '</div>' : '';
}
if (typeof document !== 'undefined') document.addEventListener('click', e => {
  const b = e.target.closest && e.target.closest('.mini-b[data-mini="best"]');
  if (!b) return;
  const part = b.closest('.mini') && b.closest('.mini').querySelector('.mini-best');
  if (!part) return;
  part.hidden = !part.hidden;
  b.setAttribute('aria-expanded', String(!part.hidden));
  b.textContent = part.hidden ? '🏆 最优解' : '🙈 收起最优解';
});
/* ---------- 📝 解题总结：""")
sub(".best-t{", ".mini-best{container-type:inline-size;border:1.5px solid color-mix(in srgb,var(--key) 55%,var(--line));border-radius:10px;background:var(--surface);padding-top:10px;min-width:0}"
    ".mini-best-h{display:flex;flex-wrap:wrap;align-items:baseline;gap:4px 10px;margin:0;padding:0 16px 8px}.mini-best-h b{color:var(--key);font-size:14.5px}.mini-best-h span{font-size:12.5px;color:var(--muted);min-width:0;overflow-wrap:anywhere}"
    ".best-t{")
open('template.html', 'w', encoding='utf-8').write(t)
print('patched 卡片最优解')
