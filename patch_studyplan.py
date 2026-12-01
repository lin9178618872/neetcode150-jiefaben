"""v210 📈 学习计划 (the user asked for 「一个计划，每天学多少题的，然后又复习的」, then 「你帮我写进去网站吧」).
For NeetCode 150 → 代码随想录 → 接着刷 (665):
  · 复习间隔越拉越长: a rating keeps a level k (S.prog[id].k): first rating → 1 day, each 掌握 one level up 1 → 3 → 7 → 15 → 30 → 60
    days, 模糊 one level down, 忘了 back to 1 day; several ratings on the same day count once (level from b = the level before
    today). Old ratings without k: 忘了 0, 模糊 1, 掌握 2.
  · 📅 今天学什么 = today's checklist (ls 'planDay', made at the first open of the day): the reviews due + today's new problems
    (as many as the plan says for this weekday, minus the ones already learned today), each ✅ once rated today; 「再加 1 道」.
  · 📈 学习计划 tab: presets 轻松 / 标准 / 冲刺 or own numbers (周一到周五 · 周六 · 周日, ls 'plan'), progress per list, the
    expected finish date of each list at this pace, the review load of the next 7 days, how a day and a week go.
Runs before patch_fontsize."""
t = open('template.html', encoding='utf-8').read()

def sub(a, b, n=1):
    global t
    assert t.count(a) == n, (t.count(a), a[:90])
    t = t.replace(a, b)

sub("/* ---------- 入门基础 ---------- */\n.bs{display:none;", """/* ---------- v210 📈 学习计划 ---------- */
.pl-list{list-style:none;margin:0;padding:0;display:grid;gap:4px}
.pl-list li{display:flex;align-items:center;gap:8px}
.pl-list li>a{flex:1;min-width:0}
.pl-tick{flex:0 0 auto;width:22px;height:22px;border-radius:50%;border:2px solid var(--line);display:grid;place-items:center;font-size:13px;color:transparent}
.pl-list li.done .pl-tick{border-color:var(--got);background:var(--got);color:#fff}
.pl-list li.done .nbp-n{text-decoration:line-through;opacity:.6}
.pl-add{margin-top:6px;border:1px dashed var(--line);background:none;color:var(--accent);border-radius:8px;padding:3px 12px;font:600 13px/1.6 var(--sans);cursor:pointer}
.pl-presets{display:flex;flex-wrap:wrap;gap:8px;margin:6px 0}
.pl-presets button{border:1px solid var(--line);background:var(--surface);color:var(--ink);border-radius:10px;padding:6px 12px;font:600 13px/1.5 var(--sans);cursor:pointer;text-align:left}
.pl-presets button small{display:block;font-weight:400;color:var(--muted);font-size:12px}
.pl-presets button[aria-pressed="true"]{border-color:var(--accent);background:var(--accent-soft,var(--surface));color:var(--accent)}
.pl-own{display:flex;flex-wrap:wrap;gap:8px 14px;align-items:center;font-size:13.5px;color:var(--ink)}
.pl-own input{width:3.6em;padding:2px 6px;border:1px solid var(--line);border-radius:6px;background:var(--surface);color:var(--ink);font:600 14px/1.5 var(--sans)}
.pl-bar{display:grid;grid-template-columns:7.5em minmax(0,1fr) 6.5em;gap:10px;align-items:center;font-size:13.5px;margin:5px 0}
.pl-bar i{display:block;height:9px;border-radius:9px;background:var(--line);overflow:hidden}.pl-bar i b{display:block;height:100%;background:var(--got);border-radius:9px}
.pl-bar span:last-child{text-align:right;font-variant-numeric:tabular-nums;color:var(--muted)}
.pl-eta{display:grid;grid-template-columns:auto 1fr;gap:4px 14px;font-size:13.5px;margin:4px 0}.pl-eta b{color:var(--ink)}.pl-eta span{color:var(--muted)}
.pl-week{display:grid;grid-template-columns:repeat(7,minmax(0,1fr));gap:6px;margin-top:6px}
.pl-week div{border:1px solid var(--line);border-radius:8px;padding:4px 2px;text-align:center;font-size:12px;color:var(--muted)}
.pl-week div b{display:block;font-size:16px;color:var(--ink);font-variant-numeric:tabular-nums}
.pl-week div.today{border-color:var(--accent)}
/* ---------- 入门基础 ---------- */
.bs{display:none;""")

