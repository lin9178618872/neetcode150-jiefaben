"""v189 ⭐ 原题关键句 on the cards (the user: 「请你把宝宝题，过渡题刚好那一句是原题的关键句高亮标记出来」). A card with m.okey = {l: [its
answer lines], o: [★ lines of the shown solution]} (build.rb from tiyi/okey.json) gets those rows of its line-by-line answer marked
like the ★ lines of 我的解法 (yellow, ★ before the number, a 「原题关键句」 tag) and one line above the answer saying which line of
the original it is. Runs after patch_nbsol, before patch_fontsize."""
t = open('template.html', encoding='utf-8').read()

def sub(a, b, n=1):
    global t
    assert t.count(a) == n, (t.count(a), a[:90])
    t = t.replace(a, b)

CSS = """/* ---------- v189 ⭐ 原题关键句 on the cards ---------- */
.mini-xl .xl-row.okey{background:color-mix(in srgb,var(--key) 16%,var(--surface));border-left:3px solid var(--key-line,var(--key))}
.mini-xl .xl-row.okey .xl-n{color:var(--key);font-weight:700}
.mini-xl .xl-row.okey .xl-code{font-weight:600}
.okey-tag{display:inline-block;margin-left:8px;padding:0 7px;border-radius:99px;background:var(--key);color:var(--surface);font:700 calc(11px*var(--fs,1))/1.7 var(--sans);vertical-align:1px;white-space:nowrap}
.okey-note{margin:0;padding:7px 12px;border:1px solid color-mix(in srgb,var(--key) 40%,var(--line));border-radius:8px;background:color-mix(in srgb,var(--key) 10%,var(--surface));font-size:calc(13.5px*var(--fs,1));line-height:1.7;color:var(--ink)}
.okey-note code{font:calc(12.5px*var(--fs,1))/1.5 var(--mono)}
"""
sub('/* ---------- 入门基础 ---------- */\n.bs{display:none;', CSS + '/* ---------- 入门基础 ---------- */\n.bs{display:none;')

JS = r"""/** v189 ⭐ the card's answer lines that ARE the original's key sentence (m.okey, tiyi/okey.json) */
function okeyHas(m, n){ return !!(m && m.okey && Array.isArray(m.okey.l) && m.okey.l.includes(n)); }
function okeyNoteHTML(m){
  if (!m || !m.okey || !(m.okey.l || []).length) return '';
  let src = '';
  try { const p = curP(), s = p && p.sols && p.sols[0], sl = s ? s.c.split('\n') : [];
    src = (m.okey.o || []).filter(o => sl[o - 1]).map(o => '第 ' + o + ' 行 <code>' + esc(sl[o - 1].trim()) + '</code>').join('、'); } catch (e) {}
  return '<p class="okey-note"><i class="kstar">★</i> 黄底的第 ' + m.okey.l.join('、') + ' 行，就是原题「我的解法」里的关键句' + (src ? '（' + src + '）' : '') + '：原题最要紧的就是' + (m.okey.l.length > 1 ? '这几句' : '这一句') + '。</p>';
}
function miniExHTML(m){"""
sub("function miniExHTML(m){", JS)
sub("    cleanBarHTML() + '<div class=\"ans-clean\"><pre><code>' + highlight({c: m.code, l: 'py'}) + '</code></pre></div>' +",
    "    okeyNoteHTML(m) + cleanBarHTML() + '<div class=\"ans-clean\"><pre><code>' + highlight({c: m.code, l: 'py'}) + '</code></pre></div>' +")
sub("      return '<div class=\"xl-row' + (mk ? ' v' + mk.t : '') + '\" data-mline=\"' + (i + 1) + '\"'",
    "      const ok = okeyHas(m, i + 1);\n      return '<div class=\"xl-row' + (mk ? ' v' + mk.t : '') + (ok ? ' okey' : '') + '\" data-mline=\"' + (i + 1) + '\"'")
sub("'><span class=\"xl-n\">' + (i + 1) + '</span><pre class=\"xl-code\"><code>' + hlLine(ln, 'py') + '</code>' +\n        (mk && mk.was",
    "'><span class=\"xl-n\">' + (ok ? '<i class=\"kstar\">★</i>' : '') + (i + 1) + '</span><pre class=\"xl-code\"><code>' + hlLine(ln, 'py') + '</code>' + (ok ? '<span class=\"okey-tag\">原题关键句</span>' : '') +\n        (mk && mk.was")
open('template.html', 'w', encoding='utf-8').write(t)
print('patch_okey: ⭐ 原题关键句 on cards')
