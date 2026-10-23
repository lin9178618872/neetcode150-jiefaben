"""问 Claude folded into one button: the panel shows only when you open it (or ask about a line, or press Q). Run after patch_summary.py."""
t = open('template.html', encoding='utf-8').read()

def sub(a, b):
    global t
    assert t.count(a) == 1, a[:80]
    t = t.replace(a, b)

# the button, and a 收起 in the panel's header
sub("""'<section class="ask" id="ask" hidden aria-label="问 Claude">' +
  '<div class="ask-h"><h3>问 Claude</h3><span class="sub">Claude 能看到这道题、你当前这份代码和逐行解释 · <a class="nb-mini" href="#/notebook">所有问答都在问答本 →</a></span></div>' +""",
"""'<button type="button" class="ask-open" id="askOpen" hidden aria-expanded="false">💬 问 Claude<span id="askCount"></span></button>' +
'<section class="ask" id="ask" hidden aria-label="问 Claude">' +
  '<div class="ask-h"><h3>问 Claude</h3><span class="sub">Claude 能看到这道题、你当前这份代码和逐行解释 · <a class="nb-mini" href="#/notebook">所有问答都在问答本 →</a></span>' +
  '<button type="button" class="ask-fold" id="askFold" title="收起，要问的时候再点「问 Claude」">收起</button></div>' +""")
# folded unless opened: the panel stays hidden and the button shows instead
sub("""function renderAsk(){
  const el = $('#ask'); if (!el) return;
  el.hidden = ASK.state === 'pending' || (ASK.state === 'off' && !ASK.err);
  el.classList.toggle('off', ASK.state !== 'on');
  if (el.hidden) return;
  if (!QA[S.cur]) { QA[S.cur] = ls.get('qa.' + S.cur, []) || []; }""",
"""function askBar(){
  const b = $('#askOpen'), c = $('#askCount');
  if (!b || !c) return;
  const n = (QA[S.cur] || []).filter(m => m.role === 'user').length;
  c.textContent = n ? '（这题问过 ' + n + ' 次）' : '';
}
function askOpen(){
  if (ASK.open) return;
  ASK.open = true;
  renderAsk();
}
function renderAsk(){
  const el = $('#ask'); if (!el) return;
  const can = !(ASK.state === 'pending' || (ASK.state === 'off' && !ASK.err));
  el.hidden = !can || !ASK.open;
  el.classList.toggle('off', ASK.state !== 'on');
  const b = $('#askOpen');
  if (b) { b.hidden = !can || ASK.open; b.setAttribute('aria-expanded', String(!!ASK.open)); }
  if (!can) return;
  if (!QA[S.cur]) { QA[S.cur] = ls.get('qa.' + S.cur, []) || []; }
  askBar();
  if (el.hidden) { loadQA(S.cur); return; }""")
sub("function renderThread(){\n", "function renderThread(){\n  askBar();\n")
# asking about a line, or pressing Q, opens it
sub("""function attachLine(n){
  ASK.line = n;""", """function attachLine(n){
  if (n) askOpen();
  ASK.line = n;""")
sub("""  else if ((k === 'q' || k === 'Q') && detailShown && ASK.state === 'on') { $('#askInput').focus(); e.preventDefault(); }""",
    """  else if ((k === 'q' || k === 'Q') && detailShown && ASK.state === 'on') { askOpen(); $('#askInput').focus(); e.preventDefault(); }""")
# a new problem starts folded
sub("S.exShown = new Set(); ASK.line = null; ASK.err = ''; ls.set('last', id); }", "S.exShown = new Set(); ASK.line = null; ASK.err = ''; ASK.open = false; ls.set('last', id); }")
# the two buttons
sub("  wireAsk();\n  renderAsk();\n", """  wireAsk();
  $('#askOpen').onclick = () => { askOpen(); const ta = $('#askInput'); if (ta) ta.focus({preventScroll: true}); $('#ask').scrollIntoView({block: 'nearest', behavior: 'smooth'}); };
  $('#askFold').onclick = () => { ASK.open = false; renderAsk(); const b = $('#askOpen'); if (b) b.focus({preventScroll: true}); };
  renderAsk();
""")
css = """/* ---------- 问 Claude 收成一个按钮 ---------- */
.ask-open{justify-self:start;display:inline-flex;align-items:center;gap:8px;height:40px;padding:0 18px;border:1px solid var(--line);border-radius:99px;background:var(--surface);color:var(--ink);font:600 14px/1 var(--sans);cursor:pointer}
.ask-open:hover{border-color:var(--accent);color:var(--accent)}
.ask-open[hidden]{display:none}
.ask-open span{font-weight:500;font-size:12.5px;color:var(--muted)}
.ask-fold{margin-left:auto;align-self:center;height:26px;padding:0 12px;border:1px solid var(--line);border-radius:99px;background:var(--surface-2);color:var(--muted);font:600 12px/1 var(--sans);cursor:pointer}
.ask-fold:hover{border-color:var(--accent);color:var(--accent)}
"""
sub("/* ---------- 右边的解析：荧光笔底色 ---------- */\n", css + "/* ---------- 右边的解析：荧光笔底色 ---------- */\n")
open('template.html', 'w', encoding='utf-8').write(t)
print('patched 问 Claude 收起; template bytes', len(t.encode('utf-8')))
