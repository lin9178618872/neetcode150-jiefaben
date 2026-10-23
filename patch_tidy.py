"""按钮分组 (the user asked to make the site easier to use and chose this): the busy button rows get small labels and one group
to a line — 🍼/🧩/🔀 cards: 做题 (💡 提示 · 👀 看答案和解析 · 🎬 答案动画) and 对比 (🔍 和宝宝题比 · 🔍 和原题比 · 🪜 怎么变成原题);
我的解法: 看动画 (▶ 运行动画 · ▶ 播放讲解), 练习 (★ 聚焦关键行 · ✎ 默写关键行 · 只看骨架 · 遮住解析) and 其他 (逐行解释 · 复制代码 ·
复制并去 LeetCode). Same buttons, same order inside each group, same ids. CSS: vivid_tidy.css. Run after patch_mobile.py."""
t = open('template.html', encoding='utf-8').read()

def sub(a, b):
    global t
    assert t.count(a) == 1, (t.count(a), a[:80])
    t = t.replace(a, b)

sub("function miniHTML(p, lv){", """/** a row of buttons under a small label (按钮分组); nothing when the row has no buttons */
function btnGroup(label, html){ return html ? '<div class="btn-grp"><span class="grp-l">' + label + '</span><div class="grp-b">' + html + '</div></div>' : ''; }
function miniHTML(p, lv){""")
# the cards: 做题, then 对比
sub("""'<div class="mini-btns"><button type="button" class="mini-b" data-mini="hint\"""", """'<div class="mini-btns">' + btnGroup('做题', '<button type="button" class="mini-b" data-mini="hint\"""")
sub("""title="看答案代码在例子上一步一步怎么跑">🎬 答案动画</button>' : '') +""", """title="看答案代码在例子上一步一步怎么跑">🎬 答案动画</button>' : '')) +
      btnGroup('对比', '' +""")
sub("""🪜 怎么变成原题</button>' : '') +""", """🪜 怎么变成原题</button>' : '')) +""")
# 我的解法: the version on the first line, then 看动画 / 练习 / 其他
a = t.index("  $('#solMeta').innerHTML =\n")
end = """'<button type="button" id="copyGoBtn">复制并去 LeetCode ↗</button>' : '');\n"""
assert t.count("  $('#solMeta').innerHTML =\n") == 1 and t.count(end) == 1
b = t.index(end, a) + len(end)
old = t[a:b]
for x in ('id="animBtn"', 'id="playBtn"', 'id="keyBtn"', 'id="drillBtn"', 'id="skelBtn"', 'id="hideExBtn"', 'id="nextExBtn"', 'id="allExBtn"', 'id="exBtn"', 'id="copyBtn"', 'id="copyGoBtn"'):
    assert old.count(x) == 1, x                                 # the block is the one this patch was written for
t = t[:a] + """  $('#solMeta').innerHTML =
    '<div class="sm-info"><span>' + LANG_CN[s.l] + '</span>' +
    (s.d ? '<span>' + (s.d === s.d2 ? s.d + ' 提交' : s.d + ' 首次 · ' + s.d2 + ' 最近') + '</span>' : '<span>参考解法</span>') +
    (s.n > 1 && s.d ? '<span>同样的代码通过 ' + s.n + ' 次</span>' : '') +
    (s.ms != null ? '<span>' + s.ms + ' ms</span>' : '') + '</div>' +
    btnGroup('看动画', (s.tr ? '<button type="button" id="animBtn">▶ 运行动画</button>' : '') +
      (hasEx ? '<button type="button" id="playBtn">▶ 播放讲解</button>' : '')) +
    btnGroup('练习', (hasKey ? '<button type="button" id="keyBtn" aria-pressed="' + S.keyFocus + '">' + (S.keyFocus ? '取消聚焦' : '★ 聚焦关键行') + '</button>' +
        '<button type="button" id="drillBtn" aria-pressed="' + S.drill + '">' + (S.drill ? '结束默写' : '✎ 默写关键行') + '</button>' : '') +
      (Array.isArray(s.sk) ? '<button type="button" id="skelBtn" aria-pressed="' + S.skel + '">' + (S.skel ? '看完整代码' : '只看骨架') + '</button>' : '') +
      (hasEx && S.explain ? '<button type="button" id="hideExBtn" aria-pressed="' + S.hideEx + '">' + (S.hideEx ? '遮住解析：开' : '遮住解析：关') + '</button>' +
        (S.hideEx ? '<button type="button" id="nextExBtn"></button><button type="button" id="allExBtn">全部揭开</button>' : '') : '')) +
    btnGroup('其他', (hasEx ? '<button type="button" id="exBtn" aria-pressed="' + S.explain + '">' + (S.explain ? '收起逐行解释' : '显示逐行解释') + '</button>' : '') +
      '<button type="button" id="copyBtn">复制代码</button>' +
      (curP().lc ? '<button type="button" id="copyGoBtn">复制并去 LeetCode ↗</button>' : ''));
""" + t[b:]
# 收起题目列表 (the user asked for a button that hides and shows the list on the left): wide screens only; the header button or
# L puts it away / brings it back, / (search) brings it back too; remembered in this browser (ls 'sideOff')
sub('<aside class="side">', '<aside class="side" id="side">')
sub("""    <div class="top-right">
      <a class="bs-link\"""", """    <div class="top-right">
      <button type="button" class="side-btn" id="sideBtn" aria-controls="side" aria-expanded="true" title="把左边的题目列表收起来，题目用整个宽度（快捷键 L）">◀ 收起题目列表</button>
      <a class="bs-link\"""")
sub("""<span><kbd>/</kbd> 搜索</span>""", """<span><kbd>L</kbd> 收起 / 展开题目列表</span><span><kbd>/</kbd> 搜索</span>""")
sub("""  else if (k === '/') { $('#q').focus(); e.preventDefault(); }
});
""", """  else if ((k === 'l' || k === 'L') && !isNarrow()) sideSet(!S.sideOff, true);
  else if (k === '/') { if (S.sideOff) sideSet(false, true); $('#q').focus(); e.preventDefault(); }
});
/* ---------- 收起题目列表: on a wide screen the list on the left can be put away, so the problem gets the whole width ---------- */
function sideSet(off, save){
  S.sideOff = !!off;
  document.documentElement.classList.toggle('side-off', S.sideOff);
  const b = document.getElementById('sideBtn');
  if (b) { b.textContent = S.sideOff ? '▶ 展开题目列表' : '◀ 收起题目列表'; b.setAttribute('aria-expanded', String(!S.sideOff)); b.title = S.sideOff ? '把题目列表放回左边（快捷键 L）' : '把左边的题目列表收起来，题目用整个宽度（快捷键 L）'; }
  if (save) { ls.set('sideOff', S.sideOff); window.dispatchEvent(new Event('resize')); }   // the open animation windows measure their new width
}
sideSet(ls.get('sideOff', false) === true, false);
$('#sideBtn').onclick = () => sideSet(!S.sideOff, true);
""")
sub("/* ---------- 右边的解析：荧光笔底色 ---------- */\n", open('vivid_tidy.css', encoding='utf-8').read() + "/* ---------- 右边的解析：荧光笔底色 ---------- */\n")
open('template.html', 'w', encoding='utf-8').write(t)
print('patched 按钮分组; template bytes', len(t.encode('utf-8')))
