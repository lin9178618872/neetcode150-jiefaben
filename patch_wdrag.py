"""v157 ↔ the page's left and right edges can be dragged (the user: 「请把网站的左右两边变成鼠标可以捉取移动」): on a wide screen two
grips sit on the edges of the centred column (a problem's .sheet, and the 入门基础 / 大厂真题 / 问答本 pages); dragging either one makes
the column wider or narrower on both sides, the width is kept (ls 'sheetW'), a double-click puts the usual width back."""
t = open('template.html', encoding='utf-8').read()

def sub(a, b, n=1):
    global t
    assert t.count(a) == n, (t.count(a), a[:90])
    t = t.replace(a, b)

sub("/* ---------- 📍 接着上次", r"""/* ---------- ↔ v157 the column's left and right edges can be dragged: wider or narrower, kept in this browser ---------- */
const WD_SEL = {detail: ['#detail', '#detail .sheet'], basics: ['#bs', '#bs .bs-wrap'], zhenti: ['#zt', '#zt .zt-wrap'], notebook: ['#nb', '#nb .nb-wrap']};
function wdEls(){ const v = $('#app') && $('#app').dataset.view, s = WD_SEL[v]; return s ? [$(s[0]), $(s[1])] : [null, null]; }
function wdSet(w){
  const de = document.documentElement;
  if (w > 0) { de.style.setProperty('--sheet-w', w + 'px'); de.classList.add('sheet-w'); }
  else { de.style.removeProperty('--sheet-w'); de.classList.remove('sheet-w'); }
}
const WD_RO = typeof ResizeObserver !== 'undefined' ? new ResizeObserver(() => wdPlace()) : null, WD_SEEN = new WeakSet();
function wdPlace(){
  const [sc, box] = wdEls(), hs = document.querySelectorAll('.wdrag');
  [sc, box].forEach(el => { if (el && WD_RO && !WD_SEEN.has(el)) { WD_SEEN.add(el); WD_RO.observe(el); } });   // a page that lays itself out later
  const ok = !!(sc && box && box.offsetParent) && !document.documentElement.classList.contains('m') && innerWidth > 860;
  hs.forEach(h => { h.hidden = !ok; });
  if (!ok) return;
  const r = box.getBoundingClientRect(), s = sc.getBoundingClientRect();
  hs.forEach((h, i) => { h.style.left = Math.round((i ? r.right : r.left) - 8) + 'px'; h.style.top = Math.round(s.top) + 'px'; h.style.height = Math.round(s.height) + 'px'; });
}
function wdDown(e){
  const [sc, box] = wdEls();
  if (!sc || !box || e.button > 0) return;
  e.preventDefault();
  const h = e.currentTarget, de = document.documentElement, r = box.getBoundingClientRect(), mid = (r.left + r.right) / 2;
  try { h.setPointerCapture(e.pointerId); } catch (x) {}
  h.classList.add('on'); de.classList.add('wdragging');
  let w = Math.round(r.width);
  const move = ev => { w = Math.round(Math.max(560, Math.min(sc.clientWidth, 2 * Math.abs(ev.clientX - mid)))); wdSet(w); wdPlace(); };
  const up = () => {
    h.removeEventListener('pointermove', move); h.removeEventListener('pointerup', up); h.removeEventListener('pointercancel', up);
    h.classList.remove('on'); de.classList.remove('wdragging');
    ls.set('sheetW', w); window.dispatchEvent(new Event('resize'));   // the open animation windows measure their new width
  };
  h.addEventListener('pointermove', move); h.addEventListener('pointerup', up); h.addEventListener('pointercancel', up);
}
if (typeof document !== 'undefined') {
  wdSet(+ls.get('sheetW', 0) || 0);
  ['l', 'r'].forEach(k => {
    const h = document.createElement('div');
    h.className = 'wdrag ' + k; h.hidden = true;
    h.title = '按住左右拖动：内容变宽或变窄（两边一起）；双击恢复原来的宽度';
    h.addEventListener('pointerdown', wdDown);
    h.addEventListener('dblclick', () => { wdSet(0); ls.set('sheetW', 0); wdPlace(); window.dispatchEvent(new Event('resize')); });
    document.body.appendChild(h);
  });
  window.addEventListener('resize', wdPlace);
  if (WD_RO) { WD_RO.observe(document.documentElement); WD_RO.observe(document.body); }   // a scrollbar coming or going moves the column
  let wdLate = 0;
  const mo = new MutationObserver(() => { requestAnimationFrame(wdPlace); clearTimeout(wdLate); wdLate = setTimeout(wdPlace, 350); });
  mo.observe(document.documentElement, {attributes: true, attributeFilter: ['class']});
  ['#app', '#detail', '#bs', '#zt', '#nb'].forEach(s => { const el = $(s); if (el) mo.observe(el, {attributes: s === '#app', attributeFilter: s === '#app' ? ['data-view'] : undefined, childList: s !== '#app'}); });
  requestAnimationFrame(wdPlace);
}

/* ---------- 📍 接着上次""")
css = ("html.sheet-w:not(.m) .sheet,html.sheet-w:not(.m) .sheet.wide,html.sheet-w:not(.m) .zt-wrap,html.sheet-w:not(.m) .bs-wrap,html.sheet-w:not(.m) .nb-wrap{max-width:var(--sheet-w)}"
       "html.sheet-w:not(.m) :is(.mini,.vary,.sum-box,.hide-bar,.tiyi){max-width:none}"
       ".wdrag{position:fixed;z-index:40;width:16px;cursor:col-resize;touch-action:none}"
       ".wdrag::before{content:'';position:absolute;top:0;bottom:0;left:7px;width:2px;background:var(--accent);opacity:0;transition:opacity .15s}"
       ".wdrag::after{content:'';position:absolute;top:50%;left:5px;width:6px;height:48px;margin-top:-24px;border-radius:6px;background:var(--line);opacity:.9;transition:background .15s}"
       ".wdrag:hover::before,.wdrag.on::before{opacity:.45}.wdrag:hover::after,.wdrag.on::after{background:var(--accent)}"
       "html.wdragging,html.wdragging *{cursor:col-resize!important;user-select:none!important}"
       "@media (max-width:860px){.wdrag{display:none}}html.m .wdrag{display:none}")
sub(".side-btn{height:30px;", css + ".side-btn{height:30px;")
open('template.html', 'w', encoding='utf-8').write(t)
print('patched template.html (↔ draggable edges)')
