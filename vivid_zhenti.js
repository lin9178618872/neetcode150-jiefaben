/* ---------- 🏢 大厂真题 (v81: the user asked for the US big companies' SDE interview questions of the last two years and chose a
   page for them). Pick one of the 15 big overseas companies, or all 15 together, and a time window — 最近 30 天 / 3 个月 /
   半年 / 近两年 / 全部 — to see the problems it asked, most asked first: LeetCode's company tags as collected by
   github.com/liquidslr/leetcode-company-wise-problems (freq/build_zhenti.py → #nc-zt, gzip; algorithm problems only).
   A problem this site has opens its page (all its explanations, its review dot); the others link to LeetCode and 力扣.
   近两年 = four snapshots' 6-month lists put together; 2025-06 … 2025-12 has no snapshot, and the page says so. ---------- */
const ZT = {data: null, co: ls.get('ztCo', 'all'), win: ls.get('ztWin', '2y'), have: 'all', diff: 'all', paid: ls.get('ztPaid', true) !== false, q: '', shown: 0};
const ZT_STEP = 100;
const ZT_WIN = [['30', '30 天', 1, '最近 30 天'], ['3m', '3 个月', 2, '最近 3 个月'], ['6m', '半年', 3, '最近半年'], ['2y', '近两年', 4, '近两年'], ['all', '全部', 5, '一直以来']];   // [key, chip, column, in the sum]
const ZT_LAST = ['30 天内', '3 个月内', '半年内', '2025-12～2026-02', '2025 上半年', '2024 下半年', '更早'];
const ZT_DIFF = [['Easy', '简单'], ['Medium', '中等'], ['Hard', '困难']];
async function ztLoad(){
  if (!ZT.data) ZT.data = JSON.parse(await ncText('nc-zt'));
  return ZT.data;
}
const ztShort = c => c === 'all' ? '15 家合起来' : FQ_CN[c] || c;
function ztWin(){ return ZT_WIN.find(w => w[0] === ZT.win) || ZT_WIN[3]; }
/** the problems the chosen company (or all 15) asked in the chosen window, most asked first: {q, s | cos + h, last} */
function ztAll(){
  const D = ZT.data, col = ztWin()[2];
  if (ZT.co !== 'all') {
    return (D.c[ZT.co] || []).filter(r => r[col] > 0).map(r => ({q: r[0], s: r[col], last: r[6]}))
      .sort((a, b) => b.s - a.s || D.q[a.q][1] - D.q[b.q][1]);
  }
  // all 15: how many of them asked it in this window, then how high up in each (排第 1 名得 1 分，排最后差不多 0 分)
  const m = new Map();
  D.meta.big.forEach(c => {
    const rs = D.c[c].filter(r => r[col] > 0).sort((a, b) => b[col] - a[col]);
    let rank = 0;
    rs.forEach((r, k) => {
      if (k === 0 || r[col] < rs[k - 1][col]) rank = k + 1;
      let e = m.get(r[0]);
      if (!e) m.set(r[0], e = {q: r[0], cos: [], h: 0, last: 9});
      e.cos.push(c); e.h += 1 - (rank - 1) / rs.length; e.last = Math.min(e.last, r[6]);
    });
  });
  return [...m.values()].sort((a, b) => b.cos.length - a.cos.length || b.h - a.h || D.q[a.q][1] - D.q[b.q][1]);
}
function ztKeep(e){
  const x = ZT.data.q[e.q];
  if (ZT.have !== 'all' && (ZT.have === 'in') !== !!x[6]) return false;
  if (ZT.diff !== 'all' && ZT_DIFF[x[4]][0] !== ZT.diff) return false;
  if (!ZT.paid && x[5]) return false;
  if (ZT.q) {
    const q = ZT.q.toLowerCase();
    if (String(x[1]) !== q && !x[2].toLowerCase().includes(q) && !x[3].includes(ZT.q)) return false;
  }
  return true;
}
function ztRow(e, k){
  const x = ZT.data.q[e.q], p = x[6] && byId.get(x[6]);
  const heat = e.cos
    ? '<span class="zt-heat cos" title="' + esc(e.cos.map(c => ztShort(c)).join('、')) + '"><b>' + e.cos.length + ' 家</b><small>' + esc(e.cos.slice(0, 3).map(ztShort).join(' · ') + (e.cos.length > 3 ? ' …' : '')) + '</small></span>'
    : '<span class="zt-heat"><i><i class="s' + (e.s >= 70 ? 3 : e.s >= 40 ? 2 : 1) + '" style="width:' + e.s + '%"></i></i><b>' + e.s + '</b></span>';
  return '<li class="zt-row"><span class="zt-k">' + k + '</span>' + heat +
    '<span class="zt-nm"><b>' + esc(x[1] + '. ' + (x[3] || x[2])) + '</b>' + (x[3] ? '<small>' + esc(x[2]) + '</small>' : '') +
      (x[5] ? '<span class="zt-lock" title="LeetCode 会员才能做">🔒 会员题</span>' : '') + '</span>' +
    '<span class="dl d-' + ZT_DIFF[x[4]][0] + ' zt-d">' + ZT_DIFF[x[4]][1] + '</span>' +
    '<span class="zt-last" title="最近一次考">' + ZT_LAST[e.last] + '</span>' +
    '<span class="zt-go">' + (p ? '<a class="zt-in" href="#/' + esc(p.id) + '" title="打开这道题：解法、逐行讲解、动画都在里面"><span class="dot s-' + statusOf(p.id) + '"></span>网站里有 →</a>'
      : '<a href="https://leetcode.com/problems/' + esc(x[0]) + '/" target="_blank" rel="noopener">LeetCode ↗</a><a href="https://leetcode.cn/problems/' + esc(x[0]) + '/" target="_blank" rel="noopener">力扣 ↗</a>') + '</span>' +
  '</li>';
}
function ztHow(){
  const M = ZT.data.meta, s = M.snaps;
  return '<ul>' +
    '<li>题目来自 LeetCode 英文站的公司标签：做题的人报告「我在某某公司面试时遇到过这题」，LeetCode 把它们统计起来；由 GitHub 上的 ' +
      '<a href="https://github.com/' + M.repo + '" target="_blank" rel="noopener">' + M.repo + '</a> 定期抓下来。这里只放算法题，SQL、Shell、JavaScript、多线程题不算（去掉了 ' + M.skipped + ' 道）。它说明有人在面试里遇到过，不保证一定会考；也不包括系统设计和行为面试。</li>' +
    '<li><b>最近 30 天 / 3 个月 / 半年 / 全部</b>：都是从 ' + s[3][0] + '（最新一次抓取）往前数的。</li>' +
    '<li><b>近两年</b>：把 4 次抓取的「最近半年」拼在一起——' + s[0][0] + '（约 2024-07～2025-01）、' + s[1][0] + '（约 2024-12～2025-06）、' + s[2][0] + '（约 2025-12～2026-06）、' + s[3][0] + '（约 2026-02～2026-08）。' +
      s[1][0] + ' 到 ' + s[2][0] + ' 之间没有抓取，所以 <b>2025 年 6～12 月</b>考的题这里看不到。「最近一次」也是照这几次抓取推出来的大概时间。</li>' +
    '<li><b>热度</b>：LeetCode 的 frequency 分，100 = 这家公司在这段时间里被问得最多的那道题。<b>15 家合起来</b>：先看几家考过，家数一样再看在每家排得靠不靠前。</li>' +
    '<li>🔒 会员题：LeetCode 英文站要会员才能做（力扣上可能不一样）。中文题名来自力扣。</li>' +
  '</ul>';
}
function ztList(reset){
  const D = ZT.data, all = ztAll(), at = new Map(all.map((e, i) => [e, i + 1])), rows = all.filter(ztKeep);
  if (reset) ZT.shown = ZT_STEP;
  const inSite = all.filter(e => D.q[e.q][6]).length, paid = all.filter(e => D.q[e.q][5]).length;
  $('#ztSum').innerHTML = '<b>' + esc(ZT.co === 'all' ? '15 家大厂合起来' : ztShort(ZT.co) + (FQ_CN[ZT.co] ? ' ' + ZT.co : '')) + '</b> · ' + ztWin()[3] +
    (ZT.win === '2y' ? '（缺 2025 年 6～12 月）' : '') + '考过 <b>' + all.length + '</b> 道 · 网站里有 <b>' + inSite + '</b> 道 · 还没收录 <b>' + (all.length - inSite) + '</b> 道' +
    (paid ? '（会员题 ' + paid + ' 道）' : '') + (rows.length !== all.length ? ' · 筛选后 <b>' + rows.length + '</b> 道' : '');
  $('#ztList').innerHTML = rows.slice(0, ZT.shown).map(e => ztRow(e, at.get(e))).join('') || '<li class="zt-empty">没有符合条件的题，换个筛选试试。</li>';
  const more = $('#ztMore'), left = rows.length - ZT.shown;
  more.hidden = left <= 0;
  more.textContent = '再显示 ' + Math.min(ZT_STEP, left) + ' 道（还有 ' + left + ' 道）';
}
function ztChips(key, label, opts){
  return '<div class="chips" role="group" aria-label="' + label + '"><span class="lbl">' + label + '</span>' + opts.map(o =>
    '<button type="button" class="chip" data-zt="' + key + '" data-v="' + o[0] + '" aria-pressed="' + (ZT[key] === o[0]) + '"' + (o[2] ? ' title="' + esc(o[2]) + '"' : '') + '>' + o[1] + '</button>').join('') + '</div>';
}
async function renderZhenti(){
  const box = $('#zt');
  if (!ZT.data) {
    box.innerHTML = '<div class="zt-wrap"><p class="zt-sum">正在打开大厂真题…</p></div>';
    try { await ztLoad(); } catch (e) { box.innerHTML = '<div class="zt-wrap"><p class="zt-sum">大厂真题没能打开：' + esc(e.message || String(e)) + '</p></div>'; return; }
  }
  if ($('#app').dataset.view !== 'zhenti') return;
  const D = ZT.data, col = ztWin()[2];
  if (ZT.co !== 'all' && !D.c[ZT.co]) ZT.co = 'all';
  const count = c => c === 'all' ? new Set(D.meta.big.flatMap(x => D.c[x].filter(r => r[col] > 0).map(r => r[0]))).size : D.c[c].filter(r => r[col] > 0).length;
  box.innerHTML = '<div class="zt-wrap">' +
    '<header class="zt-head"><div class="zt-title"><a class="icon-btn" href="#/' + esc(S.cur || '') + '">← 回到题目</a><h2>🏢 大厂真题</h2>' +
      '<p>美国大厂面试考过的算法题，按考得多少排。网站里有的点进去就是全套讲解；还没收录的点 LeetCode / 力扣 去做。</p></div></header>' +
    '<div class="zt-cos" role="group" aria-label="选公司">' + ['all'].concat(D.meta.big).map(c =>
      '<button type="button" class="chip" data-co="' + c + '" aria-pressed="' + (ZT.co === c) + '">' + esc(ztShort(c)) + ' <span>' + count(c) + '</span></button>').join('') + '</div>' +
    '<div class="zt-bar">' +
      ztChips('win', '时间', ZT_WIN.map(w => [w[0], w[1], w[0] === '2y' ? '2024-07 到 2026-08，缺 2025 年 6～12 月' : ''])) +
      ztChips('diff', '难度', [['all', '全部']].concat(ZT_DIFF.map(d => [d[0], d[1]]))) +
      ztChips('have', '网站', [['all', '全部'], ['in', '网站里有'], ['out', '还没收录']]) +
      '<div class="zt-tools"><label class="zt-paid"><input type="checkbox" id="ztPaid"' + (ZT.paid ? ' checked' : '') + '> 显示 🔒 会员题</label>' +
      '<input type="search" id="ztQ" placeholder="搜题号或题名，如 200 或 岛屿" aria-label="搜题号或题名" autocomplete="off"></div>' +
    '</div>' +
    '<p class="zt-sum" id="ztSum"></p>' +
    '<ol class="zt-list" id="ztList"></ol>' +
    '<div class="zt-more-row"><button type="button" class="btn" id="ztMore" hidden></button></div>' +
    '<details class="zt-how"><summary>这些题从哪来？「近两年」怎么算的？</summary>' + ztHow() + '</details>' +
  '</div>';
  const qi = $('#ztQ');
  qi.value = ZT.q;
  let tmr;
  qi.addEventListener('input', () => { clearTimeout(tmr); tmr = setTimeout(() => { ZT.q = qi.value.trim(); ztList(true); }, 150); });
  $('#ztPaid').onchange = e => { ZT.paid = e.target.checked; ls.set('ztPaid', ZT.paid); ztList(true); };
  $('#ztMore').onclick = () => { ZT.shown += ZT_STEP; ztList(false); };
  box.querySelector('.zt-cos').onclick = e => {
    const b = e.target.closest('button[data-co]');
    if (!b || ZT.co === b.dataset.co) return;
    ZT.co = b.dataset.co; ls.set('ztCo', ZT.co);
    box.querySelectorAll('.zt-cos .chip').forEach(x => x.setAttribute('aria-pressed', x === b));
    ztList(true);
  };
  box.querySelector('.zt-bar').onclick = e => {
    const b = e.target.closest('button[data-zt]');
    if (!b || ZT[b.dataset.zt] === b.dataset.v) return;
    ZT[b.dataset.zt] = b.dataset.v;
    if (b.dataset.zt === 'win') { ls.set('ztWin', ZT.win); renderZhenti(); return; }       // the companies' counts change too
    box.querySelectorAll('.zt-bar .chip[data-zt="' + b.dataset.zt + '"]').forEach(x => x.setAttribute('aria-pressed', x === b));
    ztList(true);
  };
  ztList(true);
}
