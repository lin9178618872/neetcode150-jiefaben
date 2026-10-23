"""↩ 返回: a button (and key B) that goes back to the problem you were looking at just before, step by step. Run after patch_askfold.py."""
t = open('template.html', encoding='utf-8').read()

def sub(a, b):
    global t
    assert t.count(a) == 1, a[:80]
    t = t.replace(a, b)

# the button sits in the top bar, before ← →
sub("""      '<button class="icon-btn" type="button" id="prevBtn" aria-label="上一题">←</button>' +""",
    """      histBtnHTML() +
      '<button class="icon-btn" type="button" id="prevBtn" aria-label="上一题">←</button>' +""")
# remember where you came from whenever another problem opens (but not when going back)
sub("    if (id !== S.cur) { stopPlay(); stopAnim();", "    if (id !== S.cur) { histPush(id); stopPlay(); stopAnim();")
sub("function renderDetail(){\n", r"""/* ---------- ↩ 返回刚才的题：每次打开别的题，记下刚才那道；按钮一步一步往回走 ---------- */
S.hist = [];
function histPush(next){
  if (S.histBack) { S.histBack = false; return; }
  if (!S.cur || S.cur === next || !byId.has(S.cur)) return;
  if (S.hist[S.hist.length - 1] !== S.cur) S.hist.push(S.cur);
  if (S.hist.length > 60) S.hist.shift();
}
function histBtnHTML(){
  const id = S.hist[S.hist.length - 1], q = id && byId.get(id);
  if (!q) return '';
  return '<button class="icon-btn hist-btn" type="button" id="histBtn" title="回到刚才看的那道题：' + esc((q.n ? q.n + '. ' : '') + q.name) + '（快捷键 B）">' +
    '<span>↩ 返回</span><b>' + esc(q.cn || q.name) + '</b></button>';
}
function histBack(){
  while (S.hist.length && (S.hist[S.hist.length - 1] === S.cur || !byId.has(S.hist[S.hist.length - 1]))) S.hist.pop();
  const id = S.hist.pop();
  if (!id) return;
  S.histBack = true;
  location.hash = '#/' + id;
}
if (typeof document !== 'undefined') document.addEventListener('click', e => { if (e.target.closest && e.target.closest('#histBtn')) histBack(); });
function renderDetail(){
""")
sub("  else if (k === 'r' || k === 'R') random();", "  else if (k === 'r' || k === 'R') random();\n  else if ((k === 'b' || k === 'B') && detailShown) histBack();")
sub("<span><kbd>R</kbd> 随机</span>", "<span><kbd>R</kbd> 随机</span><span><kbd>B</kbd> 返回刚才的题</span>")
css = """/* ---------- ↩ 返回刚才的题 ---------- */
.hist-btn{max-width:min(46%,280px);min-width:0;color:var(--accent);border-color:var(--accent);background:var(--accent-soft)}
.hist-btn span{flex:none;font-weight:600}
.hist-btn b{min-width:0;overflow:hidden;white-space:nowrap;text-overflow:ellipsis;font-weight:500;color:var(--ink)}
.hist-btn:hover{filter:brightness(.97)}
"""
sub("/* ---------- 右边的解析：荧光笔底色 ---------- */\n", css + "/* ---------- 右边的解析：荧光笔底色 ---------- */\n")
open('template.html', 'w', encoding='utf-8').write(t)
print('patched ↩ 返回; template bytes', len(t.encode('utf-8')))
