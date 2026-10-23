/* ---------- 📱 手机版：同一份内容，排成手机上好看、好点的样子 ----------
   <html class="m"> turns it on (vivid_mobile.css): on a phone by itself; anywhere with the 📱 button (remembered, ls 'mobile').
   On a wide screen it shows as a phone-wide column in the middle, so it can be tried on a computer. Phone mode has a thin
   top bar (back, the problem, ☰ menu, and chips that jump to 题意 / 宝宝 / 热身 / 解法 / 总结 / 多变), a bottom bar (上一题, 掌握, 下一题),
   and 运行动画 opens over the whole screen with the line about to run and its explanation. */
const MOB = {on: false, menu: false};
function mobAuto(){
  try { return window.matchMedia('(max-width:700px)').matches || (window.matchMedia('(pointer:coarse)').matches && Math.min(screen.width, screen.height) <= 820); }
  catch (e) { return false; }
}
function mobWanted(){ const v = ls.get('mobile', null); return v === true || v === false ? v : mobAuto(); }
/** the one-column layout: a phone, a narrow window, or 手机版 on a wide one */
function isNarrow(){ return MOB.on || window.matchMedia('(max-width:860px)').matches; }
const MOB_SECS = [['题意', '#detail .title-block'], ['宝宝', '#detail .mini.lv-baby'], ['热身', '#detail .mini.lv-mini'], ['解法', '#detail .sols'], ['总结', '#detail .sum-box'], ['多变', '#detail .vary'], ['打分', '#rate']];
function mobSet(on, save){
  MOB.on = !!on;
  document.documentElement.classList.toggle('m', MOB.on);
  if (save) ls.set('mobile', MOB.on);
  const sw = document.getElementById('mobSw'); if (sw) sw.textContent = MOB.on ? '💻 电脑版' : '📱 手机版';
  mobMenu(false);
  mobBars();
}
/** the top bar, the section chips and the bottom bar for what is on screen now */
function mobBars(){
  const top = document.getElementById('mtop'), nav = document.getElementById('mnav');
  if (!top || !nav) return;
  const view = $('#app').dataset.view, p = curP(), detail = view === 'detail' && p;
  top.querySelector('#mtBack').hidden = view === 'list';
  top.querySelector('#mtTitle').innerHTML = detail
    ? '<b>' + esc((p.n ? p.n + '. ' : '') + p.name) + '</b>' + (p.cn ? '<small>' + esc(p.cn) + '</small>' : '')
    : view === 'basics' ? '<b>入门基础</b>' : view === 'notebook' ? '<b>问答本</b>' : '<b>NeetCode 150 解法本</b><small>' + esc(($('#brandSub') || {}).textContent || '') + '</small>';
  top.querySelector('#mtSecs').innerHTML = detail ? MOB_SECS.filter(x => document.querySelector(x[1]))
    .map(x => '<button type="button" class="mt-sec" data-go="' + x[1] + '">' + x[0] + '</button>').join('') : '';
  top.classList.toggle('secs', !!detail);
  nav.hidden = !detail;
  if (!detail) { nav.innerHTML = ''; return; }
  const st = statusOf(p.id);
  nav.innerHTML = '<button type="button" class="mn-step" data-step="-1" aria-label="上一题">‹ 上一题</button>' +
    [['forgot', '忘了'], ['fuzzy', '模糊'], ['got', '掌握']].map(([k, t]) => '<button type="button" class="mn-rate ' + k + '" data-s="' + k + '" aria-pressed="' + (st === k) + '">' + t + '</button>').join('') +
    '<button type="button" class="mn-step" data-step="1" aria-label="下一题">下一题 ›</button>';
}
function mobMenu(open){
  const m = document.getElementById('mmenu');
  if (!m) return;
  MOB.menu = !!open;
  m.hidden = !open;
  if (!open) return;
  const recall = document.getElementById('recall');
  m.innerHTML = '<div class="mm-sheet" role="dialog" aria-label="菜单">' +
    '<div class="mm-h"><b>菜单</b><button type="button" class="mt-btn" data-mm="close" aria-label="关上菜单">✕</button></div>' +
    '<div class="mm-prog">' + (($('#legend') || {}).innerHTML || '') + '</div>' +
    '<a class="mm-row" href="#/">📋 题目列表</a>' +
    '<a class="mm-row" href="#/basics">📚 入门基础</a>' +
    '<a class="mm-row" href="#/notebook">📒 问答本 <span>' + esc((($('#nbCount') || {}).textContent) || '0') + '</span></a>' +
    '<button type="button" class="mm-row" data-mm="random">🎲 随机抽一题</button>' +
    (recall ? '<label class="mm-row"><input type="checkbox" data-mm="recall"' + (recall.checked ? ' checked' : '') + '> 🙈 先遮住代码</label>' : '') +
    '<button type="button" class="mm-row" data-mm="desk">💻 换成电脑版</button>' +
    '<p class="mm-note">在手机上会自动用手机版；你选过的会记住。</p>' +
  '</div>';
}
function mobInit(){
  const app = $('#app');
  if (!app || document.getElementById('mtop')) return;
  app.insertAdjacentHTML('afterbegin', '<div class="mtop" id="mtop">' +
    '<div class="mt-row"><button type="button" class="mt-btn" id="mtBack" aria-label="回到题目列表">‹</button>' +
    '<div class="mt-title" id="mtTitle"></div><button type="button" class="mt-btn" id="mtMenu" aria-label="菜单">☰</button></div>' +
    '<div class="mt-secs" id="mtSecs"></div></div>');
  app.insertAdjacentHTML('beforeend', '<nav class="mnav" id="mnav" hidden aria-label="上一题、打分、下一题"></nav>');
  document.body.insertAdjacentHTML('beforeend', '<div class="mmenu" id="mmenu" hidden></div>');
  const tr = document.querySelector('.top-right');
  if (tr) tr.insertAdjacentHTML('afterbegin', '<button type="button" class="mob-sw" id="mobSw" title="换成手机好用的样子（在手机上会自动用这个）">📱 手机版</button>');
  document.getElementById('mobSw').onclick = () => mobSet(!MOB.on, true);
  document.getElementById('mtBack').onclick = () => { location.hash = '#/'; };
  document.getElementById('mtMenu').onclick = () => mobMenu(!MOB.menu);
  document.getElementById('mtSecs').onclick = e => {
    const b = e.target.closest('.mt-sec'), el = b && document.querySelector(b.dataset.go);
    if (el) el.scrollIntoView({block: 'start', behavior: 'auto'});     // only when you tap it
  };
  document.getElementById('mnav').onclick = e => {
    const s = e.target.closest('.mn-step'), r = e.target.closest('.mn-rate');
    if (s) step(+s.dataset.step);
    else if (r) { rate(r.dataset.s); mobBars(); }
  };
  document.getElementById('mmenu').onclick = e => {
    const t = e.target, k = t.closest && t.closest('[data-mm]');
    if (t.id === 'mmenu' || (k && k.dataset.mm === 'close')) { mobMenu(false); return; }
    if (t.closest && t.closest('a.mm-row')) { mobMenu(false); return; }
    if (!k) return;
    if (k.dataset.mm === 'random') { mobMenu(false); random(); }
    else if (k.dataset.mm === 'desk') mobSet(false, true);
  };
  document.getElementById('mmenu').onchange = e => {
    if (e.target.dataset.mm !== 'recall') return;
    const r = document.getElementById('recall');
    if (r && r.checked !== e.target.checked) r.click();
  };
  mobSet(mobWanted(), false);
}
if (typeof document !== 'undefined') {
  document.addEventListener('keydown', e => { if (e.key === 'Escape' && MOB.menu) mobMenu(false); });
  window.addEventListener('resize', () => { if (ls.get('mobile', null) === null && mobAuto() !== MOB.on) mobSet(mobAuto(), false); });
}
