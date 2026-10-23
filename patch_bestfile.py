"""v148: the 🏆 answers of the NeetCode 150 / 代码随想录 problems and their cards come from zt/best.js (window.NC_BEST = {i: {id:
[offset, packed length, length]}, h: base64}), packed like the page's details (build.rb): when a problem's details are unpacked
(ncDetails), its answers are unpacked too and put on the problem (best) and on its cards (vary[k].best / up[k].best).
Run after patch_cbest."""
t = open('template.html', encoding='utf-8').read()

def sub(a, b, n=1):
    global t
    assert t.count(a) == n, (t.count(a), a[:90])
    t = t.replace(a, b)

sub("""  h = JSON.parse(NCZ_TD.decode(nczInflate(p._zb.subarray(z[0], z[0] + z[1]), NCZ.dict, z[2])));
""", """  h = JSON.parse(NCZ_TD.decode(nczInflate(p._zb.subarray(z[0], z[0] + z[1]), NCZ.dict, z[2])));
  ncBestMerge(p, h);
""")
sub("const NCZ_TD = new TextDecoder();", """const NCZ_TD = new TextDecoder();
/** 🏆 v148: a problem's 🏆 answers, from zt/best.js, put on its details (the problem's own, and each card's) */
function ncBestMerge(p, h){
  const B = window.NC_BEST, z = B && B.i && B.i[p.id];
  if (!z) return;
  try {
    if (!B.bin) B.bin = ncB64(B.h);
    const b = JSON.parse(NCZ_TD.decode(nczInflate(B.bin.subarray(z[0], z[0] + z[1]), NCZ.dict, z[2])));
    if (b.best) h.best = b.best;
    Object.keys(b.cards || {}).forEach(lv => { const arr = lv[0] === 'u' ? h.up : h.vary, m = arr && arr[+lv.slice(1)]; if (m) m.best = b.cards[lv]; });
  } catch (e) { console.warn('最优解的数据没能读出来', e); }
}""")
open('template.html', 'w', encoding='utf-8').write(t)
print('patched 最优解数据文件')
