/* ---------- 🌱 v117 新手友好版 (the user: 「帮我优化改成整个网站对新手友好版」):
   (1) 🌱 新手模式 (on by default, ls 'newbie'): html.nb hides the advanced parts — 考频 filter, English, 🔍 对比 buttons,
       复习知识点 chips, 骨架 / 遮住解析 / 聚焦, 对比同类题, 🔀 一题多变 + 🏢 面试追问 (a card says 第二轮再做), 接着刷, 快捷键;
   (2) 📅 今天学什么: problems due for review (忘了 1 天, 模糊 3 天, 掌握 7 天 after the last rating) + the next 2 new ones
       in course order (NeetCode 150 → 代码随想录 → 接着刷 → 大厂真题);
   (3) 📘 怎么学: the study method, shown once on the first visit. ---------- */
const NBM = {on: true, tab: 'today'};
const NB_GAP = {forgot: 1, fuzzy: 3, got: 7};
function nbSet(on, quiet){
  NBM.on = !!on; ls.set('newbie', NBM.on);
  document.documentElement.classList.toggle('nbm', NBM.on);
  const sw = document.getElementById('nbSw'); if (sw) sw.checked = NBM.on;
  if (!quiet) { if (S.cur && typeof renderDetail === 'function') renderDetail(); toast(NBM.on ? '🌱 新手模式：只留主线，进阶内容先藏起来' : '已关掉新手模式：所有内容都显示'); }
}
function nbDays(t){
  if (!t) return 0;
  const [y, m, d] = t.split('-').map(Number), a = new Date(y, m - 1, d), n = new Date();
  return Math.round((new Date(n.getFullYear(), n.getMonth(), n.getDate()) - a) / 864e5);
}
/** due for review: [{p, s, ago, late}] most overdue first */
function nbDue(){
  const out = [];
  DATA.forEach(p => {
    const r = S.prog[p.id]; if (!r || !NB_GAP[r.s]) return;
    const ago = nbDays(r.t), late = ago - NB_GAP[r.s];
    if (late >= 0) out.push({p, s: r.s, ago, late});
  });
  const w = {forgot: 0, fuzzy: 1, got: 2};
  return out.sort((a, b) => (w[a.s] - w[b.s]) || (b.late - a.late));
}
/** the next n problems never rated, in course order */
function nbNew(n){
  const at = courseAt();
  return DATA.filter(p => statusOf(p.id) === 'new').sort((a, b) => at.get(a.id) - at.get(b.id)).slice(0, n);
}
function nbDoneToday(){ const t = today(); return DATA.filter(p => S.prog[p.id] && S.prog[p.id].t === t).length; }
function nbBadge(){
  const b = document.getElementById('nbTodayN'); if (!b) return;
  const n = nbDue().length; b.textContent = n; b.hidden = !n;
}
function nbRow(p, note){
  return '<li><a class="nbp-q" href="#/' + esc(p.id) + '" data-nbgo="1"><span class="nbp-n">' + esc((p.n ? p.n + '. ' : '') + p.name) + '</span>' +
    (p.cn ? '<span class="nbp-cn">' + esc(p.cn) + '</span>' : '') + '<span class="nbp-note">' + note + '</span></a></li>';
}
function nbTodayHTML(){
  const due = nbDue(), fresh = nbNew(2), done = nbDoneToday();
  const lbl = p => esc(LISTS[p.src] ? LISTS[p.src].label : '') + ' · ' + esc(p.cat);
  return '<div class="nbp-sum"><b>今天：复习 ' + due.length + ' 题 + 学 ' + fresh.length + ' 道新题</b>' +
      (done ? '<span>今天已经做了 ' + done + ' 题 👍</span>' : '<span>先复习，再学新题</span>') + '</div>' +
    '<section class="nbp-sec"><h4>🔁 该复习了' + (due.length ? '（' + due.length + '）' : '') + '</h4>' +
      (due.length ? '<ul class="nbp-list">' + due.slice(0, 12).map(x => nbRow(x.p, '<i class="st ' + x.s + '">' + ST_CN[x.s] + '</i>' + x.ago + ' 天前 · ' + lbl(x.p))).join('') + '</ul>' +
        (due.length > 12 ? '<p class="nbp-more">还有 ' + (due.length - 12) + ' 题，先做完上面这些</p>' : '') +
        '<p class="nbp-tip">复习只做两件事：打开「先遮住代码」把原题重写一遍，再默写 ★ 关键行。做完重新打分。</p>'
      : '<p class="nbp-empty">今天没有要复习的题 ✅' + (Object.keys(S.prog).length ? '' : '（打过分的题，到时间会出现在这里）') + '</p>') + '</section>' +
    '<section class="nbp-sec"><h4>🆕 今天学新题</h4>' +
      (fresh.length ? '<ul class="nbp-list">' + fresh.map(p => nbRow(p, lbl(p))).join('') + '</ul>' : '<p class="nbp-empty">全部题目都学过了 🎉</p>') +
      '<p class="nbp-tip">新手每天 1～2 道新题就够了。每题照「📘 怎么学」的 6 步走，做完在页面最下面打分。</p></section>' +
    '<p class="nbp-rule">复习时间：<i class="st forgot">忘了</i> 隔 1 天，<i class="st fuzzy">模糊</i> 隔 3 天，<i class="st got">掌握</i> 隔 7 天。</p>';
}
function nbHowHTML(){
  const st = (n, t, d) => '<li><b>' + n + ' ' + t + '</b><span>' + d + '</span></li>';
  return '<section class="nbp-sec"><h4>每道题照这 6 步走（30～45 分钟）</h4><ol class="nbp-steps">' +
      st('①', '读懂题目', '看「📖 题目在说什么」和例子，例子看不懂就点「🤔 为什么？」。') +
      st('②', '看口诀', '「⭐ 这题的口诀」一句话告诉你这题靠什么解。先别点开关键代码。') +
      st('③', '做 🍼 宝宝题', '在框里自己写，按「▶ 运行我的代码」。写不出来按顺序求助：💡 提示 → 👀 看答案和解析 → 🎬 答案动画。看完关掉答案，自己再写一遍。') +
      st('④', '做 🧩 热身小题', '方法一样。做完点「🪜 怎么变成原题」，看离原题还差几步。') +
      st('⑤', '自己写原题', '打开「先遮住代码」（电脑在顶部，手机在 ☰ 菜单里），从头写。写完或卡住再看「我的解法」和「▶ 运行动画」，然后点开 ⭐ 对答案，用「✎ 默写关键行」默写一遍。') +
      st('⑥', '打分', '在页面最下面诚实地点「忘了 / 模糊 / 掌握」，网站会按这个安排复习。') +
    '</ol></section>' +
    '<section class="nbp-sec"><h4>每天怎么安排</h4><ul class="nbp-plain">' +
      '<li>打开网站先点「📅 今天学什么」（手机在 ☰ 菜单里）：先复习，再学 1～2 道新题。</li>' +
      '<li>按顺序学：Python 还不熟先看「入门基础」；然后 NeetCode 150 从第一类开始，做完一轮再做代码随想录、接着刷，大厂真题放最后。</li>' +
      '<li>关键行旁边写着「✅ 学过了」的，说明这招前面学过，扫一眼就好，不用再学。</li>' +
    '</ul></section>' +
    '<section class="nbp-sec"><h4>卡住了怎么办</h4><ul class="nbp-plain">' +
      '<li>卡在某一行：点那一行旁边的 🎬，看它在例子上一步一步怎么跑。</li>' +
      '<li>卡在整道题：退回去重做宝宝题和热身小题，它们就是把原题拆开的台阶。</li>' +
      '<li>还是不懂：点「💬 问 Claude」直接问。</li>' +
    '</ul></section>' +
    '<section class="nbp-sec"><h4>第二轮再加深</h4><ul class="nbp-plain">' +
      '<li>「🌱 新手模式」开着时，一题多变、大厂面试追问、English、对比这些进阶内容先藏起来，页面更短。</li>' +
      '<li>一轮做完、题目都会了，再关掉新手模式，去做两道变形题和面试追问，能做出来就说明真的懂了。</li>' +
    '</ul></section>';
}
function nbOpen(tab){
  NBM.tab = tab || NBM.tab;
  let el = document.getElementById('nbPanel');
  if (!el) {
    document.body.insertAdjacentHTML('beforeend', '<div class="nbp-back" id="nbPanel" hidden><div class="nbp" role="dialog" aria-modal="true" aria-label="新手学习">' +
      '<div class="nbp-h"><div class="nbp-tabs" role="tablist"><button type="button" role="tab" data-nbtab="today">📅 今天学什么</button><button type="button" role="tab" data-nbtab="how">📘 怎么学</button></div>' +
      '<button type="button" class="nbp-x" data-nbx="1" aria-label="关上">✕</button></div><div class="nbp-body" id="nbBody"></div>' +
      '<label class="nbp-sw"><input type="checkbox" id="nbSw2"> 🌱 新手模式（只留主线，进阶内容先藏起来）</label></div></div>');
    el = document.getElementById('nbPanel');
  }
  el.querySelectorAll('[data-nbtab]').forEach(b => b.setAttribute('aria-selected', b.dataset.nbtab === NBM.tab));
  document.getElementById('nbBody').innerHTML = NBM.tab === 'how' ? nbHowHTML() : nbTodayHTML();
  document.getElementById('nbSw2').checked = NBM.on;
  el.hidden = false; nbBadge();
  document.getElementById('nbBody').scrollTop = 0;
}
function nbClose(){ const el = document.getElementById('nbPanel'); if (el) el.hidden = true; }
/** the card standing in for 🔀 一题多变 while 新手模式 is on */
function nbLaterHTML(p){
  return p && p.vary && p.vary.length ? '<section class="nb-later"><b>🔀 一题多变 和 🏢 大厂面试追问：第二轮再做</b>' +
    '<span>新手模式先把它们藏起来了。这题会了以后，关掉「🌱 新手模式」就能看到。</span><button type="button" class="nb-off">现在就看</button></section>' : '';
}
if (typeof document !== 'undefined') {
  NBM.on = ls.get('newbie', true) !== false;
  document.documentElement.classList.toggle('nbm', NBM.on);
  document.addEventListener('click', e => {
    const t = e.target;
    if (!t.closest) return;
    if (t.closest('#nbTodayBtn')) { nbOpen('today'); return; }
    if (t.closest('#nbHowBtn')) { nbOpen('how'); return; }
    const tb = t.closest('[data-nbtab]'); if (tb) { nbOpen(tb.dataset.nbtab); return; }
    if (t.id === 'nbPanel' || t.closest('[data-nbx]') || t.closest('[data-nbgo]')) { nbClose(); return; }
    if (t.closest('.nb-off')) { nbSet(false); return; }
  });
  document.addEventListener('change', e => {
    if (e.target.id === 'nbSw' || e.target.id === 'nbSw2') nbSet(e.target.checked);
  });
  document.addEventListener('keydown', e => { if (e.key === 'Escape') nbClose(); });
  setTimeout(() => {
    const sw = document.getElementById('nbSw'); if (sw) sw.checked = NBM.on;
    nbBadge();
    // 📘 怎么学 no longer opens by itself (the user: 「先把这个隐藏起来」); it opens from its button
  }, 600);
}
