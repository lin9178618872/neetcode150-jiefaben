/* ---------- 🔀 一题多变：像数学题一样改一个条件，变成一道新题；新题的解法就是把「我的解法」改几行 ----------
   Data: p.vary = two variants {was, now, title, ask, fn, tests, hint, code, bridge, idea, ex, tr, marks, gone} (tiyi/vary,
   checked by tiyi/verify_vary.py: run on its tests and on 100 random inputs against a simple sure answer; tr / marks / gone from
   tiyi/trace_vary.py). marks: the lines that are new ({t:'new'}) or changed ({t:'chg', was: the solution's line}) compared with
   the solution build.rb marks `m`; gone: that solution's lines taken out. Each variant is drawn by the 热身小题's card
   (miniHTML(p, 'v0') / 'v1'); its answer box starts with the solution itself, to be changed. */
function varySol(p){ return (p.sols || []).find(s => s.m) || null; }
/** what the answer box starts with: the solution itself (a Python one), else the variant's first lines */
function varyStub(p, m){
  const s = varySol(p);
  return s && s.l === 'py' ? s.c.replace(/\s+$/, '') + '\n' : m.code.split('\n').slice(0, 2).join('\n') + '\n        ';
}
/** 原题 … → 改成 …: the condition that changed */
function varyChgHTML(m){
  return (m.q ? '<p class="vary-q" data-k="q"><span class="k">🗣️ 面试官追问</span>「' + fmtEx(m.q) + '」</p>' : '') +
    '<div class="vary-chg" data-k="chg"><div class="vc-row was"><span class="k">原题</span><span class="t">' + fmtEx(m.was) + '</span></div>' +
    '<div class="vc-row now"><span class="k">改成</span><span class="t">' + fmtEx(m.now) + '</span></div></div>';
}
function varyHTML(p){
  if (!p.vary || !p.vary.length) return '';
  return '<section class="vary" aria-label="一题多变">' +
    '<div class="vary-h"><h3>🔀 一题多变</h3><span class="vary-sub">像数学题一样，改一个条件就变成一道新题' + (p.vary.length > 2 ? '，最后一道是大厂面试常见的追问' : '') + '；新题都用上面「我的解法」改几行来解</span></div>' +
    p.vary.map((v, k) => miniHTML(p, 'v' + k)).join('') +
  '</section>';
}
/** above the variant's code: what the colours mean */
function varyLegend(m){
  if (!m.marks) return '';
  const n = Object.keys(m.marks), chg = n.filter(k => m.marks[k].t === 'chg').length, nw = n.length - chg;
  return '<div class="vary-legend"><span class="vl chg">改</span> 因为换了条件改过的行（' + chg + ' 行）<span class="vl new">新</span> 新加的行（' + nw + ' 行）· 其余的行和「我的解法」一模一样</div>';
}
/** under it: the solution's lines that were taken out */
function varyGone(m){
  return m.gone && m.gone.length ? '<div class="vary-gone">✂️ 「我的解法」里删掉的：' + m.gone.map(g => '<code>' + hlLine(g, 'py') + '</code>').join(' ') + '</div>' : '';
}
/** 🎬 a long answer (most 🔀 variants) cannot stand beside the picture and still fit on the screen: then the stage shows only
    the line that just ran and the line about to run (as on a phone), with the picture under them — it always fits */
function maLongCheck(box){
  if (!box) return;
  box.classList.remove('long');
  const code = box.querySelector('.ma-code');
  if (!code || !code.offsetHeight) return;                 // the phone view already
  const top = code.getBoundingClientRect().top - box.getBoundingClientRect().top;
  if (top + code.getBoundingClientRect().height + 24 > fitRoom(box)) box.classList.add('long');
}
/** 🏢 how to answer the follow-up in an interview (the idea in two or three sentences, and its time and space) */
function varyTalkHTML(m){
  return m.talk ? '<p class="mini-talk"><span>🎤 面试时这样说</span>' + fmtEx(m.talk) + '</p>' : '';
}
