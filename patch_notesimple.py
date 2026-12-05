"""v203 每行代码注释的「简单 | 详细」 (the user: 「你帮我把前面三个主题的每行代码注释都像刚才动画一样设置一个新的简单化解析」).
On nc / carl / ext the line-by-line notes of the 原题 (#codeBody .xl) and of the ① 宝宝题 / ② 宝宝题 2 / ③ 过渡题 answers show the
same short 白话 the animations use (zt/lshort.js, lshortb.js, lshortc.js — keyed by the stripped line code), the long note hidden
next to it; a row 「注释：简单 | 详细」 on top of each table switches all of them (ls 'noteSimple', default simple). A line with no
short 白话 keeps its long note. No new text: the short lines were written for v198–v200."""
t = open('template.html', encoding='utf-8').read()

def sub(a, b, n=1):
    global t
    assert t.count(a) == n, (t.count(a), a[:90])
    t = t.replace(a, b)

sub("/* ---------- 入门基础 ---------- */\n.bs{display:none;", """/* ---------- v203 注释 简单 | 详细 ---------- */
.ex-short{display:none}
html.note-simple .xl-ex:has(>.ex-short) .ex-text{display:none}
html.note-simple .xl-ex>.ex-short{display:inline;font-weight:600;color:var(--ink)}
.xl-row.ex-hidden .ex-short{display:none!important}
.note-mode{display:flex;align-items:center;gap:8px;margin:2px 0 8px;font:600 12.5px/1.6 var(--sans);color:var(--muted)}
.note-mode .an-seg button{padding:1px 10px}
/* ---------- 入门基础 ---------- */
.bs{display:none;""")

JS = r"""/* ---------- v203 每行注释 简单 | 详细 (patch_notesimple.py) ---------- */
function noteSimple(){ try { return ls.get('noteSimple', true) !== false; } catch (e) { return true; } }
if (typeof document !== 'undefined') document.documentElement.classList.toggle('note-simple', noteSimple());
/** the short 白话 for a code line: kind 's' (原题, any tab: matched by the line text) or a card lv */
function noteShort(kind, line, i){
  try {
    const p = curP(); if (!p || !(p.src === 'nc' || p.src === 'carl' || p.src === 'ext')) return '';
    const k = String(line || '').trim(); if (!k) return '';
    const d = kind === 's' ? window.NC_LSHORT && NC_LSHORT[p.id] : kind === 'brg' ? window.NC_LSHORT_B && NC_LSHORT_B[p.id]
      : window.NC_LSHORT_C && NC_LSHORT_C[kind] && NC_LSHORT_C[kind][p.id];
    return noteShortIn(d, k, i);
  } catch (e) { return ''; }
}
/** v212: a line whose text repeats in its code keeps its own short by index (d['#d'][i] = [text, short]) */
function noteShortIn(d, k, i){
  if (!d) return '';
  const x = typeof i === 'number' && d['#d'] && d['#d'][i];
  if (x && x[0] === k) return x[1];
  return d[k] || '';
}
function noteShortHTML(kind, line, i){ const s = noteShort(kind, line, i); return s ? '<span class="ex-short">' + fmtEx(s) + '</span>' : ''; }
/** which card (baby / bb2 / brg) a miniExHTML card is */
function noteLv(m){
  try { const p = curP(); for (const lv of ['baby', 'bb2', 'brg']) { const c = miniOf(p, lv); if (c && c.code === m.code) return lv; } } catch (e) {}
  return null;
}
function noteModeHTML(kind, code){
  if (!String(code || '').split('\n').some(l => noteShort(kind, l))) return '';
  const s = noteSimple();
  return '<div class="note-mode">注释：<span class="an-seg"><button type="button" class="note-sv" data-v="1" aria-pressed="' + s + '">简单</button>' +
    '<button type="button" class="note-sv" data-v="0" aria-pressed="' + !s + '">详细</button></span></div>';
}
if (typeof document !== 'undefined') document.addEventListener('click', e => {
  const b = e.target.closest && e.target.closest('.note-sv');
  if (!b) return;
  const v = b.dataset.v === '1';
  ls.set('noteSimple', v);
  document.documentElement.classList.toggle('note-simple', v);
  document.querySelectorAll('.note-sv').forEach(x => x.setAttribute('aria-pressed', String((x.dataset.v === '1') === v)));
});
"""
sub("/* ---------- v198 ▶ 运行动画「简单版」 (patch_animshort.py) ---------- */", JS + "/* ---------- v198 ▶ 运行动画「简单版」 (patch_animshort.py) ---------- */")
# 原题
sub("  let h = '<div class=\"xl\">';\n  s.c.split('\\n').forEach((ln, i) => {",
    "  let h = '<div class=\"xl\">' + noteModeHTML('s', s.c);\n  s.c.split('\\n').forEach((ln, i) => {")
sub("'<span class=\"ex-text\">' + fmtEx(s.ex[i] || '') + '</span>'",
    "'<span class=\"ex-text\">' + fmtEx(s.ex[i] || '') + '</span>' + (s.ex[i] ? noteShortHTML('s', ln, i) : '')")
# the cards
sub("'<div class=\"ans-ann\">' + varyLegend(m) + '<div class=\"mini-xl\"",
    "'<div class=\"ans-ann\">' + varyLegend(m) + (noteLv(m) ? noteModeHTML(noteLv(m), m.code) : '') + '<div class=\"mini-xl\"")
sub("(ex ? '<span class=\"ex-text\">' + fmtEx(ex) + '</span>'",
    "(ex ? '<span class=\"ex-text\">' + fmtEx(ex) + '</span>' + (noteLv(m) ? noteShortHTML(noteLv(m), ln, i) : '')")
open('template.html', 'w', encoding='utf-8').write(t)
print('patch_notesimple: 每行注释 简单 | 详细')