JS = r"""/* ---------- v210 📈 学习计划 (patch_studyplan.py) ---------- */
const PLAN_GAPS = [1, 3, 7, 15, 30, 60], PLAN_SRC = ['nc', 'carl', 'ext'];
const PLAN_PRESETS = [['easy', '轻松', 2, 0, 0, '周一到周五每天 2 题'], ['std', '标准', 3, 1, 0, '周一到周五每天 3 题，周六 1 题'], ['fast', '冲刺', 5, 5, 0, '周一到周六每天 5 题']];
function planCfg(){ const c = ls.get('plan', null); return c && typeof c.wk === 'number' ? c : {name: 'std', wk: 3, sat: 1, sun: 0}; }
function planPer(d){ const c = planCfg(), w = d.getDay(); return w === 0 ? c.sun : w === 6 ? c.sat : c.wk; }
function planWeekly(){ const c = planCfg(); return c.wk * 5 + c.sat + c.sun; }
function planLevel(r){ return r ? (typeof r.k === 'number' ? r.k : ({forgot: 0, fuzzy: 1, got: 2})[r.s] || 0) : -1; }
function nbGap(r){ return PLAN_GAPS[Math.max(0, Math.min(PLAN_GAPS.length - 1, planLevel(r)))]; }
function planPool(){ return DATA.filter(p => PLAN_SRC.includes(p.src)); }
function planDayKey(d){ return d.getFullYear() + '-' + pad(d.getMonth() + 1) + '-' + pad(d.getDate()); }
/** today's checklist, made once a day: [reviews due] + [new problems] */
function planToday(){
  const t = today(); let d = ls.get('planDay', null);
  if (!d || d.d !== t || !Array.isArray(d.rev)) {
    const rev = nbDue().filter(x => PLAN_SRC.includes(x.p.src)).map(x => x.p.id);
    const learned = planPool().filter(p => S.prog[p.id] && S.prog[p.id].f === t).length;
    d = {d: t, rev: rev, neu: planNext(Math.max(0, planPer(new Date()) - learned), [])};
    ls.set('planDay', d);
  }
  return d;
}
function planNext(n, skip){
  if (n <= 0) return [];
  const at = courseAt();
  return planPool().filter(p => !S.prog[p.id] && !skip.includes(p.id)).sort((a, b) => at.get(a.id) - at.get(b.id)).slice(0, n).map(p => p.id);
}
function planDone(id){ const r = S.prog[id]; return !!r && r.t === today(); }
function planRow(id, note){
  const p = byId.get(id); if (!p) return '';
  return '<li class="' + (planDone(id) ? 'done' : '') + '"><span class="pl-tick">✓</span><a class="nbp-q" href="#/' + esc(p.id) + '" data-nbgo="1"><span class="nbp-n">' + esc((p.n ? p.n + '. ' : '') + p.name) + '</span>' +
    (p.cn ? '<span class="nbp-cn">' + esc(p.cn) + '</span>' : '') + '<span class="nbp-note">' + note + '</span></a></li>';
}
function planTodayHTML(){
  const d = planToday(), lbl = p => esc(LISTS[p.src] ? LISTS[p.src].label : '') + ' · ' + esc(p.cat) + ' · ' + esc(({Easy: '简单', Medium: '中等', Hard: '困难'})[p.diff] || '');
  const all = d.rev.concat(d.neu), left = all.filter(id => !planDone(id)).length, c = planCfg();
  const pn = (PLAN_PRESETS.find(x => x[0] === c.name) || [0, '自己定'])[1];
  return '<div class="nbp-sum"><b>今天：复习 ' + d.rev.length + ' 题 + 新题 ' + d.neu.length + ' 题</b><span>' + (all.length && !left ? '今天的都做完了 🎉' : '还剩 ' + left + ' 题 · 计划「' + pn + '」') + '</span></div>' +
    '<section class="nbp-sec"><h4>① 🔁 先复习' + (d.rev.length ? '（' + d.rev.length + '）' : '') + '</h4>' +
      (d.rev.length ? '<ul class="pl-list">' + d.rev.map(id => { const r = S.prog[id] || {}, p = byId.get(id); return p ? planRow(id, '<i class="st ' + r.s + '">' + (ST_CN[r.s] || '') + '</i>' + lbl(p)) : ''; }).join('') + '</ul>' +
        '<p class="nbp-tip">每题：只看题目名，先在心里说出<b>题型、口诀、关键句</b>，再打开「📝 解题总结」对答案。说对了点「掌握」；说不全点「模糊」，把代码重写一遍；想不起来点「忘了」，从过渡题再走一遍。</p>'
      : '<p class="nbp-empty">今天没有要复习的题 ✅</p>') + '</section>' +
    '<section class="nbp-sec"><h4>② 🆕 再学新题' + (d.neu.length ? '（' + d.neu.length + '）' : '') + '</h4>' +
      (d.neu.length ? '<ul class="pl-list">' + d.neu.map(id => planRow(id, lbl(byId.get(id)))).join('') + '</ul>' : '<p class="nbp-empty">' + (planPer(new Date()) ? '今天的新题都学完了 👍' : '今天按计划不学新题，复习完就休息 ☕') + '</p>') +
      '<button type="button" class="pl-add">＋ 再加 1 道新题</button>' +
      '<p class="nbp-tip">简单题直接做原题；中等题从「③ 过渡题」开始；困难题从「① 宝宝题」一级一级上。做完看动画和简单总结，在页面最下面打分，这里就会打上 ✓。</p></section>' +
    '<p class="nbp-tip">③ 睡前 5 分钟：把今天新题的口诀念一遍。</p>' +
    '<p class="nbp-rule">复习间隔：第一次隔 1 天，之后每次「掌握」就拉长到 3 → 7 → 15 → 30 → 60 天；「模糊」退一级，「忘了」回到 1 天。</p>';
}
/** day by day from tomorrow at the plan's pace: when each list is done */
function planEta(){
  const at = courseAt(), left = planPool().filter(p => !S.prog[p.id]).sort((a, b) => at.get(a.id) - at.get(b.id));
  const out = {}, cnt = {}; PLAN_SRC.forEach(s => { cnt[s] = left.filter(p => p.src === s).length; if (!cnt[s]) out[s] = 'done'; });
  if (!planWeekly()) return out;
  const d = new Date(); let i = 0, guard = 0;
  // today: what is still left of today's checklist
  const td = planToday(); let todayN = td.neu.filter(id => !S.prog[id]).length;
  while (i < left.length && guard++ < 4000) {
    let n = guard === 1 ? todayN : planPer(d);
    while (n-- > 0 && i < left.length) { const s = left[i++].src; if (--cnt[s] === 0) out[s] = planDayKey(d); }
    d.setDate(d.getDate() + 1);
  }
  if (i >= left.length) out.all = (left.length ? out[left[left.length - 1].src] : 'done');
  return out;
}
function planFmt(k){ if (!k) return '—'; if (k === 'done') return '已经学完 ✅'; const [y, m, d] = k.split('-').map(Number), days = -nbDays(k); return y + ' 年 ' + m + ' 月 ' + d + ' 日' + (days > 0 ? '（还有 ' + days + ' 天）' : ''); }
function planHTML(){
  const c = planCfg(), pool = planPool(), learned = pool.filter(p => S.prog[p.id]).length, solid = pool.filter(p => planLevel(S.prog[p.id]) >= 3).length;
  const bar = (name, a, b) => '<div class="pl-bar"><span>' + name + '</span><i><b style="width:' + (b ? Math.round(a / b * 100) : 0) + '%"></b></i><span>' + a + ' / ' + b + '</span></div>';
  const eta = planEta();
  // the next 7 days: how many reviews fall due on each day (overdue ones count today)
  const wk = [0, 0, 0, 0, 0, 0, 0];
  pool.forEach(p => { const r = S.prog[p.id]; if (!r) return; const due = nbGap(r) - nbDays(r.t); if (due < 7) wk[Math.max(0, due)]++; });
  const names = ['日', '一', '二', '三', '四', '五', '六'], d0 = new Date();
  return '<section class="nbp-sec"><h4>每天学几道新题</h4><div class="pl-presets">' +
      PLAN_PRESETS.map(x => '<button type="button" class="pl-pre" data-pre="' + x[0] + '" aria-pressed="' + (c.name === x[0]) + '">' + x[1] + '<small>' + x[5] + '</small></button>').join('') + '</div>' +
      '<div class="pl-own">自己定：周一到周五每天 <input type="number" min="0" max="20" data-k="wk" value="' + c.wk + '"> 题，周六 <input type="number" min="0" max="20" data-k="sat" value="' + c.sat + '"> 题，周日 <input type="number" min="0" max="20" data-k="sun" value="' + c.sun + '"> 题' +
      '<span class="nbp-note">每周 ' + planWeekly() + ' 道新题</span></div>' +
      '<p class="nbp-tip">中等题、困难题多的日子少做一题，简单题多的日子多做一题：1 道中等 ≈ 2 道简单，1 道困难 ≈ 3 道简单。</p></section>' +
    '<section class="nbp-sec"><h4>学到哪了</h4>' + bar('全部', learned, pool.length) +
      PLAN_SRC.map(s => bar(LISTS[s] ? LISTS[s].label : s, pool.filter(p => p.src === s && S.prog[p.id]).length, pool.filter(p => p.src === s).length)).join('') +
      '<p class="nbp-tip">已经记得很牢（连续掌握 3 次以上）的有 ' + solid + ' 题。</p></section>' +
    '<section class="nbp-sec"><h4>照这个速度，预计学完</h4><div class="pl-eta">' +
      PLAN_SRC.map(s => '<b>' + (LISTS[s] ? LISTS[s].label : s) + '</b><span>' + planFmt(eta[s]) + '</span>').join('') +
      '<b>全部 ' + pool.length + ' 题</b><span>' + planFmt(eta.all || (learned === pool.length ? 'done' : '')) + '</span></div>' +
      (planWeekly() ? '' : '<p class="nbp-tip">现在每周 0 道新题，先在上面选一个计划。</p>') + '</section>' +
    '<section class="nbp-sec"><h4>接下来 7 天要复习几题</h4><div class="pl-week">' +
      wk.map((n, i) => { const d = new Date(d0); d.setDate(d0.getDate() + i); return '<div class="' + (i ? '' : 'today') + '">' + (i ? '周' + names[d.getDay()] : '今天') + '<b>' + n + '</b></div>'; }).join('') + '</div></section>' +
    '<section class="nbp-sec"><h4>每周怎么排</h4><ul class="nbp-plain">' +
      '<li>周一到周五：先复习，再学新题。</li><li>周六：学完新题后，从这周学过的题里挑 5 道，不看答案、计时从头写，写不出的点「忘了」。</li>' +
      '<li>周日：休息；或者在「🧠 逻辑清单」挑一个题型，把这类题连着翻一遍，比一比哪里一样、哪里不一样。</li>' +
      '<li>顺序：NeetCode 150 → 代码随想录 → 接着刷，每个题单按分类从头往后学。</li></ul></section>';
}
if (typeof document !== 'undefined') {
  document.addEventListener('click', e => {
    const t = e.target; if (!t.closest) return;
    const pre = t.closest('.pl-pre');
    if (pre) { const x = PLAN_PRESETS.find(q => q[0] === pre.dataset.pre); ls.set('plan', {name: x[0], wk: x[2], sat: x[3], sun: x[4]}); planRefreshToday(); nbOpen('plan'); return; }
    if (t.closest('.pl-add')) { const d = planToday(); d.neu = d.neu.concat(planNext(1, d.neu)); ls.set('planDay', d); nbOpen('today'); return; }
  }, true);
  document.addEventListener('change', e => {
    const inp = e.target.closest && e.target.closest('.pl-own input'); if (!inp) return;
    const c = Object.assign({}, planCfg()); c[inp.dataset.k] = Math.max(0, Math.min(20, Math.round(+inp.value || 0))); c.name = 'own';
    const pm = PLAN_PRESETS.find(x => x[2] === c.wk && x[3] === c.sat && x[4] === c.sun); if (pm) c.name = pm[0];
    ls.set('plan', c); planRefreshToday(); nbOpen('plan');
  });
}
/** a changed plan changes today's new problems (the ones not learned yet) */
function planRefreshToday(){
  const d = ls.get('planDay', null); if (!d || d.d !== today()) return;
  const t = today(), learned = planPool().filter(p => S.prog[p.id] && S.prog[p.id].f === t).map(p => p.id);
  const keep = d.neu.filter(id => learned.includes(id)), want = Math.max(0, planPer(new Date()) - learned.length);
  d.neu = keep.concat(planNext(want, keep)); ls.set('planDay', d);
}
"""
sub("/* ---------- 🌱 v117 新手友好版", JS + "/* ---------- 🌱 v117 新手友好版")
# growing gaps
sub("    const ago = nbDays(r.t), late = ago - NB_GAP[r.s];", "    const ago = nbDays(r.t), late = ago - nbGap(r);")
# the badge: what is left of today's checklist
sub("  const n = nbDue().length; b.textContent = n; b.hidden = !n;",
    "  let n = nbDue().length; try { const d = planToday(); n = d.rev.concat(d.neu).filter(id => !planDone(id)).length; } catch (e) {}\n  b.textContent = n; b.hidden = !n;")
