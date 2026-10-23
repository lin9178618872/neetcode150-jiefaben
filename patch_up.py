"""v136 ⬆️ 升级追问 (the user: 「把…三个标签里面的高频变形题目没有变成大厂变形题目的，麻烦加上变形题目，那些普通变形题目的保留着」):
p.up = the harder 🏢 cards grown from a ⭐ 🔀 变式 / 🧭 方向练习 (build.rb; card.from = that card's lv). Cards 'u0', 'u1': drawn by
the same miniHTML right under the card they grew from, folded like the 🏢 cards, a line 「⬆️ 接着『…』往下问」 that jumps back to
it, counted as ⭐ (they show with 「⭐ 只看面试最可能考的」), their 🧭 tag / box button go with the card they grew from (build.rb).
'up' is one of the fields packed one problem at a time (NCZ_P = build.rb HEAVY_P). Run after patch_mmap."""
t = open('template.html', encoding='utf-8').read()

def sub(a, b, n=1):
    global t
    assert t.count(a) == n, (t.count(a), a[:90])
    t = t.replace(a, b)

sub("const NCZ_P = ['vary', 'mini', 'ti', 'baby', 'sum', 'exo', 'mid', 'dirs'],", "const NCZ_P = ['vary', 'mini', 'ti', 'baby', 'sum', 'exo', 'mid', 'dirs', 'up'],")
UP = ''.join("  u%d: {name: '升级追问 %d', icon: '🏢', sub: '接着上面那张 ⭐ 卡往下问：大厂面试里更难的一层', pad: 'varyPadU%d', key: 'varyu%d.', bridge: '🔗 和原题的解法比', vary: true}%s\n"
             % (k, k + 1, k, k, ',' if k < 1 else '') for k in range(2))
sub("  v10: {name: '方向练习 5', icon: '🧭', sub: '照着「🧭 变形方向」补的新题', pad: 'varyPad10', key: 'vary10.', bridge: '🔗 和原题的解法比', vary: true}\n};",
    "  v10: {name: '方向练习 5', icon: '🧭', sub: '照着「🧭 变形方向」补的新题', pad: 'varyPad10', key: 'vary10.', bridge: '🔗 和原题的解法比', vary: true},\n"
    "  // ⬆️ v136: the 🏢 cards grown from a ⭐ 🔀 / 🧭 card (p.up), shown under it\n" + UP + "};")
sub("  v10: {name: 'Direction Practice 5', sub: 'A new problem from one of the ways this problem is changed'}\n};",
    "  v10: {name: 'Direction Practice 5', sub: 'A new problem from one of the ways this problem is changed'},\n" +
    ''.join("  u%d: {name: 'Follow-up %d', sub: 'The interviewer goes one step further on the ⭐ card above'}%s\n" % (k, k + 1, ',' if k < 1 else '') for k in range(2)) + "};")
