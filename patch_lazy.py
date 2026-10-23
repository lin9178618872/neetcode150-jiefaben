"""📦 v83 — the user asked for a page that opens faster and uses less memory. Until now the page unpacked every problem
(30 MB of JSON) when it opened and kept all of it. Now build.rb packs each problem's details on their own (vary, mini, ti,
baby, sum; per solution ex, tr, sk, idea — raw DEFLATE with the shared dictionary zdict.bin) into #nc-heavy, and #nc-data
keeps only the small part (names, lists, search, 考频, 知识点, key lines). vivid_lazy.js turns every detail into a getter
that unpacks its problem on first read, so no other code changes; the open problem and the last 12 stay unpacked.
The 🏢 大厂真题 data files carry both parts too ({l, h}); an older file (one string) is still read the old way.
After reading, the data blocks' text is dropped. Run after patch_ztlist.py (last)."""
t = open('template.html', encoding='utf-8').read()

def sub(a, b):
    global t
    assert t.count(a) == 1, (t.count(a), a[:80])
    t = t.replace(a, b)

sub('<script type="text/plain" id="nc-data" data-z="gzip">__DATA__</script>',
    '<script type="text/plain" id="nc-data" data-z="gzip">__DATA__</script>\n'
    '<script type="text/plain" id="nc-heavy">__HEAVY__</script>\n'
    '<script type="text/plain" id="nc-zdict">__ZDICT__</script>')
# the unpacking code, before the page's own start
sub("/** a gzip + base64 string (a 🏢 大厂真题 data file) unpacked */\nasync function ncUnzip(b64){\n"
    "  const bin = atob(b64), bytes = new Uint8Array(bin.length);\n"
    "  for (let i = 0; i < bin.length; i++) bytes[i] = bin.charCodeAt(i);\n"
    "  return new Response(new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'))).text();\n}\n",
    open('vivid_lazy.js', encoding='utf-8').read() +
    "/** a gzip + base64 string (a 🏢 大厂真题 data file) unpacked */\nasync function ncUnzip(b64){\n"
    "  return new Response(new Blob([ncB64(b64)]).stream().pipeThrough(new DecompressionStream('gzip'))).text();\n}\n")
sub("""const DATA = JSON.parse(await ncText('nc-data'));
{ // 🏢 大厂真题: the fourth list comes in its own files (zt/zt-<batch>.js → window.NC_PARTS), in its own order
  const zt = [];
  for (const b64 of (window.NC_PARTS || [])) {
    try { zt.push(...JSON.parse(await ncUnzip(b64))); } catch (e) { console.warn('大厂真题的一个数据文件没能读出来', e); }
  }
  zt.sort((a, b) => a.zo - b.zo).forEach(p => DATA.push(p));
}""", """const DATA = JSON.parse(await ncText('nc-data'));
{ // 📦 each problem's details stay packed until that problem is opened (vivid_lazy.js); the texts read are dropped
  const hv = document.getElementById('nc-heavy'), zd = document.getElementById('nc-zdict');
  if (zd && zd.textContent.trim()) NCZ.dict = ncB64(zd.textContent.trim());
  if (hv && hv.textContent.trim()) ncLazy(DATA, ncB64(hv.textContent.trim()));
  [hv, zd, document.getElementById('nc-data')].forEach(el => { if (el) el.textContent = ''; });
}
{ // 🏢 大厂真题: the fourth list comes in its own files (zt/zt-<batch>.js → window.NC_PARTS), in its own order
  const zt = [];
  for (const part of (window.NC_PARTS || [])) {
    try {
      if (typeof part === 'string') zt.push(...JSON.parse(await ncUnzip(part)));     // an older data file: all of it at once
      else zt.push(...ncLazy(JSON.parse(await ncUnzip(part.l)), ncB64(part.h)));
    } catch (e) { console.warn('大厂真题的一个数据文件没能读出来', e); }
  }
  window.NC_PARTS = [];
  zt.sort((a, b) => a.zo - b.zo).forEach(p => DATA.push(p));
}""")
# the open problem's details are never dropped from the unpacked ones
sub("  const p = curP(); if (!p) return;\n  const sols = solsFor(p);\n  if (S.sol >= sols.length) S.sol = 0;\n  const cats = ALL_CATS[p.src] || CATS;",
    "  const p = curP(); if (!p) return;\n  NCZ.pin = p;\n  const sols = solsFor(p);\n  if (S.sol >= sols.length) S.sol = 0;\n  const cats = ALL_CATS[p.src] || CATS;")
open('template.html', 'w', encoding='utf-8').write(t)
print('patched 📦 packed details, unpacked when opened; template bytes', len(t.encode('utf-8')))
