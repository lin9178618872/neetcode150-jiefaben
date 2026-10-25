"""v154 🤔 代码为什么这样写 (the user: 「给我前面三个主题的所有题目都加上一个原因为什么这些代码要这样写来对应解决这道题目」): a card
between 📄 原题题目 and 「我的解法」 — p.why = {intro, points: [{need, code, lines, why}], end} (tiyi/why, tiyi/verify_why.py), about
the first solution of 我的解法: each requirement of the problem → the lines that meet it (「第 N 行」 chips: a click opens 我的解法's
first tab and lights those lines) → why that way works. Folded unless opened before (ls 'whyOpen2'; v155: the user wants it hidden at first). A 「原因」 chip. Packed (NCZ_P)."""
t = open('template.html', encoding='utf-8').read()

def sub(a, b, n=1):
    global t
    assert t.count(a) == n, (t.count(a), a[:90])
    t = t.replace(a, b)

sub("'dirs', 'up', 'best', 'stmt'],", "'dirs', 'up', 'best', 'stmt', 'why'],")
sub("    stmtHTML(p) +\n    '<section class=\"sols\"", "    stmtHTML(p) +\n    whyHTML(p) +\n    '<section class=\"sols\"")
sub("['原题', '#detail .ostmt'], ['解法', '#detail .sols'],", "['原题', '#detail .ostmt'], ['原因', '#detail .whyc'], ['解法', '#detail .sols'],")
sub("function stmtLines(text){", r"""/* v154 🤔 代码为什么这样写: p.why (tiyi/why) about 我的解法's first solution; 「第 N 行」 lights those lines there */
function whyHTML(p){
  const w = p.why;
  if (!w || !(w.points || []).length) return '';
  const name = p.src === 'nc' ? '「我的解法」第一份' : '下面的参考解法';
  return '<details class="whyc"' + (ls.get('whyOpen2', false) === true ? ' open' : '') + '><summary><span class="tag">🤔 代码为什么这样写</span>' +
    '<span class="why-sub">题目的每条要求 → 负责它的代码 → 为什么这样写（对着' + name + '）</span></summary>' + whyBody(w) + '</details>';
}
/** v155: the inside of a 🤔 box (the problem's, and each card's: patch_cwhy.py) */
function whyBody(w){
  const pts = w.points.map((x, i) => '<li class="why-pt"><div class="why-need"><b>' + (i + 1) + '</b>📌 题目要：' + fmtEx(x.need) + '</div>' +
    '<div class="why-code"><button type="button" class="why-ln" data-ln="' + esc((x.lines || []).join(',')) + '" title="在下面的解法里把这几行标出来">第 ' + esc((x.lines || []).join('、')) + ' 行</button>' +
    '<span>' + fmtEx(x.code) + '</span></div><div class="why-why">💡 ' + fmtEx(x.why) + '</div></li>').join('');
  return '<p class="why-intro">' + fmtEx(w.intro) + '</p><ol class="why-list">' + pts + '</ol><p class="why-end">✅ ' + fmtEx(w.end) + '</p>';
}
if (typeof document !== 'undefined') {
  document.addEventListener('click', e => {
    const b = e.target.closest && e.target.closest('.whyc:not(.cwhy) .why-ln');
    if (!b) return;
    const sec = document.querySelector('#detail .sols');
    if (!sec) return;
    const tab = sec.querySelector('.tab[data-i="0"]');
    if (tab && typeof S !== 'undefined' && S.sol !== 0) tab.click();
    const want = new Set(b.dataset.ln.split(',').map(Number));
    const rows = [...document.querySelectorAll('#detail .sols .xl-row[data-line]')];
    let first = null;
    rows.forEach(r => {
      const on = want.has(+r.dataset.line);
      r.classList.toggle('why-lit', on);
      if (on && !first) first = r;
    });
    (first || sec).scrollIntoView({block: 'center'});
    setTimeout(() => rows.forEach(r => r.classList.remove('why-lit')), 4000);
  });
  document.addEventListener('toggle', e => { if (e.target.classList && e.target.classList.contains('whyc') && !e.target.classList.contains('cwhy')) ls.set('whyOpen2', e.target.open); }, true);
}
function stmtLines(text){""")
css = (".whyc{margin:14px 0;padding:10px 16px 14px;border:1px solid var(--line);border-left:4px solid var(--accent);border-radius:12px;background:var(--surface)}"
       ".whyc>summary{display:flex;flex-wrap:wrap;align-items:baseline;gap:6px 10px;cursor:pointer;list-style:none}"
       ".whyc>summary::-webkit-details-marker{display:none}.whyc>summary::after{content:'▸ 展开';margin-left:auto;font-size:12px;color:var(--accent)}"
       ".whyc[open]>summary::after{content:'▾ 收起'}.why-sub{font-size:12.5px;color:var(--muted)}"
       ".why-intro,.why-end{margin:10px 0 0;font-size:14.5px;line-height:1.75;color:var(--ink)}.why-end{font-weight:600}"
       ".why-list{display:grid;gap:10px;margin:10px 0 0;padding:0;list-style:none}"
       ".why-pt{display:grid;gap:6px;padding:10px 12px;border:1px solid var(--code-line);border-radius:10px;background:var(--surface-2)}"
       ".why-need{font-size:14.5px;line-height:1.7;font-weight:600;color:var(--ink)}"
       ".why-need b{display:inline-grid;place-items:center;min-width:20px;height:20px;margin-right:6px;border-radius:99px;background:var(--accent);color:var(--accent-ink);font:700 12px/1 var(--sans);vertical-align:1px}"
       ".why-code{display:flex;flex-wrap:wrap;align-items:baseline;gap:6px 8px;min-width:0}.why-code span{min-width:0;overflow-wrap:anywhere}"
       ".why-ln{flex:none;padding:1px 9px;border:1px solid var(--accent);border-radius:99px;background:var(--surface);color:var(--accent);font:600 12px/1.6 var(--sans);cursor:pointer}"
       ".why-why{font-size:14px;line-height:1.75;color:var(--ink)}"
       ".whyc code{font:500 12.5px/1.4 var(--mono);background:var(--code-line);padding:1px 4px;border-radius:4px;overflow-wrap:anywhere}"
       ".why-lit{background:color-mix(in srgb,var(--hl) 55%,transparent)!important}html.m .why-ln{min-height:32px}")
sub(".ostmt{", css + ".ostmt{")
open('template.html', 'w', encoding='utf-8').write(t)
print('patched template.html (🤔 代码为什么这样写)')
