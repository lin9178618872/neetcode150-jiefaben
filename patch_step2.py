"""v165 two new steps between 🍼 宝宝题 and 🧩 热身小题 on NeetCode 150 (the user: 「宝宝题跟热身小题跨度太大了…再做一个宝宝题2…内容是原题的
重点句」, then the outline's two steps): p.bb2 = 🍼 宝宝题 2 (a basic skill the original needs) and p.brg = 🌉 过渡题 (the original's
重点句 on its own), both the same card as the baby (miniHTML), drawn between the baby and the warm-up; the ladder on the baby card
becomes ① 🍼 宝宝题 → ② 🍼 宝宝题 2 → ③ 🌉 过渡题 → ④ 🧩 热身小题 → 原题 …, and the warm-up says it is step ④."""
import re
t = open('template.html', encoding='utf-8').read()

def sub(a, b, n=1):
    global t
    assert t.count(a) == n, (t.count(a), a[:90])
    t = t.replace(a, b)

sub("'best', 'stmt', 'why'],", "'best', 'stmt', 'why', 'bb2', 'brg'],")
sub("  mini: {name: '热身小题', icon: '🧩',",
    "  bb2: {name: '宝宝题 2', icon: '🍼', sub: '第 ② 级：再练一个原题要用的基础本事', pad: 'bb2Pad', key: 'bb2.', bridge: '🔗 怎么用到过渡题'},\n"
    "  brg: {name: '过渡题', icon: '🌉', sub: '第 ③ 级：原题的重点句，单独拿出来练', pad: 'brgPad', key: 'brg.', bridge: '🔗 怎么用到热身小题'},\n"
    "  mini: {name: '热身小题', icon: '🧩',")
sub("  mini: {name: 'Warm-up', sub:",
    "  bb2: {name: 'Baby Problem 2', sub: 'Step ②: one more basic skill the original problem needs'},\n"
    "  brg: {name: 'Bridge Problem', sub: 'Step ③: the key line of the original problem, practised on its own'},\n"
    "  mini: {name: 'Warm-up', sub:")
sub("(lv === 'baby' ? p.baby : lv === 'mini' ? p.mini", "(lv === 'baby' ? p.baby : lv === 'bb2' ? p.bb2 : lv === 'brg' ? p.brg : lv === 'mini' ? p.mini")
# drawn between the baby and the warm-up
sub("    miniHTML(p, 'baby') +\n    (m => m ? hideBar('mini'",
    "    miniHTML(p, 'baby') +\n    (p.bb2 ? miniHTML(p, 'bb2') : '') + (p.brg ? miniHTML(p, 'brg') : '') +\n    (m => m ? hideBar('mini'")
# 🎯 the line of the original it practises, on top and in the answer, as the baby has
sub("(lv === 'baby' && m.link ? babyLinkTopHTML(p, m) : '')", "(/^(baby|bb2|brg)$/.test(lv) && m.link ? babyLinkTopHTML(p, m) : '')")
sub("(lv === 'baby' && m.link && m.link.text ?", "(/^(baby|bb2|brg)$/.test(lv) && m.link && m.link.text ?")
# which step it is
sub("bi(lv === 'baby' && m.link ? '第 ① 级：缩小版的原题，只做原题最关键的一步' : lv === 'mini' && p.mid ?",
    "bi(lv === 'baby' && m.link ? '第 ① 级：缩小版的原题，只做原题最关键的一步' : lv === 'mini' && p.brg ? (p.mid ? '第 ④ 级：把前面几招组合起来，会了它，进阶小题就不难' : '第 ④ 级：把前面几招组合起来，会了它，原题就解决一大半') : lv === 'mid' && p.brg ? '第 ⑤ 级：再多走一步，就是原题' : lv === 'mini' && p.mid ?")
sub("'<p class=\"mini-bridge\"><span>' + (lv === 'mini' && p.mid ? '🔗 怎么用到进阶小题' : L.bridge)",
    "'<p class=\"mini-bridge\"><span>' + (lv === 'baby' && p.bb2 ? '🔗 接下来练什么' : lv === 'mini' && p.mid ? '🔗 怎么用到进阶小题' : L.bridge)")
# the ladder on the baby card, numbered from what the problem has
i = t.index('function miniLadder(p){'); j = t.index('\n}\n', i) + 3
t = t[:i] + r"""function miniLadder(p){
  const four = p && p.vary && p.vary.length, st = [['baby', '🍼 宝宝题', true]];       // v165: the steps the problem has, numbered in order
  if (p && p.bb2) st.push(['bb2', '🍼 宝宝题 2', true]);
  if (p && p.brg) st.push(['brg', '🌉 过渡题', true]);
  st.push(['mini', '🧩 热身小题', !!(p && p.mini)]);
  if (p && p.mid) st.push(['mid', '🧗 进阶小题', true]);
  st.push(['sol', '原题', true]);
  if (p && p.vary && p.vary.length > 2) st.push(['v2', '🏢 大厂面试追问', true]);
  if (four) st.push(['vary', '🔀 ' + (p.vary.length > 4 ? '三' : '两') + '道变形题', true]);
  const N = '①②③④⑤⑥⑦⑧⑨';
  return '<div class="mini-steps" aria-label="台阶：' + esc(st.map(s => s[1].replace(/^\S+ /, '')).join(' → ')) + '">' + st.map((s, k) => (k ? '<span class="ms-arr" aria-hidden="true">→</span>' : '') +
    (s[2] ? '<button type="button" class="ms' + (k ? '' : ' on') + '" data-go="' + s[0] + '" title="跳到 ' + esc(s[1]) + '">' + N[k] + ' ' + s[1] + '</button>' : '<span class="ms">' + N[k] + ' ' + s[1] + '</span>')).join('') + '</div>';
}
""" + t[j:]
sub("  const el = k === 'baby' ? $('#detail .mini.lv-baby') :", "  const el = k === 'bb2' || k === 'brg' ? $('#detail .mini.lv-' + k) : k === 'baby' ? $('#detail .mini.lv-baby') :")
sub("($('#detail .tiyi') || $('#detail .sols'));\n  if (el) el.scrollIntoView({behavior: 'smooth', block: 'start'});",
    "($('#detail .tiyi') || $('#detail .sols'));\n  if (el) el.scrollIntoView({block: 'start'});            // v165: straight there (smooth ones fall short over a long way)")
# v167: the cards live in zt/step2.js (build.rb); put back on a problem's details when it is unpacked
sub("  ncBestMerge(p, h);\n", "  ncBestMerge(p, h);\n  ncStep2Merge(p, h);\n")
sub("/** one problem's details, unpacked", r"""/** 🍼🌉 v167: 宝宝题 2 + 过渡题 of a problem, from zt/step2.js */
function ncStep2Merge(p, h){
  const B = window.NC_STEP2, z = B && B.i && B.i[p.id];
  if (!z) return;
  try {
    if (!B.bin) B.bin = ncB64(B.h);
    const c = JSON.parse(NCZ_TD.decode(nczInflate(B.bin.subarray(z[0], z[0] + z[1]), NCZ.dict, z[2])));
    if (c.bb2) h.bb2 = c.bb2;
    if (c.brg) h.brg = c.brg;
  } catch (e) { console.warn('宝宝题 2 / 过渡题的数据没能读出来', e); }
}
/** one problem's details, unpacked""")
open('template.html', 'w', encoding='utf-8').write(t)
print('patched template.html (🍼 宝宝题 2 + 🌉 过渡题)')