# which card a level is
sub("lv === 'mid' ? p.mid : (p.vary || [])[+lv.slice(1)]) || null;", "lv === 'mid' ? p.mid : (lv[0] === 'u' ? (p.up || []) : (p.vary || []))[+lv.slice(1)]) || null;")
sub("const card = lv => { const v = (p.vary || [])[+lv.slice(1)], L = MINI_LV[lv];", "const card = lv => { const v = miniOf(p, lv), L = MINI_LV[lv];")
# folded like the 🏢 cards (the ⬆️ line stays when folded)
sub("/^v([235-9]|10)$/.test(lv)", "/^(v([235-9]|10)|u\\d)$/.test(lv)", 2)
sub(".lv-v9,.lv-v10'", ".lv-v9,.lv-v10,.lv-u0,.lv-u1'")
sub(":not(.dir-tag):not(.v-star)", ":not(.dir-tag):not(.v-star):not(.up-from)", 8)
# the card: ⭐ (shown by 「只看 ⭐」), its ⬆️ line, and the cards grown from it right under it
sub("    (L.vary ? varyChgHTML(m) : '') +\n    (L.vary ? starHTML(m) : '') +", "    (lv[0] === 'u' ? upFromHTML(p, m) : '') +\n    (L.vary ? varyChgHTML(m) : '') +\n    (L.vary ? starHTML(m) : '') +")
sub("""    '<div class="ma-host" hidden></div>' +
  '</section>';
}""", """    '<div class="ma-host" hidden></div>' +
  '</section>' + (L.vary && lv[0] === 'v' ? upAfter(p, lv) : '');
}
/** ⬆️ v136: the 升级追问 cards grown from card lv, right under it */
function upAfter(p, lv){ return (p.up || []).map((u, k) => u && u.from === lv ? miniHTML(p, 'u' + k) : '').join(''); }
/** ⬆️ the line on top of a 升级追问 card: which ⭐ card it goes on from (a button that jumps back up to it) */
function upFromHTML(p, m){
  const f = m.from, L = MINI_LV[f], v = miniOf(p, f);
  return L && v ? '<p class="up-from"><span>⬆️ 接着</span><button type="button" class="up-go" data-go="' + f + '" title="回到上面那张卡">' + L.icon + ' ' + esc(L.name) + '「' + esc(v.title) + '」</button><span>往下问：面试官看你做完它，接着这样追问</span>' +
    (m.star ? '' : '<span class="up-ext" title="它像的网站题在大厂考得不多（或网站上没有像的题），所以不算进 ⭐ 必刷">延伸练习：不算必刷</span>') + '</p>' : '';
}
if (typeof document !== 'undefined') document.addEventListener('click', e => {
  const b = e.target.closest && e.target.closest('.up-go');
  if (!b) return;
  if (/^v[014]$/.test(b.dataset.go) && HIDE.vary) { HIDE.vary = false; ls.set('hideVary', false); hideApply(); }   // 隐藏 had hidden it
  const el = $('#detail .mini.lv-' + b.dataset.go);
  if (el) { el.scrollIntoView({behavior: 'smooth', block: 'start'}); el.classList.remove('dir-flash'); void el.offsetWidth; el.classList.add('dir-flash'); }
});""")
sub("function starCount(p){ return ((p && p.vary) || []).filter(v => v && v.star).length; }",
    "function starCount(p){ return ((p && p.vary) || []).filter(v => v && v.star).length + ((p && p.up) || []).filter(u => u && u.star).length; }")
sub("'显示全部 ' + ((p && p.vary) || []).length + ' 道变形题'", "'显示全部 ' + (((p && p.vary) || []).length + ((p && p.up) || []).length) + ' 道变形题'")
sub(".mini.is-star{border-color:color-mix(in srgb,var(--fuzzy) 55%,var(--line))}",
    ".mini.is-star{border-color:color-mix(in srgb,var(--fuzzy) 55%,var(--line))}"
    ".mini.lv-u0.v2-fold>:not(.mini-h):not(.vary-q):not(.v2-open):not(.dir-tag):not(.v-star):not(.up-from),.mini.lv-u1.v2-fold>:not(.mini-h):not(.vary-q):not(.v2-open):not(.dir-tag):not(.v-star):not(.up-from){display:none}"
    ".mini.lv-u0:not(.v2-fold)>.v2-open,.mini.lv-u1:not(.v2-fold)>.v2-open{display:none}"
    ".mini.lv-u0,.mini.lv-u1{margin-left:28px;border-left:4px solid var(--fuzzy)}html.m .mini.lv-u0,html.m .mini.lv-u1{margin-left:10px}"
    ".up-from{display:flex;flex-wrap:wrap;align-items:baseline;gap:2px 8px;margin:0;font-size:13px;color:var(--muted)}"
    ".up-ext{padding:0 8px;border:1px dashed var(--line);border-radius:99px;font-size:12px;color:var(--muted)}.up-go{padding:1px 10px;border:1px solid var(--line);border-radius:99px;background:var(--surface);color:var(--accent);font:600 12.5px/1.6 var(--sans);cursor:pointer;text-align:left}")
open('template.html', 'w', encoding='utf-8').write(t)
print('patched 升级追问')
