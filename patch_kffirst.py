"""v114 ⭐ 第一次学先自己做 (the user agreed): on a problem not rated yet, the ⭐ 先看关键的几行 block starts folded and its
title row shows only the 口诀 (s.keysum) plus 「先自己做宝宝题和热身小题，做完再点开对答案」; once opened on that problem it
stays open for the visit (KF_OPEN), and a rated problem (review) shows it open as before. 先遮住代码 keeps its own fold.
Run after patch_layout."""
t = open('template.html', encoding='utf-8').read()

def sub(a, b):
    global t
    assert t.count(a) == 1, (t.count(a), a[:80])
    t = t.replace(a, b)

sub("  const lines = s.c.split('\\n'), ex = s.ex || [], hide = S.drill || (S.recall && !S.revealed);\n",
    "  const lines = s.c.split('\\n'), ex = s.ex || [], hide = S.drill || (S.recall && !S.revealed);\n"
    "  const first = !hide && statusOf(p.id) === 'new' && !KF_OPEN.has(p.id);   // 第一次学：先自己做，再点开对答案\n")
sub("  return '<details class=\"keyfirst\"' + (hide ? '' : ' open') + '><summary class=\"kf-h\"><span class=\"tag\">⭐ 先看关键的几行</span>' +\n"
    "      '<span class=\"kf-sub\">' + (hide ? '代码先遮住了，点开再看' :",
    "  return '<details class=\"keyfirst' + (first ? ' kf-first' : '') + '\"' + (hide || first ? '' : ' open') + ' data-id=\"' + esc(p.id) + '\"><summary class=\"kf-h\"><span class=\"tag\">⭐ ' + (first ? '这题的口诀' : '先看关键的几行') + '</span>' +\n"
    "      (first ? (s.keysum ? '<span class=\"kf-kj\">' + fmtEx(s.keysum) + '</span>' : '') +\n"
    "        '<span class=\"kf-sub kf-1st\">第一次学：先自己做下面的宝宝题和热身小题，做完再点开对答案（' + s.key.length + ' 行关键代码）</span>' :\n"
    "      '<span class=\"kf-sub\">' + (hide ? '代码先遮住了，点开再看' :")
# the 口诀 line closes the span the old branch opened
sub("每行的「🛠️ 用法和例子」点开看') + '</span></summary>' +",
    "每行的「🛠️ 用法和例子」点开看') + '</span>') + '</summary>' +")
sub("function keyFirstHTML(p){\n", "const KF_OPEN = new Set();\nfunction keyFirstHTML(p){\n")
# opening it once (by hand, or by 「⭐ 跳上去看」 / the 关键 chip) keeps it open on that problem
sub("  document.addEventListener('toggle', e => { if (e.target && e.target.classList && e.target.classList.contains('tinfo')) ls.set('tinfoOpen', e.target.open); }, true);\n",
    "  document.addEventListener('toggle', e => { if (e.target && e.target.classList && e.target.classList.contains('tinfo')) ls.set('tinfoOpen', e.target.open); }, true);\n"
    "  document.addEventListener('toggle', e => { const d = e.target; if (d && d.classList && d.classList.contains('keyfirst') && d.open && d.dataset.id) KF_OPEN.add(d.dataset.id); }, true);\n")
css = (".kf-kj{flex:1 1 100%;font:600 15px/1.7 var(--sans);color:var(--ink)}.kf-kj code{font:600 13px/1.4 var(--mono);background:var(--code-line);padding:1px 5px;border-radius:4px;overflow-wrap:anywhere}"
       ".keyfirst.kf-first[open] .kf-kj,.keyfirst.kf-first[open] .kf-1st{display:none}"
       ".kf-1st{color:var(--key)}")
sub(".kf-from{margin:0;font-size:12px;color:var(--faint)}", ".kf-from{margin:0;font-size:12px;color:var(--faint)}" + css)
open('template.html', 'w', encoding='utf-8').write(t)
print('patched ⭐ first-study fold')
