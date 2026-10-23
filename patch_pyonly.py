"""纯 Python (the user asked for a Python-only site): build.rb leaves the Java versions out and gives the one problem solved only
in Java a Python reference solution marked "ref". Here: no 语言 filter row when every solution is Python; a NeetCode problem
whose solutions are all references says 参考解法 (Claude 写的 Python 版) instead of 我的解法, its tab says 参考解法, and the
「N 份通过解法」 count and date range skip references. Run after patch_tidy.py."""
t = open('template.html', encoding='utf-8').read()

def sub(a, b):
    global t
    assert t.count(a) == 1, (t.count(a), a[:80])
    t = t.replace(a, b)

sub("p.sols.forEach(s => { if (p.src === 'nc') { totalSols++;", "p.sols.forEach(s => { if (p.src === 'nc' && !s.ref) { totalSols++;")
sub("""  chipGroup($('#fLang'), '语言', 'lang', [{v:'all',html:'全部'},{v:'py',html:'Python'},{v:'java',html:'Java'}]);""",
    """  if (DATA.some(p => p.sols.some(s => s.l !== 'py'))) chipGroup($('#fLang'), '语言', 'lang', [{v:'all',html:'全部'},{v:'py',html:'Python'},{v:'java',html:'Java'}]);
  else { const fl = $('#fLang'); if (fl) fl.remove(); }                       // 纯 Python: nothing to choose""")
sub("""        (p.src === 'nc'
          ? '<h3>我的解法<span>' + sols.length + ' 份</span></h3>'
          : '<h3>参考解法""", """        (p.src === 'nc' && sols.every(s => s.ref)
          ? '<h3>参考解法<span>Claude 写的 Python 版</span></h3><span class="ref-note">这题你当时是用 Java 做的；网站只留 Python，所以换成了这份 Python 解法</span>'
          : p.src === 'nc'
          ? '<h3>我的解法<span>' + sols.length + ' 份</span></h3>'
          : '<h3>参考解法""")
sub("""(p.src === 'nc' ? (i === 0 ? '最新' : '第 ' + (sols.length - i) + ' 版') : '参考解法')""",
    """(p.src === 'nc' && !s.ref ? (i === 0 ? '最新' : '第 ' + (sols.length - i) + ' 版') : '参考解法')""")
sub("""(p.src === 'nc' ? s.d2 + (s.n > 1 ? ' ×' + s.n : '') : 'Python')""", """(p.src === 'nc' && !s.ref ? s.d2 + (s.n > 1 ? ' ×' + s.n : '') : 'Python')""")
sub("  if (p.src !== 'nc') return lang + ' 参考解法';", "  if (p.src !== 'nc' || s.ref) return lang + ' 参考解法';")
# newest first, as before; a reference solution has no dates
sub("p.sols.sort((a, b) => (b.d2 + b.d).localeCompare(a.d2 + a.d));", "p.sols.sort((a, b) => ((b.d2 || '') + (b.d || '')).localeCompare((a.d2 || '') + (a.d || '')));")
open('template.html', 'w', encoding='utf-8').write(t)
print('patched 纯 Python; template bytes', len(t.encode('utf-8')))
