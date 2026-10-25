"""v158 题目列表 hidden until pointed at (the user: 「请把这里的题目改成隐藏，只有鼠标指着一个按钮才会显示出来」): on a wide screen the list on
the left is put away by default (ls 'sideOff2', default on — a new key, so it starts hidden for everyone); a 「☰ 题目列表」 tab on
the left edge brings it out over the page while the mouse is on the tab or the list. It goes away when the mouse leaves, a problem
is picked, a click lands outside, or Esc. 「📌 固定题目列表」 in the header (or L) puts it back in place for good."""
t = open('template.html', encoding='utf-8').read()

def sub(a, b, n=1):
    global t
    assert t.count(a) == n, (t.count(a), a[:90])
    t = t.replace(a, b)

sub("  if (b) { b.textContent = S.sideOff ? '▶ 展开题目列表' : '◀ 收起题目列表'; b.setAttribute('aria-expanded', String(!S.sideOff)); b.title = S.sideOff ? '把题目列表放回左边（快捷键 L）' : '把左边的题目列表收起来，题目用整个宽度（快捷键 L）'; }",
    "  if (b) { b.textContent = S.sideOff ? '📌 固定题目列表' : '◀ 隐藏题目列表'; b.setAttribute('aria-expanded', String(!S.sideOff)); b.title = S.sideOff ? '把题目列表一直放在左边（快捷键 L）' : '把题目列表藏起来：鼠标指着左边的「☰ 题目列表」才出来（快捷键 L）'; }\n"
    "  if (S.sideOff === false && typeof spHide === 'function') spHide();")
sub("  if (save) { ls.set('sideOff', S.sideOff);", "  if (save) { ls.set('sideOff2', S.sideOff);")
sub("sideSet(ls.get('sideOff', false) === true, false);", "sideSet(ls.get('sideOff2', true) !== false, false);")
sub("else if (k === '/') { if (S.sideOff) sideSet(false, true); $('#q').focus(); e.preventDefault(); }",
    "else if (k === '/') { if (S.sideOff && !isNarrow()) spShow(); $('#q').focus(); e.preventDefault(); }")
sub("$('#sideBtn').onclick = () => sideSet(!S.sideOff, true);\n", r"""$('#sideBtn').onclick = () => sideSet(!S.sideOff, true);
/* v158 the list put away: a 「☰ 题目列表」 tab on the left edge; pointing at it brings the list out over the page */
const SP = {timer: 0};
const spBtn = document.createElement('button');
spBtn.type = 'button'; spBtn.className = 'sp-btn'; spBtn.id = 'spBtn';
spBtn.innerHTML = '<b aria-hidden="true">☰</b><span>题目列表</span>';
spBtn.title = '鼠标指着这里，题目列表就出来；移开就收回去';
$('#app').appendChild(spBtn);
function spPlace(){
  const m = document.querySelector('.main');
  const top = m && m.offsetParent ? Math.max(0, Math.round(m.getBoundingClientRect().top)) : 0;
  document.documentElement.style.setProperty('--sp-top', top + 'px');
}
function spOpen(){ return document.documentElement.classList.contains('side-peek'); }
function spShow(){ clearTimeout(SP.timer); spPlace(); document.documentElement.classList.add('side-peek'); }
function spHide(){ clearTimeout(SP.timer); document.documentElement.classList.remove('side-peek'); }
function spLater(){
  clearTimeout(SP.timer);
  SP.timer = setTimeout(() => { if (!spBtn.matches(':hover') && !$('#side').matches(':hover')) spHide(); }, 300);
}
spBtn.addEventListener('mouseenter', spShow);
spBtn.addEventListener('mouseleave', spLater);
spBtn.addEventListener('click', () => { if (spOpen() && !spBtn.matches(':hover')) spHide(); else spShow(); });   // a touch screen: tap
$('#side').addEventListener('mouseenter', () => clearTimeout(SP.timer));
$('#side').addEventListener('mouseleave', () => { if (spOpen()) spLater(); });
$('#list').addEventListener('click', e => { if (spOpen() && e.target.closest('a.row')) setTimeout(spHide, 0); });   // a problem picked
document.addEventListener('pointerdown', e => { if (spOpen() && !e.target.closest('#side,#spBtn')) spHide(); });
document.addEventListener('keydown', e => { if (e.key === 'Escape' && spOpen()) spHide(); });
window.addEventListener('resize', spPlace);
spPlace();
""")
css = (".sp-btn{display:none}"
       "@media (min-width:861px){"
       "html:not(.m).side-off .app:is([data-view=\"detail\"],[data-view=\"list\"]) .sp-btn{display:flex;flex-direction:column;align-items:center;gap:8px;position:fixed;left:0;top:calc(var(--sp-top,110px) + 16px);z-index:45;"
       "padding:12px 8px 14px;border:1px solid var(--line);border-left:0;border-radius:0 12px 12px 0;background:var(--surface);color:var(--accent);font:600 13px/1 var(--sans);cursor:pointer;box-shadow:var(--shadow)}"
       ".sp-btn b{font-size:16px}.sp-btn span{writing-mode:vertical-rl;letter-spacing:3px}"
       ".sp-btn:hover,html.side-peek .sp-btn{background:var(--accent);border-color:var(--accent);color:var(--accent-ink)}"
       "html:not(.m).side-off.side-peek .side{display:grid;position:fixed;left:0;top:var(--sp-top,110px);bottom:0;width:min(380px,92vw);z-index:46;"
       "box-shadow:0 18px 48px rgba(0,0,0,.22);border-right:1px solid var(--line)}"
       "}")
sub(".side-btn{height:30px;", css + ".side-btn{height:30px;")
open('template.html', 'w', encoding='utf-8').write(t)
print('patched template.html (题目列表 hidden until pointed at)')
