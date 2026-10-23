/* ---------- 画面放得下：每个动画窗口按它最大的那一步定好大小，太高就把画面整体缩小，不用在窗口里往下拉 ----------
   Every picture of an animation is drawn once, out of sight, to find the tallest one. The picture box keeps that height from
   step 1 on (nothing below it jumps), and when that is taller than the screen allows, the picture shrinks (CSS zoom) until
   it fits. The buttons above it keep their size. flipPlay() divides its moves by the zoom (data-zoom). */
const FIT = {rz: null};   // the resize timer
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
/** the room the side panel / the page gives the 运行动画 window */
function fitRoom(el){
  if (getComputedStyle(el).position === 'sticky') return parseFloat(el.style.maxHeight) || el.clientHeight;
  const sc = scrollerOf(el), scroll = sc && sc.scrollHeight > sc.clientHeight + 2 && /auto|scroll/.test(getComputedStyle(sc).overflowY);
  return Math.max(320, (scroll ? sc.clientHeight : window.innerHeight) - 16);
}
/** how tall the picture v inside the side panel e (运行动画, 播放讲解) may be, so the panel needs no scrolling inside.
    On a phone 运行动画 covers the whole screen (.asheet, vivid_mobile.css): that box is always as tall as the screen, so what
    is in it is added up instead of read from its scrollHeight */
function panelRoomFor(e, v){
  const cs = getComputedStyle(e), b = (parseFloat(cs.borderTopWidth) || 0) + (parseFloat(cs.borderBottomWidth) || 0);
  if (e.classList.contains('asheet')) {
    const kids = [...e.children].filter(k => !k.classList.contains('fit-measure') && k.getClientRects().length && !/absolute|fixed/.test(getComputedStyle(k).position));
    const inside = kids.reduce((s, k) => s + k.getBoundingClientRect().height, 0) + Math.max(0, kids.length - 1) * (parseFloat(cs.rowGap) || 0) +
      (parseFloat(cs.paddingTop) || 0) + (parseFloat(cs.paddingBottom) || 0);
    return e.getBoundingClientRect().height - b - (inside - v.getBoundingClientRect().height) - 2;
  }
  return fitRoom(e) - (e.scrollHeight + b - v.getBoundingClientRect().height) - 2;
}
/* ---------- 每一步一样大 (运行动画, 播放讲解, 题意动画): draw every step of a window out of sight, keep each of its boxes as tall
   as that box's tallest step from then on, and shrink the picture (zoom) when the window would otherwise not fit ----------
   o.st       where the results live, so a window that is drawn again keeps them: {h: {part: px}, z, done, busy}
   o.host()   the element the hidden measuring boxes go in (position: relative)
   o.order    the steps, in the order to measure them (the biggest step first: usually the last)
   o.parts    {name: () => that box on screen}; o.pic(i) → {name: what that box shows at step i}
   o.zoom     the part that may shrink; o.room() how tall it may be on screen right now, everything else as it is
   o.apply()  put o.st onto the boxes on screen; o.alive() false once this window is gone
   o.retry(q) (optional) after the first round, with q = room / the zoom part's height: true when it has laid the picture
              out another way (two names to a line), so every step is measured again
   Thin borders and small text do not shrink exactly in step with zoom, so a shrunk picture is measured again at its zoom
   (up to eight rounds). A round runs in slices of 14ms; while it runs the boxes may only grow. Heights are whole pixels,
   rounded up, measured at the exact width of each box. */
function fitSteps(o){
  const st = o.st, gen = st.gen = (st.gen || 0) + 1, up = x => Math.ceil(x - 0.01), names = Object.keys(o.parts);
  clearTimeout(st.timer);
  st.h = {}; st.z = 1; st.done = false; st.busy = true;
  names.forEach(k => { st.h[k] = 0; });
  let z = 1, round = 1, at = 0, hz = 0;
  const work = () => {
    if (gen !== st.gen) return;
    const host = o.host();
    if (!host || !host.isConnected || !o.alive()) { st.busy = false; return; }
    const ms = [];
    (round === 1 ? names : [o.zoom]).forEach(k => {
      const el = o.parts[k]();
      if (!el) return;
      const zz = k === o.zoom ? z : 1, m = fitMeasurer(host, el, 'p' + k);
      m.style.zoom = String(zz);
      m.style.width = (el.getBoundingClientRect().width - 0.02) / zz + 'px';
      ms.push({k: k, m: m, zz: zz});
    });
    const t0 = performance.now();
    let grew = false;
    while (at < o.order.length && performance.now() - t0 < 14) {
      const pic = o.pic(o.order[at++]);
      ms.forEach(x => {
        x.m.innerHTML = pic[x.k] || '';
        const h = up(x.m.getBoundingClientRect().height / x.zz);
        if (round > 1) { if (h > hz) hz = h; }
        else if (h > st.h[x.k]) { st.h[x.k] = h; grew = true; }
      });
    }
    ms.forEach(x => x.m.remove());
    if (at < o.order.length) {                              // more to measure
      if (grew) o.apply();
      st.timer = setTimeout(work, 16);
      return;
    }
    if (round > 1) st.h[o.zoom] = hz;
    st.z = z;
    o.apply();
    if (round === 1 && o.retry && st.h[o.zoom] > 0 && o.retry(o.room() / st.h[o.zoom])) {
      names.forEach(k => { st.h[k] = 0; }); at = 0;
      st.timer = setTimeout(work, 16);
      return;
    }
    // does the picture fit at this zoom? after round 1 it only ever shrinks (a little extra each time, so it ends inside)
    const q = st.h[o.zoom] > 0 ? o.room() / (st.h[o.zoom] * z) : 1;
    let z2 = round === 1 ? Math.min(1, q) : q < 1 ? z * q * 0.98 : z;
    z2 = z2 >= 1 ? 1 : Math.max(0.42, Math.floor(z2 * 100) / 100);
    if (round < 8 && z2 !== z && !(z <= 0.42 && z2 <= z)) {
      z = z2; round++; at = 0; hz = 0;
      st.z = z; o.apply();                                  // shrink right away; the next round measures it exactly
      st.timer = setTimeout(work, 16);
      return;
    }
    st.done = true; st.busy = false;
  };
  work();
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
    const el = $('#anim'), sol = curP() && solsFor(curP())[S.sol];
    if (el && !el.hidden && sol && ANIM.on && ANIM.tr) { fitPanel(); animFit(el, ANIM.tr, sol); }        // 运行动画 (vivid_render.js)
    else if (el && !el.hidden && sol && sol.tr && PLAY.on && PLAY.scene) { fitPanel(); playFit(el, sol.tr, sol); }   // 播放讲解 (vivid_play.js)
    if (document.querySelector('.lv-back') && typeof lvFit === 'function') lvFit(true);
    if (document.getElementById('taBox') && typeof taFit === 'function') taFit();
  }, 200);
});
