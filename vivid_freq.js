/* ---------- 🏢 大厂考频: how often the big overseas companies ask this problem — LeetCode's company tags as collected by
   github.com/liquidslr/leetcode-company-wise-problems (freq/build_freq.py → p.fq). A row under the problem's tags (each
   company folded under 看每家), a 🔥 count in the list, and a 考频 filter. Nothing is guessed: a problem without a record says so. */
const FQ_META = __FQ_META__;
const FQ_CN = {Google: '谷歌', Amazon: '亚马逊', Microsoft: '微软', Apple: '苹果', Netflix: '奈飞', Bloomberg: '彭博', Uber: '优步',
  LinkedIn: '领英', Nvidia: '英伟达', Oracle: '甲骨文', Airbnb: '爱彼迎'};
const FQ_LV = ['没有记录', '以前考过', '偶尔考', '常考', '高频', '超高频'];
const FQ_WHEN = ['30 天内', '3 个月内', '半年内', '半年以前', '没写时间'];
const FQ_SAY_WHEN = ['最近一次在 30 天内', '最近一次在 3 个月内', '最近一次在半年内', '最近一次在半年以前', '没写是什么时候'];
const FQ_F = [
  {v: 'all', html: '全部', ok: () => true},
  {v: 'hot', html: '🔥 高频', title: '等级是高频或超高频：最近半年很多大厂都考，而且在它们的题里排得靠前', ok: f => f.lv >= 4},
  {v: 'common', html: '常考以上', title: '等级是常考、高频或超高频', ok: f => f.lv >= 3},
  {v: 'cold', html: '半年没考', title: '最近半年这 ' + FQ_META.big.length + ' 家海外大厂都没考过', ok: f => f.lv <= 1}];
