"""v187 「新手写法」 tab (build.rb appends tiyi/nbsol/<id>.json to p.sols as {nb: 1, ref: true}, no date → the last tab): its tab says
「PY 新手写法 / 拆开写」, its line says what it is, the nc 「我的解法 N 份」 count and 「第 N 版」 numbers leave it out, 💬 问 Claude names it.
Runs after patch_readmode, before patch_fontsize."""
t = open('template.html', encoding='utf-8').read()

def sub(a, b, n=1):
    global t
    assert t.count(a) == n, (t.count(a), a[:90])
    t = t.replace(a, b)

sub("'<h3>我的解法<span>' + sols.length + ' 份</span></h3>'", "'<h3>我的解法<span>' + sols.filter(x => !x.nb).length + ' 份</span></h3>'")
sub("(p.src === 'nc' && !s.ref ? (i === 0 ? '最新' : '第 ' + (sols.length - i) + ' 版') : '参考解法') + '</span>' +",
    "(s.nb ? '新手写法' : p.src === 'nc' && !s.ref ? (i === 0 ? '最新' : '第 ' + (sols.filter(x => !x.nb).length - i) + ' 版') : '参考解法') + '</span>' +")
sub("'<span class=\"l2\">' + (p.src === 'nc' && !s.ref ? s.d2",
    "'<span class=\"l2\">' + (s.nb ? '拆开写' : p.src === 'nc' && !s.ref ? s.d2")
sub("(s.d ? '<span>' + (s.d === s.d2 ? s.d + ' 提交' : s.d + ' 首次 · ' + s.d2 + ' 最近') + '</span>' : '<span>参考解法</span>') +",
    "(s.nb ? '<span class=\"nb-note\">新手写法：和第一个标签是同一个解法，只把「一行塞好几件事」的写法拆成了普通的几行</span>' : s.d ? '<span>' + (s.d === s.d2 ? s.d + ' 提交' : s.d + ' 首次 · ' + s.d2 + ' 最近') + '</span>' : '<span>参考解法</span>') +")
sub("  if (p.src !== 'nc' || s.ref) return lang + ' 参考解法';\n  return i < 0 ? lang + ' 解法' : lang + ' ' + (i === 0 ? '最新' : '第 ' + (sols.length - i) + ' 版');",
    "  if (s.nb) return lang + ' 新手写法';\n  if (p.src !== 'nc' || s.ref) return lang + ' 参考解法';\n  return i < 0 ? lang + ' 解法' : lang + ' ' + (i === 0 ? '最新' : '第 ' + (sols.filter(x => !x.nb).length - i) + ' 版');")
sub("'【学生当前看的这份解法】' + LANG_CN[s.l] + '，最近一次提交于 ' + s.d2,",
    "'【学生当前看的这份解法】' + LANG_CN[s.l] + (s.nb ? '，新手写法（第一个解法把一行塞好几件事的写法拆开写的版本）' : '，最近一次提交于 ' + s.d2),")
sub("function solLabel(s, i){ return LANG_CN[s.l] + ' · ' + (i === 0 ? '最新版' : s.d2); }",
    "function solLabel(s, i){ return LANG_CN[s.l] + ' · ' + (s.nb ? '新手写法' : i === 0 ? '最新版' : s.d2); }")
CSS = """/* ---------- v187 新手写法 tab ---------- */
.sm-info .nb-note{color:var(--accent);font-weight:600}
"""
sub('/* ---------- 入门基础 ---------- */\n.bs{display:none;', CSS + '/* ---------- 入门基础 ---------- */\n.bs{display:none;')
open('template.html', 'w', encoding='utf-8').write(t)
print('patch_nbsol: 新手写法 tab')
