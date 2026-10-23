"""🏢 大厂考频 (v79, the user asked how often the big companies ask each problem, and chose the overseas ones): a row under each
problem's tags — a 5-bar meter + 超高频 / 高频 / 常考 / 偶尔考 / 以前考过 / 没有记录, how many of the 15 big overseas companies asked it
in the last half year, their heat chips, and 看每家 (folded; remembered) with every company's heat, when it was last asked,
the other companies and where the numbers come from; 🔥N beside each problem in the list; a 考频 filter. Code: vivid_freq.js +
vivid_freq.css; data: p.fq from freq/freq.json (freq/build_freq.py: LeetCode's company tags as collected by
github.com/liquidslr/leetcode-company-wise-problems; build.rb attaches it). Run after patch_pyrun.py, before patch_zip.py."""
import json

t = open('template.html', encoding='utf-8').read()

def sub(a, b):
    global t
    assert t.count(a) == 1, (t.count(a), a[:80])
    t = t.replace(a, b)

meta = json.load(open('freq/freq.json', encoding='utf-8'))['meta']
js = open('vivid_freq.js', encoding='utf-8').read().replace('__FQ_META__', json.dumps(meta, ensure_ascii=False))
sub("function buildSteps(s){", js + "function buildSteps(s){")
sub("/* ---------- 右边的解析：荧光笔底色 ---------- */\n", open('vivid_freq.css', encoding='utf-8').read() + "/* ---------- 右边的解析：荧光笔底色 ---------- */\n")
# the 考频 filter
sub("  f: {q: '', status: 'all', diff: 'all', lang: 'all'},", "  f: {q: '', status: 'all', diff: 'all', lang: 'all', fq: 'all'},")
sub("  if (f.diff !== 'all' && p.diff !== f.diff) return false;",
    "  if (f.diff !== 'all' && p.diff !== f.diff) return false;\n  if (f.fq && f.fq !== 'all' && !fqOk(p, f.fq)) return false;")
sub('<div class="chips" id="fDiff" role="group" aria-label="按难度筛选"></div>',
    '<div class="chips" id="fDiff" role="group" aria-label="按难度筛选"></div>\n        <div class="chips" id="fFreq" role="group" aria-label="按大厂考频筛选"></div>')
sub("  chipGroup($('#fDiff'), '难度', 'diff', [{v:'all',html:'全部'},{v:'Easy',html:'简单'},{v:'Medium',html:'中等'},{v:'Hard',html:'困难'}]);",
    "  chipGroup($('#fDiff'), '难度', 'diff', [{v:'all',html:'全部'},{v:'Easy',html:'简单'},{v:'Medium',html:'中等'},{v:'Hard',html:'困难'}]);\n"
    "  const ff = $('#fFreq'); if (ff) ff.innerHTML = fqFilterHTML();")
# 🔥N in the list, the row on the problem page, 🔊
sub("'<span class=\"meta\"><span class=\"dl d-' + p.diff", "'<span class=\"meta\">' + fqMini(p) + '<span class=\"dl d-' + p.diff")
sub("      '</div>' +\n      tiyiHTML(p) +", "      '</div>' +\n      fqHTML(p) +\n      tiyiHTML(p) +")
sub("  if (kind === 'kp') return kpParts(btn);", "  if (kind === 'kp') return kpParts(btn);\n  if (kind === 'fq') return fqParts(btn);")
open('template.html', 'w', encoding='utf-8').write(t)
print('patched 🏢 大厂考频; template bytes', len(t.encode('utf-8')))
