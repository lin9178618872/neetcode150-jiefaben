"""v129 🧭 方向练习 (the user: 「根据刚才的变形方向，把已经变形的题目下面标签放链接上去，没有变形的题目补充上去，只改neetcode 150的」,
chose full cards): p.vary[6…9] = one full card for each 🧭 变形方向 no card covered (tiyi/vary6, lv v6–v9: folded like the 🏢 cards,
in their own group after 🔀 变式 3), and on every 🔀 / 🏢 / 🧭 card of a problem with 变形方向 a tag 「🧭 变形方向 N：…」 that opens the
🧭 box at that direction. build.rb puts the new cards into their direction's cards, so 「练这张卡」 finds them too. Run after patch_dirs."""
t = open('template.html', encoding='utf-8').read()

def sub(a, b, n=1):
    global t
    assert t.count(a) == n, (t.count(a), a[:90])
    t = t.replace(a, b)

NEW = ['v6', 'v7', 'v8', 'v9', 'v10']   # v131: one 接着刷 problem (ext-k-th-nearest-obstacle-queries) needs five
sub("  v5: {name: '大厂面试追问 3', icon: '🏢', sub: '更难一档：大厂面试里最后常会这样追问', pad: 'varyPad5', key: 'vary5.', bridge: '🔗 和原题的解法比', vary: true}\n};",
    "  v5: {name: '大厂面试追问 3', icon: '🏢', sub: '更难一档：大厂面试里最后常会这样追问', pad: 'varyPad5', key: 'vary5.', bridge: '🔗 和原题的解法比', vary: true},\n"
    "  // 🧭 v129: one card for each 变形方向 the other cards did not cover (as many as the problem needs, up to five)\n" +
    ''.join("  %s: {name: '方向练习 %d', icon: '🧭', sub: '照着「🧭 变形方向」补的新题', pad: 'varyPad%s', key: 'vary%s.', bridge: '🔗 和原题的解法比', vary: true}%s\n"
            % (lv, k + 1, lv[1:], lv[1:], ',' if k < len(NEW) - 1 else '') for k, lv in enumerate(NEW)) + "};")
sub("  v5: {name: 'Interview Follow-up 3', sub: 'One level harder: what interviewers often ask last'}\n};",
    "  v5: {name: 'Interview Follow-up 3', sub: 'One level harder: what interviewers often ask last'},\n" +
    ''.join("  %s: {name: 'Direction Practice %d', sub: 'A new problem from one of the ways this problem is changed'}%s\n" % (lv, k + 1, ',' if k < len(NEW) - 1 else '') for k, lv in enumerate(NEW)) + "};")
# folded like the 🏢 cards; their open button says 「这道题」
sub("(lv === 'v2' || lv === 'v3' || lv === 'v5' ? ' v2-fold' : '')", "(/^v([235-9]|10)$/.test(lv) ? ' v2-fold' : '')")
sub("    (lv === 'v2' || lv === 'v3' || lv === 'v5' ? '<button type=\"button\" class=\"v2-open\">展开这道追问：题目、例子和答题框 ▾</button>' : '') +",
    "    (L.vary ? dirTagHTML(p, lv) : '') +\n"
    "    (/^v([235-9]|10)$/.test(lv) ? '<button type=\"button\" class=\"v2-open\">展开这道' + (/^v([6-9]|10)$/.test(lv) ? '题' : '追问') + '：题目、例子和答题框 ▾</button>' : '') +")
FOLD = ['v2', 'v3', 'v5'] + NEW
sub(".mini.lv-v2.v2-fold>:not(.mini-h):not(.vary-q):not(.v2-open),.mini.lv-v3.v2-fold>:not(.mini-h):not(.vary-q):not(.v2-open),.mini.lv-v5.v2-fold>:not(.mini-h):not(.vary-q):not(.v2-open){display:none}",
    ','.join('.mini.lv-%s.v2-fold>:not(.mini-h):not(.vary-q):not(.v2-open):not(.dir-tag)' % lv for lv in FOLD) + '{display:none}')
sub(".mini.lv-v2:not(.v2-fold)>.v2-open,.mini.lv-v3:not(.v2-fold)>.v2-open,.mini.lv-v5:not(.v2-fold)>.v2-open{display:none}",
    ','.join('.mini.lv-%s:not(.v2-fold)>.v2-open' % lv for lv in FOLD) + '{display:none}')
sub("if (el.matches('.lv-v2,.lv-v3,.lv-v5')) el.classList.remove('v2-fold');", "if (el.matches('.lv-v2,.lv-v3,.lv-v5,.lv-v6,.lv-v7,.lv-v8,.lv-v9,.lv-v10')) el.classList.remove('v2-fold');")
# their own group, after 🔀 变式 3 (隐藏 hides only the three 变式, as before)
sub("""    (p.vary.length > 4 ? miniHTML(p, 'v4') : '') +
  '</section>';""", """    (p.vary.length > 4 ? miniHTML(p, 'v4') : '') +
    (p.vary.length > 6 ? '<div class="vary6-h"><b>🧭 照着「变形方向」补的新题</b><span>上面「🧭 这题如果变形，会往哪几个方向变？」里，原来没有卡的方向，每个一道</span></div>' +
      p.vary.slice(6).map((v, k) => miniHTML(p, 'v' + (6 + k))).join('') : '') +
  '</section>';""")
# the tag: which 🧭 direction a card belongs to; pressed, the 🧭 box opens at that direction
sub("/** a direction's card button:", """/** 🧭 on a card: the 变形方向 it belongs to (p.dirs.dirs[k].cards holds its lv) */
function dirTagHTML(p, lv){
  const ds = (p.dirs && p.dirs.dirs) || [], k = ds.findIndex(d => (d.cards || []).indexOf(lv) >= 0);
  return k < 0 ? '' : '<button type="button" class="dir-tag" data-dir="' + k + '" title="打开「🧭 这题如果变形，会往哪几个方向变？」，看这个方向">🧭 变形方向 ' + (k + 1) + '：' + esc(ds[k].name) + ' ›</button>';
}
function dirTagGo(k){
  const box = $('#detail .dirs'); if (!box) return;
  box.open = true;
  const li = box.querySelectorAll('.dirs-list>li')[k] || box;
  li.scrollIntoView({block: 'center'});
  li.classList.remove('dir-flash'); void li.offsetWidth; li.classList.add('dir-flash');
}
/** a direction's card button:""")
sub("""  const b = e.target.closest && e.target.closest('.dir-card');
  if (b) dirsGo(b.dataset.dirgo);""", """  const b = e.target.closest && e.target.closest('.dir-card');
  if (b) dirsGo(b.dataset.dirgo);
  const g = e.target.closest && e.target.closest('.dir-tag');
  if (g) dirTagGo(+g.dataset.dir);""")
sub(".mini.dir-flash{animation:keyFlash 1.6s ease}",
    ".mini.dir-flash,.dirs-list>li.dir-flash{animation:keyFlash 1.6s ease}"
    ".dir-tag{justify-self:start;padding:2px 10px;border:1px dashed var(--accent);border-radius:99px;background:transparent;color:var(--accent);font:600 12.5px/1.6 var(--sans);cursor:pointer;text-align:left}"
    ".dir-tag:hover{background:var(--surface)}"
    ".vary6-h{display:flex;flex-wrap:wrap;align-items:baseline;gap:4px 10px;margin-top:8px;padding-top:12px;border-top:1px dashed var(--line)}"
    ".vary6-h b{font-size:15px}.vary6-h span{font-size:12.5px;color:var(--muted)}")
open('template.html', 'w', encoding='utf-8').write(t)
print('patched 方向练习')
