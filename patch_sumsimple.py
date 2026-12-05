"""v204 简单的刷题总结 (the user: 「前面三个主题给我所有原题加上简单的刷题总结」). On nc / carl / ext the 📝 解题总结 gets
「简单 | 详细」 (ls 'sumSimple', default simple). The simple card is built only from data already on the page (0 new text):
🏷️ 题型 (the 原题逻辑清单 type, NC_LOGIC[id].orig[0] → LG_TAGS_O) · 🎵 口诀 (sum.rhyme) · 💡 一句话 (sum.sum) ·
★ 关键句 (keySol ★ lines + their short 白话 from zt/lshort.js) · ⚠️ 最容易错 (sum.traps[0]) · ⏱️ 时间 / 空间 (from sum.cx).
详细 = the old card. Runs after patch_notesimple."""
t = open('template.html', encoding='utf-8').read()

def sub(a, b, n=1):
    global t
    assert t.count(a) == n, (t.count(a), a[:90])
    t = t.replace(a, b)

sub("/* ---------- 入门基础 ---------- */\n.bs{display:none;", """/* ---------- v204 简单的刷题总结 ---------- */
.sum-easy{display:none;gap:7px;margin-top:6px}
html.sum-simple .sum-box.has-easy .sum-easy{display:grid}
html.sum-simple .sum-box.has-easy :is(.sum-one,.sum-grid,.sum-rhyme){display:none}
.sum-h .note-mode{margin:0 0 0 auto}
.se-row{display:grid;grid-template-columns:6.2em minmax(0,1fr);gap:10px;align-items:baseline;font-size:14.5px;line-height:1.7;color:var(--ink)}
.se-row>b{font:600 13px/1.7 var(--sans);color:var(--muted);white-space:nowrap}
.se-row code{padding:1px 5px;border-radius:4px;background:var(--code-line);font:500 13px/1.5 var(--mono)}
.se-rhyme{font-weight:700;color:var(--accent)}
.se-key{display:block;margin:1px 0}
.se-key i{font-style:normal;color:var(--muted);margin-left:6px}
.se-tag{display:inline-block;padding:0 8px;border-radius:6px;background:var(--accent-soft,var(--surface));color:var(--accent);font-weight:700}
@container (max-width:420px){.se-row{grid-template-columns:minmax(0,1fr);gap:0}}
/* ---------- 入门基础 ---------- */
.bs{display:none;""")

JS = r"""/* ---------- v204 简单的刷题总结 (patch_sumsimple.py) ---------- */
function sumSimple(){ try { return ls.get('sumSimple', true) !== false; } catch (e) { return true; } }
if (typeof document !== 'undefined') document.documentElement.classList.toggle('sum-simple', sumSimple());
function sumEasyOK(p){ return !!p && !!p.sum && (p.src === 'nc' || p.src === 'carl' || p.src === 'ext'); }
function sumEasyHTML(p){
  const m = p.sum, row = (lbl, html) => html ? '<div class="se-row"><b>' + lbl + '</b><span>' + html + '</span></div>' : '';
  let tag = '';
  try { const o = window.NC_LOGIC && NC_LOGIC[p.id] && NC_LOGIC[p.id].orig, x = o && LG_TAGS_O[o[0]]; if (x) tag = '<span class="se-tag">' + esc(x[0]) + '</span>'; } catch (e) {}
  let keys = '';
  try {
    const s = keySol(p);
    if (s) keys = s.key.slice(0, 3).map(k => { const ln = (s.c.split('\n')[k.l - 1] || '').trim(), sh = noteShort('s', ln, k.l - 1);
      return ln ? '<span class="se-key"><code>' + esc(ln) + '</code>' + (sh ? '<i>' + esc(sh) + '</i>' : '') + '</span>' : ''; }).join('');
  } catch (e) {}
  const cx = String(m.cx || ''), tm = cx.match(/时间\s*(O\([^)]*\))/), sp = cx.match(/空间\s*(O\([^)]*\))/);
  return '<div class="sum-easy">' +
    row('🏷️ 题型', tag) +
    row('🎵 口诀', m.rhyme ? '<span class="se-rhyme">' + fmtEx(m.rhyme) + '</span>' : '') +
    row('💡 一句话', fmtEx(m.sum || '')) +
    row('★ 关键句', keys) +
    row('⚠️ 最容易错', m.traps && m.traps[0] ? fmtEx(m.traps[0]) : '') +
    row('⏱️ 复杂度', tm || sp ? (tm ? '时间 <code>' + esc(tm[1]) + '</code>' : '') + (tm && sp ? ' · ' : '') + (sp ? '空间 <code>' + esc(sp[1]) + '</code>' : '') : fmtEx(cx)) +
  '</div>';
}
function sumModeHTML(){
  const s = sumSimple();
  return '<span class="note-mode"><span class="an-seg"><button type="button" class="sum-sv" data-v="1" aria-pressed="' + s + '">简单</button>' +
    '<button type="button" class="sum-sv" data-v="0" aria-pressed="' + !s + '">详细</button></span></span>';
}
if (typeof document !== 'undefined') document.addEventListener('click', e => {
  const b = e.target.closest && e.target.closest('.sum-sv');
  if (!b) return;
  const v = b.dataset.v === '1';
  ls.set('sumSimple', v);
  document.documentElement.classList.toggle('sum-simple', v);
  document.querySelectorAll('.sum-sv').forEach(x => x.setAttribute('aria-pressed', String((x.dataset.v === '1') === v)));
});
"""
sub("/* ---------- v203 每行注释 简单 | 详细 (patch_notesimple.py) ---------- */", JS + "/* ---------- v203 每行注释 简单 | 详细 (patch_notesimple.py) ---------- */")
sub("  return '<section class=\"sum-box\" aria-label=\"解题总结\">' +\n    '<div class=\"sum-h\"><h3>📝 解题总结</h3>' + (many ? '<span class=\"sum-note\">按「最新」那份 Python 解法总结</span>' : '') +\n      sayBtn('sum', '朗读解题总结') + '</div>' +",
    "  const easy = sumEasyOK(p);\n  return '<section class=\"sum-box' + (easy ? ' has-easy' : '') + '\" aria-label=\"解题总结\">' +\n    '<div class=\"sum-h\"><h3>📝 解题总结</h3>' + (many ? '<span class=\"sum-note\">按「最新」那份 Python 解法总结</span>' : '') +\n      sayBtn('sum', '朗读解题总结') + (easy ? sumModeHTML() : '') + '</div>' + (easy ? sumEasyHTML(p) : '') +")
open('template.html', 'w', encoding='utf-8').write(t)
print('patch_sumsimple: 简单的刷题总结')
