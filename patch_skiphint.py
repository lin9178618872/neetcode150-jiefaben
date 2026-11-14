"""v184 💡 热身小题要不要做 (the user: 「好，加上热身小题可以跳过的提示吧」). Under the ③ 🌉 过渡题, right above 「显示 🧩 热身小题」, one line
says whether the warm-up is worth doing for THIS problem, from tiyi/skipmini.json {id: [tier, add, n]} (tiyi/skipmini.py: of the
original's n counted lines, `add` appear in the 🧩 热身小题 but not in the 🌉 过渡题): skip < 10 %, try 10–30 %, do ≥ 30 %.
Only problems with a 过渡题 (nc / carl / ext). Runs after patch_step2 / patch_minihide, before patch_secvis (which lists it as
「💡 热身小题要不要做」)."""
import json
t = open('template.html', encoding='utf-8').read()

def sub(a, b, n=1):
    global t
    assert t.count(a) == n, (t.count(a), a[:90])
    t = t.replace(a, b)

data = json.load(open('tiyi/skipmini.json', encoding='utf-8'))
T = {'skip': 'sk', 'try': 'tr', 'do': 'do'}
packed = {k: T[v[0]] + str(v[1]) + '/' + str(v[2]) for k, v in data.items()}

CSS = """/* ---------- v184 💡 热身小题要不要做 ---------- */
.skip-hint{display:flex;flex-wrap:wrap;align-items:baseline;gap:4px 10px;max-width:880px;min-width:0;padding:9px 14px;border:1px solid var(--line);border-left:4px solid var(--sk-c,var(--accent));border-radius:10px;background:var(--surface);font-size:14px;line-height:1.7;color:var(--ink)}
.skip-hint b{font-weight:700;white-space:nowrap}
.skip-hint .sk-n{font-size:12.5px;color:var(--muted)}
.skip-hint.sk-skip{--sk-c:var(--got)}
.skip-hint.sk-try{--sk-c:var(--fuzzy)}
.skip-hint.sk-do{--sk-c:var(--forgot)}
"""
sub('/* ---------- 入门基础 ---------- */\n.bs{display:none;', CSS + '/* ---------- 入门基础 ---------- */\n.bs{display:none;')

JS = ("const SKIP_MINI = " + json.dumps(packed, ensure_ascii=False, separators=(',', ':')) + ";\n"
"/** v184 the line under the 🌉 过渡题: can the 🧩 热身小题 be skipped on this problem? */\n"
"function skipHintHTML(p){\n"
"  const v = p && p.brg && SKIP_MINI[p.id]; if (!v) return '';\n"
"  const m = /^(sk|tr|do)(\\d+)\\/(\\d+)$/.exec(v); if (!m) return '';\n"
"  const a = +m[2], n = +m[3];\n"
"  const said = m[1] === 'sk'\n"
"    ? ['skip', '可以跳过', '热身小题差不多没有比过渡题多练原题的代码，做完过渡题就直接写原题吧。', a ? '原题 ' + n + ' 行里只多练了 ' + a + ' 行' : '原题 ' + n + ' 行里一行也没多练']\n"
"    : m[1] === 'tr'\n"
"    ? ['try', '先试原题', '先试着直接写原题；写不出来，再打开热身小题补上中间那一段。', '热身小题比过渡题多练原题 ' + n + ' 行里的 ' + a + ' 行']\n"
"    : ['do', '建议先做', '原题有一大块只在热身小题里练到，过渡题没练过，先做热身小题再写原题。', '原题 ' + n + ' 行里有 ' + a + ' 行只在热身小题里']\n"
"  return '<div class=\"skip-hint sk-' + said[0] + '\"><b>💡 热身小题：' + said[1] + '</b><span>' + said[2] + '</span><span class=\"sk-n\">' + said[3] + '</span></div>';\n"
"}\n")
sub("function hideBar(k, note){", JS + "function hideBar(k, note){")
sub("(p.bb2 ? miniHTML(p, 'bb2') : '') + (p.brg ? miniHTML(p, 'brg') : '') +",
    "(p.bb2 ? miniHTML(p, 'bb2') : '') + (p.brg ? miniHTML(p, 'brg') : '') + skipHintHTML(p) +")
open('template.html', 'w', encoding='utf-8').write(t)
print('patch_skiphint: 💡 热身小题要不要做 on %d problems' % len(packed))
