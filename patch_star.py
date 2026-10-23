"""v132 ⭐ 面试最可能考的变形 (the user: 「把这三个主题的变形题面试最高的变形题画出来我看，那样就省时间选择刷哪些了」): build.rb gives
the two best variant cards of each problem m.star = {r, id, t, lv, n} — scored by the REAL company frequency of the site problem
the card is most like (its 🔗 相似的题), since a new card has no record of its own. Each starred card shows a ⭐ line saying so
(and stays visible when folded); the 🔀 一题多变 header gets 「⭐ 只看面试最可能考的 N 道」, which hides every other variant card
(remembered: ls 'starOnly'); the 🧭 box marks the starred cards' buttons. Run after patch_vary6."""
t = open('template.html', encoding='utf-8').read()

def sub(a, b, n=1):
    global t
    assert t.count(a) == n, (t.count(a), a[:90])
    t = t.replace(a, b)

# the card: a class, and the ⭐ line under its header (kept when the card is folded)
sub("""(/^v([235-9]|10)$/.test(lv) ? ' v2-fold' : '') + '" data-lv=""",
    """(/^v([235-9]|10)$/.test(lv) ? ' v2-fold' : '') + (L.vary && m.star ? ' is-star' : '') + '" data-lv=""")
sub("    (L.vary ? dirTagHTML(p, lv) : '') +\n", "    (L.vary ? starHTML(m) : '') +\n    (L.vary ? dirTagHTML(p, lv) : '') +\n")
sub(":not(.dir-tag)", ":not(.dir-tag):not(.v-star)", 8)
# the switch in the 🔀 一题多变 header
sub("""'<div class="vary-h"><h3>🔀 一题多变</h3><span class="vary-sub">""", """'<div class="vary-h"><h3>🔀 一题多变</h3>' + starBtn(p) + '<span class="vary-sub">""")
# the 🧭 box: ⭐ on the starred cards' buttons; going to a card the switch hides turns the switch off first
sub("""跳到这张卡（藏着的话先显示）">' + L.icon + ' ' + esc(L.name)""", """跳到这张卡（藏着的话先显示）">' + (v.star ? '⭐ ' : '') + L.icon + ' ' + esc(L.name)""")
sub("""  const go = () => {
    if (/^v[014]$/.test(lv) && HIDE.vary) { HIDE.vary = false; ls.set('hideVary', false); hideApply(); }""",
    """  const go = () => {
    const tgt = $('#detail .mini.lv-' + lv);
    if (STAR.on && tgt && !tgt.classList.contains('is-star')) starSet(false);
    if (/^v[014]$/.test(lv) && HIDE.vary) { HIDE.vary = false; ls.set('hideVary', false); hideApply(); }""")
sub("k === 'vary' ? ($('#detail .hb-vary') || $('#detail .vary'))", "k === 'vary' ? ((!STAR.on && $('#detail .hb-vary')) || $('#detail .vary'))")
sub("/** 🔗 the site problems most like this card (m.sim), each a link: list · number · name — why */", """/** ⭐ v132: the two variant cards of a problem most likely in an interview (m.star from build.rb: the company frequency of the
    site problem the card is most like); the switch shows only them */
const STAR = {on: ls.get('starOnly', false) === true};
function starHTML(m){
  const s = m.star;
  if (!s) return '';
  return '<p class="v-star" title="这张卡是新题，自己没有考频记录：按它最像的网站题目在大厂的真实考频（LeetCode 公司标签）估的">' +
    '<b>⭐ 面试最可能考的变形' + (s.up ? ' · 升级追问' : ' · 第 ' + s.r + ' 道') + '</b><span>和「' + esc(s.t) + '」很像，那道题在大厂' + FQ_LV[s.lv] + (s.n ? '（最近半年 ' + s.n + ' 家考过）' : '') + '</span></p>';
}
function starCount(p){ return ((p && p.vary) || []).filter(v => v && v.star).length; }
function starLabel(p){ return STAR.on ? '显示全部 ' + ((p && p.vary) || []).length + ' 道变形题' : '⭐ 只看面试最可能考的 ' + starCount(p) + ' 道'; }
function starBtn(p){
  return starCount(p) ? '<button type="button" class="star-b" aria-pressed="' + STAR.on + '" title="只留下 ⭐ 的变形题（按它们最像的题在大厂的考频挑的），别的先藏起来；再按一下全部显示">' + starLabel(p) + '</button>' : '';
}
function starSet(on){
  STAR.on = on; ls.set('starOnly', on);
  document.documentElement.classList.toggle('star-only', on);
  const p = typeof curP === 'function' ? curP() : null;
  document.querySelectorAll('.star-b').forEach(b => { b.textContent = starLabel(p); b.setAttribute('aria-pressed', String(on)); });
}
if (typeof document !== 'undefined') {
  document.documentElement.classList.toggle('star-only', STAR.on);
  document.addEventListener('click', e => {
    const b = e.target.closest && e.target.closest('.star-b');
    if (b) starSet(!STAR.on);
  });
}
/** 🔗 the site problems most like this card (m.sim), each a link: list · number · name — why */""")
sub(".vary6-h b{font-size:15px}.vary6-h span{font-size:12.5px;color:var(--muted)}",
    ".vary6-h b{font-size:15px}.vary6-h span{font-size:12.5px;color:var(--muted)}"
    ".v-star{display:flex;flex-wrap:wrap;align-items:baseline;gap:2px 10px;margin:0;padding:6px 12px;border:1px solid color-mix(in srgb,var(--fuzzy) 50%,var(--line));border-radius:8px;background:color-mix(in srgb,var(--fuzzy) 12%,var(--surface));font-size:13px;line-height:1.6}"
    ".v-star b{color:var(--ink);font-size:13.5px}.v-star span{color:var(--muted);min-width:0;overflow-wrap:anywhere}"
    ".mini.is-star{border-color:color-mix(in srgb,var(--fuzzy) 55%,var(--line))}"
    ".star-b{padding:3px 12px;border:1px solid var(--fuzzy);border-radius:99px;background:var(--surface);color:var(--ink);font:600 13px/1.5 var(--sans);cursor:pointer}"
    ".star-b[aria-pressed=\"true\"]{background:color-mix(in srgb,var(--fuzzy) 18%,var(--surface))}"
    "html.star-only #detail .vary .mini:not(.is-star),html.star-only #detail .vary .hb-vary,html.star-only #detail .vary .vary6-h{display:none}"
    "html.star-only #detail .vary .mini.is-star{display:grid}")
open('template.html', 'w', encoding='utf-8').write(t)
print('patched 面试最可能考的变形')
