/* ---------- 画面放得下：每个动画窗口按它最大的那一步定好大小，太高就把画面整体缩小，不用在窗口里往下拉 ----------
   Every picture of an animation is drawn once, out of sight, to find the tallest one. The picture box keeps that height from
   step 1 on (nothing below it jumps), and when that is taller than the screen allows, the picture shrinks (CSS zoom) until
   it fits. The buttons above it keep their size. flipPlay() divides its moves by the zoom (data-zoom). */
const FIT = {key: null, w: 0, h: 0, gen: 0, timer: null};
/** a hidden box with the same width and styles as `like`, inside `host`, for measuring */
function fitMeasurer(host, like, tag){
  const cls = 'fm-' + (tag || 'a');
  let m = host.querySelector(':scope > .' + cls);
  if (!m) {
    m = document.createElement('div');
    m.setAttribute('aria-hidden', 'true');
    host.appendChild(m);
  }
  m.className = like.className.replace(/\bfit-measure\b|\bfm-\w+/g, '') + ' fit-measure ' + cls;
  m.style.width = like.getBoundingClientRect().width / (Number(like.dataset.zoom) || 1) + 'px';
  return m;
}
/** measure the pictures pics[0..] (functions returning HTML) in small pieces; done(maxHeight) after each piece that grew */
function fitMeasure(host, likeSel, pics, gen, onGrow){
  let at = 0, best = 0;
  const work = () => {
    if (gen !== FIT.gen || !host.isConnected) return;
    const like = host.querySelector(likeSel);
    if (!like) return;
    const m = fitMeasurer(host, like), t0 = performance.now();
    let grew = false;
    while (at < pics.length && performance.now() - t0 < 14) {
      try { m.innerHTML = pics[at](); } catch (e) { m.innerHTML = ''; }
      at++;
      const h = m.offsetHeight;
      if (h > best) { best = h; grew = true; }
    }
    m.innerHTML = '';
    if (grew) onGrow(best);
    if (at < pics.length) FIT.timer = setTimeout(work, 16);
    else m.remove();
  };
  work();
}
/** shrink `box` (its natural tallest height is h) so that the whole window `win` (allowed room px) needs no scrolling */
function fitZoom(win, box, h, room, reserve){
  if (!box || !h) return 1;
  const cur = box.getBoundingClientRect().height;
  const other = Math.max(0, win.scrollHeight - cur) + (reserve || 0);
  let z = Math.min(1, (room - other - 16) / h);
  z = z > 0.97 ? 1 : Math.max(0.42, Math.round(z * 100) / 100);
  box.style.zoom = z === 1 ? '' : String(z);
  box.dataset.zoom = String(z);
  box.style.minHeight = h + 'px';
  return z;
}
/** the picture of step i of a recording, the way 运行动画 draws it */
function fitVarsHTML(tr, sol, i){
  const steps = tr.steps, state = traceState(tr, i), keep = keepOf(steps, i), order = traceOrder(tr);
  const ctx = animCtx(sol.c, state, order, null), ctxKeep = animCtx(sol.c, keep, order, null);
  ctx.whole = ctxKeep.whole = wholeTree(tr);
  const names = order.filter(n => n in keep), active = names.filter(n => n in state);
  return names.length ? wholeTreeRow(tr, state, active, ctx) + varsBlock({names: names, state: state, keep: keep, ctx: ctx, ctxKeep: ctxKeep, hot: new Set(), marks: {}, ret: tr.ret})
    : '<span class="anim-empty">这一步还没有任何东西</span>';
}
/** the room the side panel / the page gives the 运行动画 window */
function fitRoom(el){
  if (getComputedStyle(el).position === 'sticky') return parseFloat(el.style.maxHeight) || el.clientHeight;
  const sc = scrollerOf(el), scroll = sc && sc.scrollHeight > sc.clientHeight + 2 && /auto|scroll/.test(getComputedStyle(sc).overflowY);
  return Math.max(320, (scroll ? sc.clientHeight : window.innerHeight) - 16);
}
/** 运行动画 and 播放讲解 share #anim: size its picture box for the tallest step of this recording */
function fitAnim(el, tr, sol){
  const vars = el && el.querySelector('.anim-vars:not(.fit-measure)');
  if (!vars || !tr || !tr.steps || !tr.steps.length) return;
  const apply = () => {
    const v = el.querySelector('.anim-vars:not(.fit-measure)');
    const fin = !el.querySelector('.anim-final') && tr.ret !== undefined && tr.ret !== null ? FIT.finH : 0;   // the answer box shows up at the end
    if (v) fitZoom(el, v, FIT.h, fitRoom(el), fin);
  };
  const w = Math.round(vars.getBoundingClientRect().width / (Number(vars.dataset.zoom) || 1));
  if (FIT.key === tr && Math.abs(FIT.w - w) < 4) { apply(); return; }
  clearTimeout(FIT.timer);
  FIT.key = tr; FIT.w = w; FIT.h = 0; FIT.finH = 0;
  const gen = ++FIT.gen, n = tr.steps.length;
  if (tr.ret !== undefined && tr.ret !== null) {
    const m = fitMeasurer(el, vars);
    m.innerHTML = finalHTML(tr.ret);
    FIT.finH = m.offsetHeight + 8;
    m.remove();
  }
  // the last step first (usually the biggest picture), then all the others in the background: it opens paused anyway
  const pics = [() => fitVarsHTML(tr, sol, n - 1)];
  for (let k = 0; k < n - 1; k++) pics.push(() => fitVarsHTML(tr, sol, k));
  fitMeasure(el, '.anim-vars:not(.fit-measure)', pics, gen, h => { FIT.h = h; apply(); });
}
/** scroll the page (or the detail pane) just enough to show all of el, once, when the reader opens it */
function fitIntoView(el){
  if (!el) return;
  const sc = scrollerOf(el), scroll = sc && sc.scrollHeight > sc.clientHeight + 2 && /auto|scroll/.test(getComputedStyle(sc).overflowY);
  const r = el.getBoundingClientRect();
  const top = scroll ? sc.getBoundingClientRect().top : 0, bottom = scroll ? sc.getBoundingClientRect().bottom : window.innerHeight;
  if (r.bottom <= bottom - 8 && r.top >= top) return;
  const by = Math.min(r.bottom - (bottom - 12), r.top - (top + 8));
  if (scroll) sc.scrollBy({top: by, behavior: 'auto'}); else window.scrollBy({top: by, behavior: 'auto'});
}
if (typeof window !== 'undefined') window.addEventListener('resize', () => {
  clearTimeout(FIT.rz);
  FIT.rz = setTimeout(() => {
    const el = $('#anim');
    if (el && !el.hidden && FIT.key) { FIT.key = null; const sol = solsFor(curP())[S.sol]; if (sol && sol.tr) fitAnim(el, sol.tr, sol); }
    if (document.querySelector('.lv-back') && typeof lvFit === 'function') lvFit(true);
    if (document.getElementById('taBox') && typeof taFit === 'function') taFit();
  }, 200);
});
