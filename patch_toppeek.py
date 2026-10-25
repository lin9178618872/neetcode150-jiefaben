"""v159 顶部栏 hidden too (the user, on the header: 「把这里也改」, right after the list was hidden until pointed at): on a wide screen the
header (title, progress, the buttons) is put away by default (ls 'topOff', default on); a 「☰ 菜单 · 进度 · 字体大小」 tab at the top left (v161: at the top right it was cut off in the viewer)
brings it down over the page while the mouse is on the tab or the header. It goes away when the mouse leaves, a click lands
outside, or Esc. 「📌 固定顶部栏」 in the header keeps it in place for good. The page gets the header's height back."""
t = open('template.html', encoding='utf-8').read()

def sub(a, b, n=1):
    global t
    assert t.count(a) == n, (t.count(a), a[:90])
    t = t.replace(a, b)

sub("window.addEventListener('resize', spPlace);\nspPlace();\n", r"""window.addEventListener('resize', spPlace);
spPlace();
/* v159 the header put away as well: a 「☰ 菜单 · 进度 · 字体大小」 tab at the top left (v161: at the top right it was cut off in the viewer); pointing at it brings the header down over the page */
const TP = {timer: 0, off: true};
const topEl = document.querySelector('#app > header.top');
const tpTab = document.createElement('button');
tpTab.type = 'button'; tpTab.className = 'tp-tab'; tpTab.id = 'tpTab';
tpTab.textContent = '☰ 菜单 · 进度 · 字体大小';
tpTab.title = '鼠标指着这里，顶部栏（进度和各个按钮）就出来；移开就收回去';
$('#app').appendChild(tpTab);
const tpPin = document.createElement('button');
tpPin.type = 'button'; tpPin.className = 'side-btn'; tpPin.id = 'tpPin';
$('#sideBtn').insertAdjacentElement('afterend', tpPin);
function tpOpen(){ return document.documentElement.classList.contains('top-peek'); }
function tpShow(){ clearTimeout(TP.timer); document.documentElement.classList.add('top-peek'); }
function tpHide(){ clearTimeout(TP.timer); document.documentElement.classList.remove('top-peek'); }
function tpLater(){
  clearTimeout(TP.timer);
  TP.timer = setTimeout(() => { if (!tpTab.matches(':hover') && !topEl.matches(':hover')) tpHide(); }, 300);
}
function topSet(off, save){
  TP.off = !!off;
  document.documentElement.classList.toggle('top-off', TP.off);
  tpHide();
  tpPin.textContent = TP.off ? '📌 固定顶部栏' : '▲ 隐藏顶部栏';
  tpPin.title = TP.off ? '让顶部栏一直显示' : '把顶部栏藏起来：鼠标指着左上角的「☰ 菜单 · 进度 · 字体大小」才出来';
  if (save) { ls.set('topOff', TP.off); window.dispatchEvent(new Event('resize')); }   // the page's height changed
  requestAnimationFrame(spPlace);
}
topSet(ls.get('topOff', true) !== false, false);
tpPin.onclick = () => topSet(!TP.off, true);
tpTab.addEventListener('mouseenter', tpShow);
tpTab.addEventListener('mouseleave', tpLater);
tpTab.addEventListener('click', () => { if (tpOpen() && !tpTab.matches(':hover')) tpHide(); else tpShow(); });   // a touch screen: tap
topEl.addEventListener('mouseenter', () => clearTimeout(TP.timer));
topEl.addEventListener('mouseleave', () => { if (tpOpen()) tpLater(); });
document.addEventListener('pointerdown', e => { if (tpOpen() && !e.target.closest('header.top,#tpTab')) tpHide(); });
document.addEventListener('keydown', e => { if (e.key === 'Escape' && tpOpen()) tpHide(); });
""")
css = (".tp-tab{display:none}"
       "@media (min-width:861px){"
       "html:not(.m).top-off #app>header.top{display:none}"
       "html:not(.m).top-off .tp-tab{display:block;position:fixed;top:0;left:0;z-index:48;padding:6px 16px 8px;border:1px solid var(--line);border-top:0;border-left:0;border-radius:0 0 12px 0;"
       "background:var(--surface);color:var(--accent);font:600 12.5px/1.2 var(--sans);cursor:pointer;box-shadow:var(--shadow)}"
       ".tp-tab:hover,html.top-peek .tp-tab{background:var(--accent);border-color:var(--accent);color:var(--accent-ink)}"
       "html:not(.m).top-off .app:is([data-view=\"detail\"],[data-view=\"list\"]) .sp-btn{top:calc(var(--sp-top,110px) + 48px)}"
       "html:not(.m).top-off.top-peek #app>header.top{display:flex;position:fixed;top:0;left:0;right:0;z-index:49;box-shadow:0 14px 40px rgba(0,0,0,.2)}"
       "}")
sub(".side-btn{height:30px;", css + ".side-btn{height:30px;")
open('template.html', 'w', encoding='utf-8').write(t)
print('patched template.html (顶部栏 hidden until pointed at)')
