"""v212 💡 好懂版 tab (build.rb appends tiyi/easysol/<id>.json to p.sols as {ez: 1, ref: true}, no date → after the dated tabs, before
新手写法): tab 「PY 💡 好懂版 / 先看这个」, its line 「💡 好懂版：思路最直接，先学会它。比第一个标签慢一些——<vs>」, and on the other
tabs of such a problem a line 「💡 这题的解法比较巧，可以先看好懂版 [去看好懂版]」. Counts / version numbers leave it out like 新手写法.
Runs after patch_nbsol (whose strings it extends), before patch_fontsize."""
t = open('template.html', encoding='utf-8').read()

def sub(a, b, n=1):
    global t
    assert t.count(a) == n, (t.count(a), a[:90])
    t = t.replace(a, b)

t = t.replace("x => !x.nb)", "x => !x.nb && !x.ez)")
sub("(s.nb ? '新手写法' : p.src === 'nc' && !s.ref ?", "(s.ez ? '💡 好懂版' : s.nb ? '新手写法' : p.src === 'nc' && !s.ref ?")
sub("'<span class=\"l2\">' + (s.nb ? '拆开写' :", "'<span class=\"l2\">' + (s.ez ? '先看这个' : s.nb ? '拆开写' :")
sub("    (s.nb ? '<span class=\"nb-note\">新手写法：",
    "    (!s.ez && sols.some(x => x.ez) ? '<span class=\"nb-note ez-hint\">💡 这题的解法比较巧，可以先看「好懂版」<button type=\"button\" class=\"ez-go\">去看好懂版 →</button></span>' : '') +\n"
    "    (s.ez ? '<span class=\"nb-note\">💡 好懂版：思路最直接，先把它学会。和第一个标签比：' + esc(s.vs || '') + '</span>' : s.nb ? '<span class=\"nb-note\">新手写法：")
sub("  if (s.nb) return lang + ' 新手写法';", "  if (s.ez) return lang + ' 好懂版';\n  if (s.nb) return lang + ' 新手写法';")
sub("(s.nb ? '，新手写法（第一个解法把一行塞好几件事的写法拆开写的版本）' :",
    "(s.ez ? '，好懂版（比第一个解法慢、但思路最直接的写法）' : s.nb ? '，新手写法（第一个解法把一行塞好几件事的写法拆开写的版本）' :")
sub("function solLabel(s, i){ return LANG_CN[s.l] + ' · ' + (s.nb ? '新手写法' :", "function solLabel(s, i){ return LANG_CN[s.l] + ' · ' + (s.ez ? '好懂版' : s.nb ? '新手写法' :")
sub("/* ---------- 入门基础 ---------- */\n.bs{display:none;", """/* ---------- v212 💡 好懂版 ---------- */
.ez-hint{display:inline-flex;flex-wrap:wrap;align-items:center;gap:6px}
.ez-go{border:1px solid var(--accent);background:var(--accent-soft,var(--surface));color:var(--accent);border-radius:999px;padding:0 10px;font:600 12.5px/1.8 var(--sans);cursor:pointer}
/* ---------- 入门基础 ---------- */
.bs{display:none;""")
sub("/* ---------- v210 📈 学习计划 (patch_studyplan.py) ---------- */", """/* ---------- v212 💡 好懂版 (patch_easysol.py) ---------- */
if (typeof document !== 'undefined') document.addEventListener('click', e => {
  if (!e.target.closest || !e.target.closest('.ez-go')) return;
  const tab = [...document.querySelectorAll('#tabs .tab')].find(x => /好懂版/.test(x.textContent));
  if (tab) { tab.click(); const c = document.getElementById('codeWrap') || tab; c.scrollIntoView({block: 'start'}); }
});
/* ---------- v210 📈 学习计划 (patch_studyplan.py) ---------- */""")
# a 好懂版 has its own short 白话 per line (s.short): lines with the same text (two `for i in range(n):`) each keep theirs
sub("(s.ex[i] ? noteShortHTML('s', ln, i) : '')", "(s.ex[i] ? (Array.isArray(s.short) && s.short[i] ? '<span class=\"ex-short\">' + fmtEx(s.short[i]) + '</span>' : noteShortHTML('s', ln, i)) : '')")
sub("function animShort(sol, n){\n  try {", "function animShort(sol, n){\n  if (sol && Array.isArray(sol.short) && n > 0 && sol.short[n - 1]) return sol.short[n - 1];\n  try {")
open('template.html', 'w', encoding='utf-8').write(t)
print('patch_easysol: 💡 好懂版 tab')
