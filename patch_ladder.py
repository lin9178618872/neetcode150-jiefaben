"""v91/v92: the steps on top of the 🍼 card (① 🍼 宝宝题 → ② 🧩 热身小题 → ③ 原题 → ④ 🔀 一题多变 → v92: ⑤ 🏢 大厂面试追问, the last variant card) become buttons that jump there (the user
asked). ② and ④ also show their cards when they were hidden (隐藏/显示, patch_hide.py) — jumping there means you want to see
them. ③ goes to 📖 题目在说什么 (just above 我的解法), or 我的解法. Run after patch_exwhy.py (last)."""
t = open('template.html', encoding='utf-8').read()

def sub(a, b):
    global t
    assert t.count(a) == 1, (t.count(a), a[:80])
    t = t.replace(a, b)

sub("""    '<span class="ms on">① 🍼 宝宝题</span><span class="ms-arr" aria-hidden="true">→</span>' +
    '<span class="ms">② 🧩 热身小题</span><span class="ms-arr" aria-hidden="true">→</span><span class="ms">③ 原题</span>' +
    (four ? '<span class="ms-arr" aria-hidden="true">→</span><span class="ms">④ 🔀 一题多变</span>' : '') + '</div>';\n}""",
    """    '<button type="button" class="ms on" data-go="baby" title="跳到 🍼 宝宝题">① 🍼 宝宝题</button><span class="ms-arr" aria-hidden="true">→</span>' +
    (p && p.mini ? '<button type="button" class="ms" data-go="mini" title="跳到 🧩 热身小题">② 🧩 热身小题</button>' : '<span class="ms">② 🧩 热身小题</span>') +
    '<span class="ms-arr" aria-hidden="true">→</span><button type="button" class="ms" data-go="sol" title="跳到原题：📖 题目在说什么 和 我的解法">③ 原题</button>' +
    // v98: the order of the page (🏢 面试追问 first, then the two 变形题): ④ 🏢 大厂面试追问 → ⑤ 🔀 两道变形题
    (p && p.vary && p.vary.length > 2 ? '<span class="ms-arr" aria-hidden="true">→</span><button type="button" class="ms" data-go="v2" title="跳到 🏢 大厂面试追问">④ 🏢 大厂面试追问</button>' : '') +
    (four ? '<span class="ms-arr" aria-hidden="true">→</span><button type="button" class="ms" data-go="vary" title="跳到 🔀 两道变形题（藏着的话先显示）">' + (p.vary.length > 2 ? '⑤' : '④') + ' 🔀 两道变形题</button>' : '') + '</div>';
}
/** ①②③④: jump to that part of the problem; ② / ④ show their cards first if 隐藏/显示 had hidden them */
function ladderGo(k){
  if (k === 'mini' && HIDE.mini) { HIDE.mini = false; ls.set('hideMini2', false); hideApply(); }
  if (k === 'vary' && HIDE.vary) { HIDE.vary = false; ls.set('hideVary', false); hideApply(); }
  const el = k === 'baby' ? $('#detail .mini.lv-baby') : k === 'mini' ? $('#detail .mini.lv-mini')
    : k === 'vary' ? ($('#detail .hb-vary') || $('#detail .vary')) : k === 'v2' ? $('#detail .mini.lv-v2') : ($('#detail .tiyi') || $('#detail .sols'));
  if (el) el.scrollIntoView({behavior: 'smooth', block: 'start'});
}
if (typeof document !== 'undefined') document.addEventListener('click', e => {
  const b = e.target.closest && e.target.closest('.mini-steps button.ms');
  if (b) ladderGo(b.dataset.go);
});""")
sub("/* ---------- 右边的解析：荧光笔底色 ---------- */\n", """/* ---------- ①②③④ 台阶按钮: jump to that part ---------- */
.mini-steps button.ms{font:inherit;color:inherit;cursor:pointer}
.mini-steps button.ms.on{color:var(--got)}
.mini-steps button.ms:hover,.mini-steps button.ms:focus-visible{border-color:var(--accent);color:var(--accent)}
#detail .mini,#detail .vary,#detail .tiyi,#detail .sols{scroll-margin-top:12px}
html.m #detail .tiyi{scroll-margin-top:104px}
#detail .hide-bar{scroll-margin-top:12px}
html.m #detail .hide-bar{scroll-margin-top:104px}
/* ---------- 右边的解析：荧光笔底色 ---------- */
""")
sub("'台阶：先做宝宝题，再做热身小题，然后做原题，最后做一题多变'", "'台阶：先做宝宝题，再做热身小题，然后做原题，再做大厂面试追问，最后做两道变形题'")
open('template.html', 'w', encoding='utf-8').write(t)
print('patched ①②③④ into jump buttons; template bytes', len(t.encode('utf-8')))
