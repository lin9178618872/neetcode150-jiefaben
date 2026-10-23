"""🏢 大厂真题 (v81; the user asked for the US big companies' SDE interview questions of the last two years and chose a page):
a page like 问答本 — #/zhenti (or #/zhenti/<Company>) — with the 15 big overseas companies (or all 15 together), time windows
30 天 / 3 个月 / 半年 / 近两年 / 全部, filters (难度, 网站里有 / 还没收录, 🔒 会员题, search), most asked first; problems on the site open
their page, the others link to LeetCode / 力扣. Header link 🏢 大厂真题 (and the phone menu); the 考频 table links to it.
Code: vivid_zhenti.js + vivid_zhenti.css; data: #nc-zt (gzip) from freq/zhenti.json (freq/build_zhenti.py; build.rb fills
__ZT__). Run after patch_sigfix.py."""
t = open('template.html', encoding='utf-8').read()

def sub(a, b):
    global t
    assert t.count(a) == 1, (t.count(a), a[:80])
    t = t.replace(a, b)

sub("function buildSteps(s){", open('vivid_zhenti.js', encoding='utf-8').read() + "function buildSteps(s){")
sub("/* ---------- 右边的解析：荧光笔底色 ---------- */\n", open('vivid_zhenti.css', encoding='utf-8').read() + "/* ---------- 右边的解析：荧光笔底色 ---------- */\n")
sub('<a class="bs-link" href="#/basics" id="bsLink">入门基础</a>',
    '<a class="bs-link" href="#/basics" id="bsLink">入门基础</a>\n      <a class="zt-link" href="#/zhenti" id="ztLink">🏢 大厂真题</a>')
sub('<main class="bs" id="bs" aria-label="入门基础"></main>', '<main class="bs" id="bs" aria-label="入门基础"></main>\n  <main class="zt" id="zt" aria-label="大厂真题"></main>')
sub('<script type="application/json" id="nc-kp">__KP__</script>', '<script type="application/json" id="nc-kp">__KP__</script>\n<script type="text/plain" id="nc-zt" data-z="gzip">__ZT__</script>')
sub("  if (id === 'notebook') {", """  if (id === 'zhenti' || id.startsWith('zhenti/')) {
    app.dataset.view = 'zhenti';
    const co = id.split('/')[1];
    if (co && (co === 'all' || FQ_META.big.includes(co))) { ZT.co = co; ls.set('ztCo', co); }
    if (!S.cur) { const last = ls.get('last', null); S.cur = byId.has(last) ? last : DATA[0].id; }
    renderZhenti();
    $('#zt').scrollTop = 0; window.scrollTo(0, 0);
    mobBars();
    return;
  }
  if (id === 'notebook') {""")
sub("view === 'notebook' ? '<b>问答本</b>' :", "view === 'notebook' ? '<b>问答本</b>' : view === 'zhenti' ? '<b>大厂真题</b>' :")
sub("""    '<a class="mm-row" href="#/basics">📚 入门基础</a>' +""", """    '<a class="mm-row" href="#/basics">📚 入门基础</a>' +
    '<a class="mm-row" href="#/zhenti">🏢 大厂真题</a>' +""")
sub("""  if ($('#app').dataset.view === 'notebook') { if (k === '/') { const q = $('#nbQ'); if (q) { q.focus(); e.preventDefault(); } } return; }""",
    """  if ($('#app').dataset.view === 'notebook') { if (k === '/') { const q = $('#nbQ'); if (q) { q.focus(); e.preventDefault(); } } return; }
  if ($('#app').dataset.view === 'zhenti') { if (k === '/') { const q = $('#ztQ'); if (q) { q.focus(); e.preventDefault(); } } return; }""")
open('template.html', 'w', encoding='utf-8').write(t)
print('patched 🏢 大厂真题; template bytes', len(t.encode('utf-8')))
