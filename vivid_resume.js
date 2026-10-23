/* ---------- 📍 接着上次：the page remembers where you were (which page / problem and how far down) and opens there again ----------
   The user asked for it (2026-10-12). Saved in this browser only (ls 'resume' = {h: hash, s: scrollTop of the view's own
   scroller, w: window.scrollY, t}), a moment after you stop scrolling, on every page change and when the tab is hidden or closed.
   On open: only when the address has no #place of its own (a link to a problem wins); then the same hash and scroll come back. */
const RESUME = {on: false, timer: null};
const RESUME_BOX = {detail: '#detail', basics: '#bs', zhenti: '#zt', notebook: '#nb', list: '#list'};
function resumeBox(){ const v = $('#app') && $('#app').dataset.view; return v && RESUME_BOX[v] ? $(RESUME_BOX[v]) : null; }
function resumeSave(){
  if (RESUME.on) return;                                   // not while putting the old place back
  try {
    const box = resumeBox();
    ls.set('resume', {h: location.hash || '', s: box ? Math.round(box.scrollTop) : 0, w: Math.round(window.scrollY || 0), t: Date.now()});
  } catch (e) {}
}
function resumeSoon(){ clearTimeout(RESUME.timer); RESUME.timer = setTimeout(resumeSave, 400); }
/** before the first route(): an address without a #place opens the remembered one (no hashchange: replaceState) */
function resumeBoot(){
  const r = ls.get('resume', null);
  if (!r || !r.h || r.h === '#' || r.h === '#/' || location.hash) return null;
  try { history.replaceState(null, '', r.h); } catch (e) { location.hash = r.h; }
  RESUME.on = true;
  return r;
}
/** after the first route(): scroll back (twice more, for anything that draws a little later), then say so */
function resumeAfter(r){
  if (!r) return;
  const put = () => { const box = resumeBox(); if (box && r.s) box.scrollTop = r.s; if (r.w) window.scrollTo(0, r.w); };
  put();
  requestAnimationFrame(put);
  setTimeout(() => { put(); RESUME.on = false; if (r.s > 40 || r.w > 40 || (r.h || '').length > 2) toast('📍 接着上次看到的地方'); }, 350);
}
if (typeof document !== 'undefined') {
  window.addEventListener('scroll', resumeSoon, {passive: true});
  document.addEventListener('scroll', resumeSoon, {capture: true, passive: true});   // the views' own scrollers (#detail, #bs …)
  window.addEventListener('hashchange', () => setTimeout(resumeSave, 80));
  window.addEventListener('pagehide', resumeSave);
  document.addEventListener('visibilitychange', () => { if (document.hidden) resumeSave(); });
}
