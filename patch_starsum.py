"""v137 the user: 「你给每道题上面统计说有多少个可能会考的星号变形题吧」: under the title of every problem of the three lists that has
variant cards, one line counts its ⭐ cards — the ⭐ 面试最可能考的变形 (m.star) and the ⬆️ 升级追问 grown from them (p.up) — with
a chip per card that jumps to it (the 🧭 box's .dir-card handler: shows hidden cards, unfolds, scrolls), and 「只看这 N 道」 which
turns 「⭐ 只看面试最可能考的」 on and goes to the 🔀 一题多变 header. Run after patch_up."""
t = open('template.html', encoding='utf-8').read()

def sub(a, b, n=1):
    global t
    assert t.count(a) == n, (t.count(a), a[:90])
    t = t.replace(a, b)

sub("""        (p.slug ? '<a href="https://leetcode.cn/problems/' + esc(p.slug) + '/" target="_blank" rel="noopener">力扣中文 ↗</a>' : '') + '</span>' +
      '</div>' +""", """        (p.slug ? '<a href="https://leetcode.cn/problems/' + esc(p.slug) + '/" target="_blank" rel="noopener">力扣中文 ↗</a>' : '') + '</span>' +
      '</div>' +
      starSumHTML(p) +""")
sub("function starCount(p){", """/** ⭐ v137: on top of the problem, how many ⭐ cards it has, one chip each */
function starSumHTML(p){
  if (!p || !(p.vary || []).length) return '';
  const vs = p.vary.map((v, k) => [v, 'v' + k]).filter(([v]) => v && v.star), us = (p.up || []).map((u, k) => [u, 'u' + k]).filter(([u]) => u && u.star), ext = (p.up || []).length - us.length, n = vs.length + us.length;
  if (!n) return '<p class="target star-sum none"><span class="tag">⭐ 必刷变形</span><span>0 道：这题的变形题，像的题在大厂都考得不多，先把原题做熟就好</span></p>';
  const chip = ([m, lv]) => { const L = MINI_LV[lv]; return '<button type="button" class="dir-card star-chip" data-dirgo="' + lv + '" title="跳到这张卡">' + (lv[0] === 'u' ? '⭐⬆️ ' : '⭐ ') + L.icon + ' ' + esc(L.name) + '「' + esc(m.title) + '」</button>'; };
  return '<div class="star-sum"><p class="target"><span class="tag">⭐ 必刷变形</span><span>这题有 <b>' + n + '</b> 道面试最可能考的变形题' +
    (us.length ? '（' + vs.length + ' 道 ⭐ 变形 + ' + us.length + ' 道 ⭐⬆️ 升级追问）' : '') + (ext ? '；另有 ' + ext + ' 道 ⬆️ 延伸练习，不算必刷' : '') + '</span>' +
    '<button type="button" class="star-all" title="打开「⭐ 只看面试最可能考的」，跳到一题多变">只看这 ' + n + ' 道 ›</button></p>' +
    '<div class="star-chips">' + vs.map(chip).join('') + us.map(chip).join('') + '</div></div>';
}
if (typeof document !== 'undefined') document.addEventListener('click', e => {
  const b = e.target.closest && e.target.closest('.star-all');
  if (!b) return;
  const go = () => { if (typeof starSet === 'function') starSet(true); const h = $('#detail .vary-h') || $('#detail .vary'); if (h) h.scrollIntoView({block: 'start'}); };
  if (typeof NBM !== 'undefined' && NBM.on) { nbSet(false); setTimeout(go, 150); } else go();
});
function starCount(p){""")
sub(".mini.is-star{border-color:color-mix(in srgb,var(--fuzzy) 55%,var(--line))}",
    ".mini.is-star{border-color:color-mix(in srgb,var(--fuzzy) 55%,var(--line))}"
    ".star-sum{display:grid;gap:6px;margin:6px 0 2px}.star-sum .target{align-items:center;flex-wrap:wrap}.star-sum b{color:var(--fuzzy);font-size:15px}"
    ".star-sum.none span:last-child{color:var(--muted)}"
    ".star-all{margin-left:4px;padding:2px 10px;border:1px solid var(--fuzzy);border-radius:99px;background:var(--surface);color:var(--ink);font:600 12.5px/1.6 var(--sans);cursor:pointer}"
    ".star-all:hover{background:color-mix(in srgb,var(--fuzzy) 14%,var(--surface))}"
    ".star-chips{display:flex;flex-wrap:wrap;gap:6px}.star-chip{border-color:color-mix(in srgb,var(--fuzzy) 60%,var(--line));max-width:100%;overflow-wrap:anywhere}")
open('template.html', 'w', encoding='utf-8').write(t)
print('patched 必刷变形统计')