# the rating keeps a level and the first-learned day
sub("  S.prog[id] = {s, t: today(), c: (prev.c || 0) + 1};",
    "  const td = today(), base = prev.t === td && typeof prev.b === 'number' ? prev.b : planLevel(prev.s ? prev : null);\n"
    "  const k = s === 'forgot' ? 0 : s === 'fuzzy' ? Math.max(0, base - 1) : base < 0 ? 0 : Math.min(PLAN_GAPS.length - 1, base + 1);\n"
    "  S.prog[id] = {s, t: td, c: (prev.c || 0) + 1, k: k, b: base, f: prev.f || (prev.s ? '' : td)};")
# the panel: a third tab
sub("<button type=\"button\" role=\"tab\" data-nbtab=\"today\">📅 今天学什么</button><button type=\"button\" role=\"tab\" data-nbtab=\"how\">📘 怎么学</button>",
    "<button type=\"button\" role=\"tab\" data-nbtab=\"today\">📅 今天学什么</button><button type=\"button\" role=\"tab\" data-nbtab=\"plan\">📈 学习计划</button><button type=\"button\" role=\"tab\" data-nbtab=\"how\">📘 怎么学</button>")
sub("  document.getElementById('nbBody').innerHTML = NBM.tab === 'how' ? nbHowHTML() : nbTodayHTML();",
    "  document.getElementById('nbBody').innerHTML = NBM.tab === 'how' ? nbHowHTML() : NBM.tab === 'plan' ? planHTML() : planTodayHTML();")
sub("      '<li>打开网站先点「📅 今天学什么」（手机在 ☰ 菜单里）：先复习，再学 1～2 道新题。</li>' +",
    "      '<li>打开网站先点「📅 今天学什么」（手机在 ☰ 菜单里）：先复习，再学新题；每天几道新题在「📈 学习计划」里定。</li>' +")
open('template.html', 'w', encoding='utf-8').write(t)
print('patch_studyplan: 📈 学习计划')
