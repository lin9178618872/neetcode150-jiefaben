"""「📖 题目在说什么」: the 小学生版 card that explains what each problem asks (data: p.ti from tiyi/out/<id>.json). Run after patch_videos.py."""
t = open('template.html', encoding='utf-8').read()

def sub(a, b):
    global t
    assert t.count(a) == 1, a[:80]
    t = t.replace(a, b)

sub("/* ---------- 视频讲解: every link comes from", r"""/* ---------- 题目在说什么（小学生版）：只讲题目要你做什么，不讲做法 ---------- */
function tiyiHTML(p){
  const c = p.ti;
  if (!c) return '';
  const open = ls.get('tiyiOpen', true) !== false;
  const row = (k, lbl, html) => '<div class="ty-row" data-k="' + k + '"><span class="ty-lbl">' + lbl + '</span><div class="ty-val">' + html + '</div></div>';
  const list = a => '<ul>' + a.map(x => '<li>' + fmtEx(x) + '</li>').join('') + '</ul>';
  const ex = c.ex || {};
  const from = ex.src === '动画' ? '「▶ 运行动画」用的也是这个例子' : '原题的' + String(ex.src || '').replace('示例', '示例 ');
  return '<section class="tiyi' + (open ? '' : ' closed') + '" aria-label="题目在说什么">' +
    '<div class="ty-h"><h3>📖 题目在说什么<span>小学生版</span></h3>' +
    sayBtn('ti', '朗读题意') +
    '<button type="button" class="ty-tog" aria-expanded="' + open + '" title="快捷键 T">' + (open ? '收起' : '展开') + '</button></div>' +
    '<div class="ty-body">' +
      '<p class="ty-one" data-k="one">' + fmtEx(c.one) + '</p>' +
      row('story', '🧸 打个比方', '<p>' + fmtEx(c.story) + '</p>') +
      row('give', '📥 给你', list(c.give || [])) +
      row('want', '📤 要你交', '<p>' + fmtEx(c.want) + '</p>') +
      (ex.in ? row('ex', '🔍 看个例子',
        '<div class="ty-io"><span class="k">输入</span><code>' + esc(ex.in) + '</code></div>' +
        '<div class="ty-io"><span class="k">输出</span><code>' + esc(ex.out) + '</code></div>' +
        '<p class="ty-why">' + fmtEx(ex.why) + '</p><p class="ty-src">' + esc(from) + '</p>') : '') +
      (c.watch && c.watch.length ? row('watch', '⚠️ 小心', list(c.watch)) : '') +
    '</div></section>';
}
if (typeof document !== 'undefined') document.addEventListener('click', e => {
  const b = e.target.closest && e.target.closest('.ty-tog');
  const box = b && b.closest('.tiyi');
  if (!box) return;
  const open = box.classList.toggle('closed') === false;
  b.textContent = open ? '收起' : '展开';
  b.setAttribute('aria-expanded', String(open));
  ls.set('tiyiOpen', open);
});
/* ---------- 视频讲解: every link comes from""")

# the card replaces the one-line 题意, and sits between the links row and the videos
sub("(p.brief ? '<p class=\"target\"><span class=\"tag\">题意</span>", "(p.brief && !p.ti ? '<p class=\"target\"><span class=\"tag\">题意</span>")
sub("""      '</div>' +
      vidsHTML(p) +""", """      '</div>' +
      tiyiHTML(p) +
      vidsHTML(p) +""")

# keyboard: T folds / unfolds it
sub("""  else if (k === 'r' || k === 'R') random();""", """  else if (k === 'r' || k === 'R') random();
  else if ((k === 't' || k === 'T') && detailShown) { const b = document.querySelector('#detail .ty-tog'); if (b) b.click(); }""")
sub("<span><kbd>A</kbd> 运行动画</span>", "<span><kbd>A</kbd> 运行动画</span><span><kbd>T</kbd> 题意</span>")

css = """/* ---------- 题目在说什么（小学生版） ---------- */
.tiyi{max-width:880px;border:1px solid var(--line);border-radius:12px;background:var(--surface-2)}
.ty-h{display:flex;align-items:center;gap:10px;padding:9px 12px 9px 14px}
.ty-h h3{flex:1;margin:0;font:700 15px/1.3 var(--sans);color:var(--ink)}
.ty-h h3 span{margin-left:8px;font:600 11px/1 var(--sans);color:var(--accent);background:var(--accent-soft);border-radius:99px;padding:3px 8px;vertical-align:2px}
.ty-tog{flex:none;height:26px;padding:0 12px;border:1px solid var(--line);border-radius:99px;background:var(--surface);color:var(--muted);font:600 12px/1 var(--sans);cursor:pointer}
.ty-tog:hover{border-color:var(--accent);color:var(--accent)}
.ty-body{display:grid;gap:10px;padding:2px 14px 14px;font-size:14px;line-height:1.75;color:var(--ink)}
.tiyi.closed .ty-body{display:none}
.ty-one{margin:0;font-size:15px;font-weight:600}
.ty-row{display:grid;grid-template-columns:96px minmax(0,1fr);gap:2px 12px;align-items:baseline}
.ty-lbl{font:600 12.5px/1.75 var(--sans);color:var(--muted);white-space:nowrap}
.ty-val{display:grid;gap:6px;min-width:0}
.ty-val p,.ty-val ul{margin:0}
.ty-val ul{padding-left:1.2em;display:grid;gap:2px}
.ty-io{display:flex;gap:8px;align-items:baseline;min-width:0}
.ty-io .k{flex:none;font:600 11px/1 var(--sans);color:var(--faint);border:1px solid var(--line);border-radius:4px;padding:3px 5px}
.ty-io code{min-width:0;padding:2px 8px;border:1px solid var(--code-line);border-radius:6px;background:var(--code-bg);font:13px/1.6 var(--mono);white-space:pre-wrap;overflow-wrap:anywhere}
.ty-src{font-size:12px;color:var(--faint)}
.ty-body :not(pre)>code{font-family:var(--mono);font-size:.92em}
@media (max-width:640px){.ty-row{grid-template-columns:minmax(0,1fr)}.ty-lbl{line-height:1.4}}
"""
sub("/* ---------- 视频讲解 ---------- */\n", css + "/* ---------- 视频讲解 ---------- */\n")
open('template.html', 'w', encoding='utf-8').write(t)
print('patched 题意 cards; template bytes', len(t.encode('utf-8')))
