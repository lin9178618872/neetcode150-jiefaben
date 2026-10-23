"""v143 🏆 最优解 (the user: 「给 neetcode 150，代码随想录跟接着刷全部题目增加一个按钮，按钮是最优解的解法，至少新手都能看懂的解决方案」):
right under 「我的解法」 a folded box 「🏆 最优解」 (build.rb p["best"] from tiyi/best/<id>.json, checked by tiyi/verify_best.py on
the examples and 200 random inputs against the site's solution): whether the site's solution is already optimal, the one-line
idea, 💡 思路, 🏁 为什么最好, 👣 步骤, the code with every line explained (📋 copy), ⏱️ 复杂度, ⚠️ 新手容易错. A tab 「最优」 in the bar
of sections; hidden while 先遮住代码 (it shows code); open / closed remembered (ls 'bestOpen'). Run after patch_cx."""
t = open('template.html', encoding='utf-8').read()

def sub(a, b, n=1):
    global t
    assert t.count(a) == n, (t.count(a), a[:90])
    t = t.replace(a, b)

sub("'</section>' +\ndirsHTML(p) +", "'</section>' +\nbestHTML(p) +\ndirsHTML(p) +")
sub("['解法', '#detail .sols'], ", "['解法', '#detail .sols'], ['最优', '#detail .best'], ")
sub("'dirs', 'up']", "'dirs', 'up', 'best']")
sub("/* ---------- 📝 解题总结：", """/* ---------- 🏆 v143 最优解：面试里公认最好的写法，新手也能看懂（NeetCode 150 / 代码随想录 / 接着刷） ---------- */
const BEST = {open: ls.get('bestOpen', false) === true};
/** the inside of a 🏆 box: `card` = on a ⭐ variant card (v146), compared with the card's own answer */
function bestBody(b, card){
  const rows = b.code.split('\\n').map((ln, i) => ln.trim()
    ? '<div class="bsx-row"><span class="bsx-n">' + (i + 1) + '</span><code class="bsx-c">' + hlLine(ln, 'py') + '</code><span class="bsx-w">' + fmtEx((b.lines || {})[String(i + 1)] || '') + '</span></div>'
    : '<div class="bsx-row bsx-blank" aria-hidden="true"></div>').join('');
  const sec = (h, body) => '<div class="best-sec"><h4>' + h + '</h4>' + body + '</div>';
  const mine = card ? '这张卡现在的答案' : '网站上这题的解法';
  return '<div class="best-body">' +
      (b.same ? '<p class="best-flag same">✅ ' + mine + '已经是最优的思路；下面是同一个思路，写得更适合新手看</p>'
              : '<p class="best-flag up">⬆️ 和' + mine + '不一样：更快、更省或者面试里更常用，原因看「🏁 为什么最好」</p>') +
      '<p class="best-one">' + fmtEx(b.one) + '</p>' +
      sec('💡 思路', '<p>' + fmtEx(b.idea) + '</p>') +
      sec('🏁 为什么最好', '<p>' + fmtEx(b.why_best) + '</p>') +
      sec('👣 步骤', '<ol>' + (b.steps || []).map(x => '<li>' + fmtEx(x) + '</li>').join('') + '</ol>') +
      sec('🧑‍💻 代码和逐行解析', '<div class="best-bar"><button type="button" class="best-copy">📋 复制最优解代码</button></div><div class="bsx">' + rows + '</div>') +
      cardCxHTML({cx: {t: b.t, s: b.s, d: b.def, w: b.why}}) +
      sec('⚠️ 新手容易错', '<ul>' + (b.traps || []).map(x => '<li>' + fmtEx(x) + '</li>').join('') + '</ul>') +
    '</div>';
}
function bestHTML(p){
  const b = p && p.best;
  if (!b || !b.code) return '';
  return '<details class="best"' + (BEST.open ? ' open' : '') + '><summary><span class="best-t">🏆 最优解</span>' +
    '<span class="best-sub">新手也能看懂 · ' + esc(b.name) + ' · 时间 ' + esc(b.t) + ' · 空间 ' + esc(b.s) + '</span></summary>' +
    bestBody(b, false) + '</details>';
}
if (typeof document !== 'undefined') {
  document.addEventListener('toggle', e => { const d = e.target; if (d && d.classList && d.classList.contains('best')) { BEST.open = d.open; ls.set('bestOpen', d.open); } }, true);
  document.addEventListener('click', e => {
    const b = e.target.closest && e.target.closest('.best-copy');
    if (!b) return;
    const p = curP(), m = b.closest('.mini') ? miniOf(p, b) : p, x = m && m.best;
    if (x) toast(copyCodeText(x.code) ? '📋 已复制最优解代码' : '复制没成功，可以手动选中代码复制');
  });
}
/* ---------- 📝 解题总结：""")
sub("#detail:has(#codeWrap.veiled) .sum-box,#detail:has(#codeWrap.veiled) .mmap{display:none}",
    "#detail:has(#codeWrap.veiled) .sum-box,#detail:has(#codeWrap.veiled) .mmap,#detail:has(#codeWrap.veiled) .best{display:none}"
    ".best{max-width:100%;margin:14px 0 4px;border:1.5px solid color-mix(in srgb,var(--key) 55%,var(--line));border-radius:12px;background:var(--surface);container-type:inline-size}"
    ".best>summary{display:flex;flex-wrap:wrap;align-items:baseline;gap:4px 10px;padding:12px 16px;cursor:pointer;list-style:none}.best>summary::-webkit-details-marker{display:none}"
    ".best>summary::after{content:'▸ 展开';margin-left:auto;font-size:12.5px;color:var(--accent)}.best[open]>summary::after{content:'▾ 收起'}"
    ".best-t{font-weight:700;font-size:15px;color:var(--key)}.best-sub{font-size:12.5px;color:var(--muted);min-width:0;overflow-wrap:anywhere}"
    ".best-body{display:grid;gap:12px;padding:0 16px 16px;min-width:0}"
    ".best-flag{margin:0;padding:6px 12px;border-radius:8px;font-size:13px;line-height:1.6}.best-flag.same{background:color-mix(in srgb,var(--got) 12%,var(--surface))}.best-flag.up{background:color-mix(in srgb,var(--key) 14%,var(--surface))}"
    ".best-one{margin:0;font-weight:700;font-size:15px;line-height:1.6;color:var(--ink)}"
    ".best-sec{min-width:0}.best-sec h4{margin:0 0 4px;font-size:13.5px;color:var(--accent)}.best-sec p{margin:0;font-size:14px;line-height:1.75}"
    ".best-sec ol,.best-sec ul{margin:0;padding-left:1.4em;font-size:14px;line-height:1.75}"
    ".best-bar{display:flex;justify-content:flex-end;margin-bottom:6px}.best-copy{padding:3px 12px;border:1px solid var(--line);border-radius:99px;background:var(--surface);color:var(--ink);font:600 12.5px/1.5 var(--sans);cursor:pointer}.best-copy:hover{border-color:var(--accent)}"
    ".bsx{border:1px solid var(--code-line);border-radius:10px;background:var(--code-bg);overflow:hidden}"
    ".bsx-row{display:grid;grid-template-columns:2.2em minmax(0,1.15fr) minmax(0,1fr);gap:0 12px;align-items:baseline;padding:3px 10px;border-top:1px solid var(--code-line)}.bsx-row:first-child{border-top:0}"
    ".bsx-blank{padding:2px 10px}.bsx-n{font:500 12px/1.6 var(--mono);color:var(--muted);text-align:right}"
    ".bsx-c{font:13px/1.6 var(--mono);white-space:pre-wrap;overflow-wrap:anywhere;background:transparent;padding:0}.bsx-w{font-size:13px;line-height:1.6;color:var(--ink);overflow-wrap:anywhere}"
    "@container (max-width:620px){.bsx-row{grid-template-columns:2em minmax(0,1fr)}.bsx-w{grid-column:2;color:var(--muted);padding-bottom:2px}}")
open('template.html', 'w', encoding='utf-8').write(t)
print('patched 最优解')
