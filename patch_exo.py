"""v95: 📚 原题的例子 — the user asked for explanations of the original problems' examples too. In the 📖 题目在说什么 card, under
🔍 看个例子, a row lists every official example of the statement (示例 N: 输入 → 输出, p.exo from tiyi/exo.json) with a 🤔 为什么？
button that opens its written explanation (tiyi/exwhyo; same box as the cards' 📝 例子讲解, no Claude needed, offline too).
Run after patch_ladder.py (last)."""
t = open('template.html', encoding='utf-8').read()

def sub(a, b):
    global t
    assert t.count(a) == 1, (t.count(a), a[:80])
    t = t.replace(a, b)

sub("""      (c.watch && c.watch.length ? row('watch', '⚠️ 小心', list(c.watch)) : '') +""",
    """      (p.exo && p.exo.length ? row('exo', '📚 原题的例子', p.exo.map((x, i) => '<div class="exo-item"><div class="mini-ex"><span class="k">' + esc(String(x[0]).replace('示例', '示例 ')) + '</span>' +
        '<code>' + esc(x[1]) + '</code><span class="arr">→</span><code>' + esc(x[2]) + '</code>' +
        (x[3] ? '<button type="button" class="exwhy-b exo-b" data-i="' + i + '" aria-expanded="false" title="这个例子为什么是这个答案">🤔 为什么？</button>' : '') +
        '</div><div class="exwhy" hidden></div></div>').join('')) : '') +
      (c.watch && c.watch.length ? row('watch', '⚠️ 小心', list(c.watch)) : '') +""")
# the 🤔 button of an original example: show / fold its written explanation (the cards' buttons are handled by exWhy)
sub("""if (typeof document !== 'undefined') document.addEventListener('click', e => {
  const b = e.target.closest && e.target.closest('.exwhy-b');
  if (b) exWhy(b);
});""", """if (typeof document !== 'undefined') document.addEventListener('click', e => {
  const b = e.target.closest && e.target.closest('.exwhy-b');
  if (!b) return;
  if (!b.classList.contains('exo-b')) { exWhy(b); return; }
  const p = curP(), x = p && p.exo && p.exo[+b.dataset.i], box = b.closest('.mini-ex').nextElementSibling;
  if (!x || !x[3] || !box) return;
  if (!box.hidden) { box.hidden = true; b.setAttribute('aria-expanded', 'false'); return; }
  b.setAttribute('aria-expanded', 'true');
  exWhyShow(box, x[3], '', true);
});""")
sub("/* ---------- 右边的解析：荧光笔底色 ---------- */\n", """/* ---------- 📚 原题的例子 (in 📖 题目在说什么) ---------- */
.exo-item{display:grid;gap:4px;margin-bottom:6px;min-width:0}
.exo-item .mini-ex code{overflow-wrap:anywhere}
/* ---------- 右边的解析：荧光笔底色 ---------- */
""")
# p.exo is packed with the other details (build.rb HEAVY_P): the page unpacks it on first read like them
sub("const NCZ_P = ['vary', 'mini', 'ti', 'baby', 'sum'],", "const NCZ_P = ['vary', 'mini', 'ti', 'baby', 'sum', 'exo'],")
open('template.html', 'w', encoding='utf-8').write(t)
print('patched 📚 原题的例子 into 题目在说什么; template bytes', len(t.encode('utf-8')))