const FQ = {open: ls.get('fqOpen', false) === true};
const fqName = c => FQ_CN[c] || c;
function fqOk(p, v){ const o = FQ_F.find(x => x.v === v); return !o || o.ok(p.fq || {lv: 0}); }
/** the 考频 chips above the list, each with how many problems of this list it keeps */
function fqFilterHTML(){
  return '<span class="lbl">考频</span>' + FQ_F.map(o =>
    '<button type="button" class="chip" data-k="fq" data-v="' + o.v + '" aria-pressed="' + (S.f.fq === o.v) + '"' + (o.title ? ' title="' + esc(o.title) + '"' : '') + '>' +
      o.html + (o.v === 'all' ? '' : ' ' + listItems().filter(p => o.ok(p.fq || {lv: 0})).length) + '</button>').join('');
}
/** 🔥N in the list: N = how many of the big companies asked it in the last half year */
function fqMini(p){
  const f = p.fq;
  return f && f.lv >= 2 ? '<span class="fq-b fq-l' + f.lv + '" title="大厂考频：' + FQ_LV[f.lv] + '（最近半年 ' + f.n + ' 家海外大厂考过）">🔥' + f.n + '</span>' : '';
}
function fqMeter(lv){
  let h = '';
  for (let i = 1; i <= 5; i++) h += '<i' + (i <= lv ? ' class="on"' : '') + '></i>';
  return '<span class="fq-m" aria-hidden="true">' + h + '</span>';
}
function fqSum(f){
  const big = FQ_META.big.length;
  if (f.n) return '最近半年，' + big + ' 家海外大厂里有 <b>' + f.n + '</b> 家考过';
  if (f.c.length) return '最近半年这 ' + big + ' 家海外大厂都没考；以前有 <b>' + f.c.length + '</b> 家考过';
  if (f.all) return '这 ' + big + ' 家海外大厂都没考过；有 <b>' + f.all + '</b> 家别的公司考过';
  return 'LeetCode 的公司标签里没有这道题的记录';
}
function fqTable(f){
  const rows = f.c.map(r => {
    const s = r[2] == null ? 0 : r[2] >= 70 ? 3 : r[2] >= 40 ? 2 : 1;
    const size = FQ_META.size6[r[0]];
    return '<tr' + (s ? '' : ' class="old"') + '><td><a class="fq-zt" href="#/zhenti/' + esc(r[0]) + '" title="看' + esc(fqName(r[0])) + '近两年考过的全部题"><b>' + esc(fqName(r[0])) + '</b>' + (FQ_CN[r[0]] ? ' <small>' + esc(r[0]) + '</small>' : '') + '</a></td>' +
      '<td>' + (s ? '<span class="fq-bar"><i class="s' + s + '" style="width:' + r[2] + '%"></i></span><b class="fq-num">' + r[2] + '</b>'
        : '<span class="fq-none">半年里没考' + (r[3] != null ? ' · 以前热度 ' + r[3] : '') + '</span>') + '</td>' +
      '<td class="fq-rk">' + (r[4] ? '<span title="在' + esc(fqName(r[0])) + '最近半年考过的 ' + size + ' 道题里排第 ' + r[4] + ' 名">第 ' + r[4] + ' 名<small> / ' + size + ' 道</small></span>' : '') + '</td>' +
      '<td class="fq-w w' + r[1] + '">' + FQ_WHEN[r[1]] + '</td></tr>';
  }).join('');
  return (rows ? '<table class="fq-t"><thead><tr><th>公司</th><th>最近半年热度（满分 100）</th><th>排第几</th><th>最近一次</th></tr></thead><tbody>' + rows + '</tbody></table>' : '') +
    (f.on ? '<p class="fq-o">最近半年还有 <b>' + f.on + '</b> 家别的公司考过：' + f.o.map(o => esc(o[0])).join('、') + (f.on > f.o.length ? ' 等' : '') + '</p>' : '') +
    '<p class="fq-o">LeetCode 上一共 ' + FQ_META.companies + ' 家公司，其中 <b>' + f.all + '</b> 家标过这道题（不管是什么时候）。</p>' +
    '<p class="fq-o"><a class="fq-zt more" href="#/zhenti">🏢 看这 15 家大厂近两年考过的全部题 →</a>（点上面的公司名，只看那一家）</p>' +
    '<ul class="fq-how">' +
      (f.n ? '<li><b>等级</b>（这题 ' + f.h.toFixed(1) + ' 分）：最近半年每家考过它的大厂，按这题在那家排第几给分——排第 1 名得 1 分，排在最后差不多 0 分——再加起来。5.5 分以上是超高频，3.5 分以上高频，1.5 分以上常考，再少是偶尔考。所以考它的大厂多、在每家又排得靠前，等级才高。</li>' : '') +
      '<li><b>热度</b>是 LeetCode 给的 frequency 分：100 分 = 这家公司在这段时间里被问得最多的那道题，分数越高越常考。每家公司按自己的题算，所以两家公司的分数不能直接比大小。</li>' +
      '<li><b>排第几</b>：把这家公司最近半年考过的题按热度排队，这道题排在第几个（后面是这家一共考了多少道）。排名可以拿来在不同公司之间比。</li>' +
      '<li><b>30 天内、3 个月内、半年内</b>都是从 ' + FQ_META.date + '（这份统计抓下来的那天）往前数的。</li>' +
      '<li>数字来自 LeetCode 英文站的公司标签：做题的人报告「我在某某公司面试时遇到过这题」，LeetCode 把它们统计起来；由 GitHub 上的 ' +
        '<a href="https://github.com/' + FQ_META.repo + '" target="_blank" rel="noopener">' + FQ_META.repo + '</a> 整理。它只说明有人在面试里遇到过，不保证一定会考。</li>' +
    '</ul>';
}
/** the 大厂考频 row under the problem's tags */
function fqHTML(p){
  const f = p.fq;
  if (!f) return '';
  const recent = f.c.filter(r => r[2] != null), old = f.c.filter(r => r[2] == null), more = f.c.length || f.all;
  const many = (rs, k) => rs.length > k ? '<button type="button" class="fq-co more" title="打开「看每家」">还有 ' + (rs.length - k) + ' 家</button>' : '';
  const cos = recent.length ? '<span class="fq-k">热度（满分 100）</span>' + recent.slice(0, 6).map(r => '<span class="fq-co">' + esc(fqName(r[0])) + ' <b>' + r[2] + '</b></span>').join('') + many(recent, 6)
    : old.length ? '<span class="fq-k">以前考过的</span>' + old.slice(0, 6).map(r => '<span class="fq-co">' + esc(fqName(r[0])) + '</span>').join('') + many(old, 6) : '';
  return '<div class="fq fq-l' + f.lv + '">' +
    '<div class="fq-top"><span class="tag">大厂考频</span>' + fqMeter(f.lv) + '<b class="fq-lv">' + FQ_LV[f.lv] + '</b>' +
      '<span class="fq-sum">' + fqSum(f) + '</span>' +
      (more ? '<button type="button" class="fq-more" aria-expanded="' + FQ.open + '">' + (FQ.open ? '收起 ▴' : '看每家 ▾') + '</button>' : '') +
      (speechOK() ? '<button type="button" class="say say-ln" data-say="fq" aria-pressed="false" aria-label="朗读大厂考频" title="朗读大厂考频，再点一下停止">🔊</button>' : '') +
    '</div>' +
    (cos ? '<div class="fq-cos">' + cos + '</div>' : '') +
    (more ? '<div class="fq-panel"' + (FQ.open ? '' : ' hidden') + '>' + fqTable(f) + '</div>' : '') +
  '</div>';
}
/** 🔊: the summary, then each company (when 看每家 is open) or the heat chips */
function fqParts(btn){
  const p = curP(), f = p && p.fq, box = btn.closest('.fq');
  if (!f || !box) return [];
  const parts = [{el: box.querySelector('.fq-top'), text: '大厂考频：' + FQ_LV[f.lv] + '。' + box.querySelector('.fq-sum').textContent + '。'}];
  const panel = box.querySelector('.fq-panel'), cos = box.querySelector('.fq-cos');
  if (panel && !panel.hidden) {
    box.querySelectorAll('.fq-t tbody tr').forEach((tr, k) => {
      const r = f.c[k];
      if (r) parts.push({el: tr, text: fqName(r[0]) + '：' + (r[2] != null ? '热度 ' + r[2] + ' 分，在它最近半年考过的 ' + FQ_META.size6[r[0]] + ' 道题里排第 ' + r[4] + ' 名，' : '最近半年没考，') + FQ_SAY_WHEN[r[1]] + '。'});
    });
  } else if (cos) {
    const recent = f.c.filter(r => r[2] != null);
    parts.push({el: cos, text: recent.length ? '热度满分 100 分。' + recent.slice(0, 6).map(r => fqName(r[0]) + ' ' + r[2] + ' 分').join('，') + '。'
      : '以前考过的有：' + f.c.slice(0, 6).map(r => fqName(r[0])).join('，') + '。'});
  }
  return parts;
}
/** 看每家 opened or closed: the choice is kept for the next problems */
function fqSet(box, open){
  FQ.open = open; ls.set('fqOpen', open);
  const panel = box.querySelector('.fq-panel'), b = box.querySelector('.fq-more');
  if (panel) panel.hidden = !open;
  if (b) { b.setAttribute('aria-expanded', open); b.textContent = open ? '收起 ▴' : '看每家 ▾'; }
}
if (typeof document !== 'undefined') document.addEventListener('click', e => {
  const b = e.target.closest && e.target.closest('.fq-more, .fq-co.more');
  if (!b || !b.closest('.fq')) return;
  fqSet(b.closest('.fq'), b.classList.contains('fq-more') ? !FQ.open : true);
});
