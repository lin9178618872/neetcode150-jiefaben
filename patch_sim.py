"""v127 🔗 网站上相似的题 (the user: 「麻烦你给我写出这些一题多变跟大厂追问的题目跟你这个网站其他哪些题目相似」, on each card): at the bottom
of every 🔀 变式 / 🏢 大厂面试追问 card, the 1–3 site problems most like that card (m.sim = [{id, why}], tiyi/sim/<id>.json),
each a link with its list and a short 「像在哪里」. Run after patch_plain."""
t = open('template.html', encoding='utf-8').read()

def sub(a, b, n=1):
    global t
    assert t.count(a) == n, (t.count(a), a[:90])
    t = t.replace(a, b)

sub("""    '<div class="ma-host" hidden></div>' +
  '</section>';
}
function miniParts(btn){""",
    """    (L.vary ? simHTML(m) : '') +
    '<div class="ma-host" hidden></div>' +
  '</section>';
}
/** 🔗 the site problems most like this card (m.sim), each a link: list · number · name — why */
const SIM_SRC = {nc: 'NeetCode 150', carl: '代码随想录', ext: '接着刷', zt: '大厂真题'};
function simHTML(m){
  const xs = (m.sim || []).filter(x => byId.has(x.id));
  if (!xs.length) return '';
  return '<div class="mini-sim"><b>🔗 网站上相似的题</b><ul>' + xs.map(x => {
    const q = byId.get(x.id);
    return '<li><a href="#/' + esc(q.id) + '">' + (q.n ? esc(q.n) + '. ' : '') + esc(q.name) + (q.cn ? ' <span class="sim-cn">' + esc(q.cn) + '</span>' : '') + '</a>' +
      '<span class="sim-src">' + (SIM_SRC[q.src] || '') + '</span><span class="sim-why">' + fmtEx(x.why) + '</span></li>';
  }).join('') + '</ul></div>';
}
function miniParts(btn){""")
sub(".mini-plain{margin:10px 0 4px;",
    ".mini-sim{display:grid;gap:6px;margin-top:4px;padding:10px 12px;border-top:1px dashed var(--line)}"
    ".mini-sim>b{font-size:13px;color:var(--muted)}"
    ".mini-sim ul{display:grid;gap:6px;margin:0;padding:0;list-style:none}"
    ".mini-sim li{display:flex;flex-wrap:wrap;align-items:baseline;gap:2px 8px;font-size:14px;line-height:1.6}"
    ".mini-sim a{color:var(--accent);font-weight:600;text-decoration:none}.mini-sim a:hover{text-decoration:underline}"
    ".sim-cn{font-weight:400;color:var(--muted)}"
    ".sim-src{font-size:11.5px;color:var(--faint);border:1px solid var(--line);border-radius:4px;padding:0 5px}"
    ".sim-why{flex:1 1 100%;font-size:13px;color:var(--ink)}"
    ".mini-plain{margin:10px 0 4px;")
open('template.html', 'w', encoding='utf-8').write(t)
print('patched 相似的题')
