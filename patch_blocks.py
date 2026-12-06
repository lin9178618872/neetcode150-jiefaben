"""v213 🧱 分块学代码 (the user: 「帮我把我的前三个tag的原题拆开来知识点一组一组的学代码」 → 「把每道题的代码拆成几块」).
A folded card between 🤔 代码为什么这样写 and 💻 我的解法 on problems with p.blocks ({h: header code, b: [{t, w, k, c}]}):
chips 「1 … 2 … 🧩 拼起来」; each block: its name + one sentence, the whole code with the blocks already learned in grey, this one lit
and the later ones hidden; 「✏️ 遮住自己写」 → a box, 「对答案」 → yours next to the answer (✅ when they match ignoring spaces);
「下一块 →」. Last step 🧩 拼起来: a box prefilled with the header + one comment per block (the skeleton), 「对答案」 shows the whole code.
State per problem in memory (BLK), the card's open state in ls 'blkOpen'. Runs after patch_easysol, before patch_fontsize."""
t = open('template.html', encoding='utf-8').read()

def sub(a, b, n=1):
    global t
    assert t.count(a) == n, (t.count(a), a[:90])
    t = t.replace(a, b)

sub("    whyHTML(p) +\n    '<section class=\"sols\"", "    whyHTML(p) + blocksHTML(p) +\n    '<section class=\"sols\"")

sub("/* ---------- 入门基础 ---------- */\n.bs{display:none;", """/* ---------- v213 🧱 分块学代码 ---------- */
.blk{margin:14px 0;border:1px solid var(--line);border-radius:14px;background:var(--surface);padding:10px 14px}
.blk>summary{cursor:pointer;display:flex;flex-wrap:wrap;gap:6px 10px;align-items:baseline}
.blk-chips{display:flex;flex-wrap:wrap;gap:6px;margin:12px 0 10px}
.blk-chip{border:1px solid var(--line);background:var(--surface-2);color:var(--muted);border-radius:999px;padding:2px 10px;font:600 12.5px/1.7 var(--sans);cursor:pointer}
.blk-chip.done{color:var(--got);border-color:color-mix(in srgb,var(--got) 50%,var(--line))}
.blk-chip[aria-current="true"]{background:var(--accent);border-color:var(--accent);color:var(--surface)}
.blk-h{font:700 16px/1.5 var(--sans);color:var(--ink);margin:4px 0 2px}
.blk-h .kstar{color:var(--key);font-style:normal;margin-right:4px}
.blk-w{font-size:14px;line-height:1.7;color:var(--muted);margin:0 0 8px}
.blk-w code,.blk-tip code{padding:1px 4px;border-radius:4px;background:var(--code-line);font:500 12.5px/1.4 var(--mono)}
.blk-code{margin:0;padding:10px 12px;border:1px solid var(--code-line);border-radius:10px;background:var(--code-bg);font:13.5px/1.7 var(--mono);overflow-x:auto;white-space:pre}
.blk-code .bl{display:block;opacity:.42}
.blk-grid{white-space:normal;padding:6px 0}
.blk-row{display:grid;grid-template-columns:minmax(0,1.05fr) minmax(0,1fr);gap:16px;align-items:baseline;padding:3px 12px}
.blk-row.old{opacity:.5}
.blk-row.now{background:color-mix(in srgb,var(--key) 18%,transparent)}
.blk-row.hid .blk-c{color:var(--faint);font-style:italic}
.blk-c{font:13.5px/1.7 var(--mono);white-space:pre-wrap;overflow-wrap:anywhere;background:none;padding:0}
.blk-row .xl-ex{font-size:13.5px;line-height:1.6}
.blk-lv{border:0;background:none;cursor:pointer;opacity:.55;font-size:14px;padding:0 4px;margin-left:4px;vertical-align:baseline}
.blk-lv:hover,.blk-lv:focus-visible{opacity:1}
.lvb-code .lvb-l{display:block;opacity:.5;border-radius:4px;padding:0 4px}
.lvb-code .lvb-l.on{opacity:1;background:color-mix(in srgb,var(--key) 22%,transparent);font-weight:600}
.lvb-ex{min-height:1.6em}
.blk-btns .blk-lv-b{opacity:1;border:1px solid var(--line);background:var(--surface-2);color:var(--ink);border-radius:9px;padding:5px 14px;font:600 13.5px/1.5 var(--sans);margin:0}
@media (max-width:700px){.blk-row{grid-template-columns:minmax(0,1fr);gap:2px}}
.blk-code .bl.now{opacity:1;background:color-mix(in srgb,var(--key) 18%,transparent);border-radius:4px}
.blk-code .bl.hid{opacity:.35;color:var(--faint);font-style:italic}
.blk-ta{width:100%;min-height:6em;margin:0;padding:10px 12px;border:2px solid var(--accent);border-radius:10px;background:var(--code-bg);color:var(--ink);font:13.5px/1.7 var(--mono);tab-size:4;resize:vertical}
.blk-btns{display:flex;flex-wrap:wrap;gap:8px;margin:10px 0 4px}
.blk-btns button{border:1px solid var(--line);background:var(--surface-2);color:var(--ink);border-radius:9px;padding:5px 14px;font:600 13.5px/1.5 var(--sans);cursor:pointer}
.blk-btns button.pri{background:var(--accent);border-color:var(--accent);color:var(--surface)}
.blk-cmp{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:10px}
.blk-cmp b{display:block;font:600 12.5px/1.6 var(--sans);color:var(--muted);margin-bottom:2px}
.blk-ok{font-weight:700;color:var(--got)}.blk-no{font-weight:700;color:var(--fuzzy)}
.blk-tip{font-size:13.5px;line-height:1.7;color:var(--muted);margin:6px 0}
@media (max-width:640px){.blk-cmp{grid-template-columns:minmax(0,1fr)}}
/* ---------- 入门基础 ---------- */
.bs{display:none;""")

JS = r"""/* ---------- v213 🧱 分块学代码 (patch_blocks.py) ---------- */
const BLK = {id: null, i: 0, mode: 'see', mine: ''};
let LVB = null;   // v216: set just before lvOpen for a whole block's animation
/** every recorded step of a line in nums, in order */
function lvBlockRuns(s, nums){
  const tr = s && s.tr; if (!tr || !tr.steps) return [];
  const set = new Set(nums), out = [];
  tr.steps.forEach((x, k) => { if (set.has(x.l)) out.push(k); });
  return out;
}
/** light the line now running in the block's code, and show its note */
function lvBlockLight(box){
  const s = LV.sol, n = (s.tr.steps[LV.runs[Math.floor(LV.pos / 2)]] || {}).l;
  box.querySelectorAll('.lvb-l').forEach(x => x.classList.toggle('on', +x.dataset.n === n));
  const ex = box.querySelector('.lvb-ex');
  if (ex) { const sh = typeof noteShort === 'function' && typeof noteSimple === 'function' && noteSimple() ? noteShort('s', (s.c.split('\n')[n - 1] || ''), n - 1) : '';
    ex.innerHTML = n ? '<b>第 ' + n + ' 行：</b>' + fmtEx(sh || (s.ex && s.ex[n - 1]) || '') : ''; }
}
function blocksHTML(p){
  const d = p && p.blocks; if (!d || !d.b || !d.b.length) return '';
  if (BLK.id !== p.id) { BLK.id = p.id; BLK.i = 0; BLK.mode = 'see'; BLK.mine = ''; }
  return '<details class="blk"' + (ls.get('blkOpen', true) !== false ? ' open' : '') + '><summary><span class="tag">🧱 分块学代码</span>' +
    '<span class="why-sub">这题的代码分成 ' + d.b.length + ' 块：一块一块看懂、遮住自己写，最后拼成整题</span></summary><div class="blk-body">' + blkBody(p) + '</div></details>';
}
function blkLines(code, cls){ return String(code || '').split('\n').map(l => '<span class="bl ' + (cls || '') + '">' + (l ? hlLine(l, 'py') : ' ') + '</span>').join(''); }
function blkHid(code){ return String(code || '').split('\n').map(l => { const ind = l.length - l.trimStart().length; return '<span class="bl hid">' + ' '.repeat(ind) + '……</span>'; }).join(''); }
function blkDedent(code){ const L = String(code || '').split('\n'), m = Math.min(...L.filter(l => l.trim()).map(l => l.length - l.trimStart().length)); return L.map(l => l.slice(m)).join('\n'); }
/** v214 the code of a block with each line's own note on the right (the shown solution's ex + short 白话, 注释 简单 | 详细 like the
    main table); hidden lines hide their notes too */
function blkSol(p){ const ss = (typeof solsFor === 'function' ? solsFor(p) : p.sols) || []; return ss.find(s => !s.ez && !s.nb && Array.isArray(s.ex)) || null; }
function blkRows(p, code, nums, cls, hide){
  const s = blkSol(p), L = s ? s.c.split('\n') : [];
  return String(code || '').split('\n').map((l, k) => {
    const n = nums && nums[k], ok = !!(s && n && (L[n - 1] || '').trim() === l.trim()), ex = ok ? (s.ex[n - 1] || '') : '';
    const ind = l.length - l.trimStart().length;
    const c = hide ? ' '.repeat(ind) + '……' : (l ? hlLine(l, 'py') : ' ');
    const note = hide || !ex ? '' : '<span class="ex-text">' + fmtEx(ex) + '</span>' + (typeof noteShortHTML === 'function' ? noteShortHTML('s', l, n - 1) : '') +
      (ok && typeof lvRuns === 'function' && lvRuns(s, n).length ? '<button type="button" class="blk-lv" data-line="' + n + '" title="看动画：用例子里的真实数字，看这一行每一次做了什么">🎬</button>' : '');
    return '<div class="blk-row ' + (cls || '') + '"><code class="blk-c">' + c + '</code><div class="xl-ex">' + note + '</div></div>';
  }).join('');
}
function blkNorm(s){ return String(s || '').split('\n').map(l => l.replace(/\s+/g, '')).filter(Boolean).join('\n'); }
function blkSkeleton(d){
  return (d.h ? d.h + '\n' : '') + d.b.map((x, k) => { const f = x.c.split('\n')[0], ind = f.length - f.trimStart().length;
    return ' '.repeat(ind) + '# 第 ' + (k + 1) + ' 块：' + x.t.replace(/`/g, '') + '\n' + ' '.repeat(ind); }).join('\n');
}
function blkBody(p){
  const d = p.blocks, n = d.b.length, i = BLK.i;
  const chips = '<div class="blk-chips">' + d.b.map((x, k) => '<button type="button" class="blk-chip' + (k < i ? ' done' : '') + '" data-bk="' + k + '" aria-current="' + (k === i) + '">' +
      (k < i ? '✓ ' : '') + (k + 1) + ' ' + esc(x.t.replace(/`/g, '')) + '</button>').join('') +
    '<button type="button" class="blk-chip" data-bk="' + n + '" aria-current="' + (i === n) + '">🧩 拼起来</button></div>';
  if (i >= n) {
    const ans = (d.h ? d.h + '\n' : '') + d.b.map(x => x.c).join('\n');
    return chips + '<div class="blk-h">🧩 把 ' + n + ' 块拼起来，从头写一整题</div>' +
      '<p class="blk-tip">框里已经放好了开头和每一块的标题（# 后面是注释，电脑不管），照着标题把每一块的代码写在它下面。</p>' +
      (BLK.mode === 'check'
        ? '<div class="blk-cmp"><div><b>你写的</b><pre class="blk-code">' + esc(BLK.mine) + '</pre></div><div><b>答案</b><pre class="blk-code">' + blkLines(ans, 'now') + '</pre></div></div>' +
          '<div class="blk-btns"><button type="button" class="blk-act" data-act="again">再写一次</button><button type="button" class="blk-act" data-act="restart">从第 1 块重新来</button></div>'
        : '<textarea class="blk-ta" spellcheck="false" rows="' + Math.min(30, ans.split('\n').length + n + 2) + '">' + esc(BLK.mine || blkSkeleton(d)) + '</textarea>' +
          '<div class="blk-btns"><button type="button" class="blk-act pri" data-act="check">对答案</button><button type="button" class="blk-act" data-act="prev">← 上一块</button></div>');
  }
  const x = d.b[i];
  let code = d.h ? blkRows(p, d.h, d.hn, 'old') : '';
  d.b.forEach((y, k) => { code += k < i ? blkRows(p, y.c, y.n, 'old') : k === i && BLK.mode === 'see' ? blkRows(p, y.c, y.n, 'now') : blkRows(p, y.c, y.n, 'hid', 1); });
  let act;
  const s0 = blkSol(p), L0 = s0 ? s0.c.split('\n') : [];
  const anim = s0 && typeof lvRuns === 'function' ? (x.n || []).find((n, k) => (L0[n - 1] || '').trim() === (x.c.split('\n')[k] || '').trim() && lvRuns(s0, n).length) : 0;
  if (BLK.mode === 'see') act = '<div class="blk-btns"><button type="button" class="blk-act pri" data-act="write">✏️ 遮住自己写</button>' +
      (anim ? '<button type="button" class="blk-lv blk-lv-b" data-line="' + anim + '" data-blk="' + i + '">🎬 看这一块的动画</button>' : '') +
      (i > 0 ? '<button type="button" class="blk-act" data-act="prev">← 上一块</button>' : '') + '<button type="button" class="blk-act" data-act="next">跳过，下一块 →</button></div>';
  else if (BLK.mode === 'write') act = '<textarea class="blk-ta" spellcheck="false" rows="' + Math.max(3, x.c.split('\n').length + 1) + '" placeholder="凭记忆把这一块写出来（不用管前面的空格对不对齐）">' + esc(BLK.mine) + '</textarea>' +
      '<div class="blk-btns"><button type="button" class="blk-act pri" data-act="check">对答案</button><button type="button" class="blk-act" data-act="see">再看一眼</button></div>';
  else {
    const same = blkNorm(BLK.mine) === blkNorm(x.c);
    act = '<p class="' + (same ? 'blk-ok' : 'blk-no') + '">' + (same ? '✅ 和答案一模一样！' : '看看哪里不一样：意思对、写法不同也可以；有一行想不起来，就再写一次') + '</p>' +
      '<div class="blk-cmp"><div><b>你写的</b><pre class="blk-code">' + esc(BLK.mine) + '</pre></div><div><b>答案</b><pre class="blk-code">' + blkLines(blkDedent(x.c), 'now') + '</pre></div></div>' +
      '<div class="blk-btns"><button type="button" class="blk-act pri" data-act="next">' + (i + 1 < n ? '下一块 →' : '去拼起来 🧩') + '</button><button type="button" class="blk-act" data-act="write">再写一次</button></div>';
  }
  return chips + '<div class="blk-h">第 ' + (i + 1) + ' / ' + n + ' 块 · ' + (x.k ? '<i class="kstar">★</i>' : '') + esc(x.t.replace(/`/g, '')) + '</div>' +
    '<p class="blk-w">' + fmtEx(x.w) + '</p>' + (BLK.mode === 'check' ? '' : (typeof noteModeHTML === 'function' ? noteModeHTML('s', d.b.map(y => y.c).join('\n')) : '') + '<div class="blk-code blk-grid">' + code + '</div>') + act;
}
function blkRedraw(){
  const p = curP(), body = document.querySelector('#detail .blk .blk-body'); if (!p || !body || !p.blocks) return;
  body.innerHTML = blkBody(p);
  const ta = body.querySelector('.blk-ta'); if (ta) { ta.focus(); const v = ta.value; ta.setSelectionRange(v.length, v.length); }
}
if (typeof document !== 'undefined') {
  document.addEventListener('click', e => {
    const t = e.target; if (!t.closest) return;
    const lv = t.closest('.blk-lv');   // v215 🎬: the shown solution's line animation (not the tab open below)
    if (lv) {
      e.preventDefault(); const p = curP(), s = blkSol(p); if (!s || typeof lvOpen !== 'function') return;
      if (lv.dataset.blk !== undefined) { const x = p.blocks.b[+lv.dataset.blk], L = String(x.c).split('\n'), m = Math.min(...L.filter(q => q.trim()).map(q => q.length - q.trimStart().length));
        LVB = {t: x.t.replace(/`/g, ''), nums: x.n || [], lines: L.map(q => q.slice(m))}; }
      else LVB = null;
      lvOpen(+lv.dataset.line, lv, s); LVB = null; return;
    }
    const chip = t.closest('.blk-chip');
    if (chip) { BLK.i = +chip.dataset.bk; BLK.mode = 'see'; BLK.mine = ''; blkRedraw(); return; }
    const b = t.closest('.blk-act'); if (!b) return;
    const ta = document.querySelector('#detail .blk .blk-ta'); if (ta) BLK.mine = ta.value;
    const n = curP().blocks.b.length, a = b.dataset.act;
    if (a === 'write') { BLK.mode = 'write'; BLK.mine = ''; }
    else if (a === 'see') BLK.mode = 'see';
    else if (a === 'check') BLK.mode = 'check';
    else if (a === 'next') { BLK.i = Math.min(n, BLK.i + 1); BLK.mode = 'see'; BLK.mine = ''; }
    else if (a === 'prev') { BLK.i = Math.max(0, BLK.i - 1); BLK.mode = 'see'; BLK.mine = ''; }
    else if (a === 'again') BLK.mode = 'write';
    else if (a === 'restart') { BLK.i = 0; BLK.mode = 'see'; BLK.mine = ''; }
    blkRedraw();
  });
  // Tab in the box puts 4 spaces (Python indentation) instead of leaving the box
  document.addEventListener('keydown', e => {
    if (e.key !== 'Tab' || !e.target.classList || !e.target.classList.contains('blk-ta')) return;
    e.preventDefault(); const ta = e.target, s = ta.selectionStart; ta.setRangeText('    ', s, ta.selectionEnd, 'end');
  });
  document.addEventListener('toggle', e => { if (e.target.classList && e.target.classList.contains('blk')) ls.set('blkOpen', e.target.open); }, true);
}
"""
sub("/* ---------- v212 💡 好懂版 (patch_easysol.py) ---------- */", JS + "/* ---------- v212 💡 好懂版 (patch_easysol.py) ---------- */")

# ---------- v216 🎬 a whole block's animation: the 🎬 line window (LV) extended to every line of the block ----------
# the window shows the block's code with the line now running lit and that line's note; its steps = every recorded step of any
# line of the block, in order; 「第 N 行马上要跑 / 跑完以后」 instead of 「第 j 次」. Only when opened from the 🧱 card (LVB).
sub("  Object.assign(LV, {line: n, sol: s, runs: runs,", "  Object.assign(LV, {blk: LVB, line: n, sol: s, runs: runs,")
sub("  const runs = lvRuns(s, n);\n  if (!runs.length) return;\n  if (PLAY.on) stopPlay();",
    "  const runs = LVB ? lvBlockRuns(s, LVB.nums) : lvRuns(s, n);\n  if (!runs.length) { LVB = null; return; }\n  if (PLAY.on) stopPlay();")
sub("      '<div class=\"lv-h\"><b id=\"lvTitle\">🎬 第 ' + n + ' 行在做什么</b>' +",
    "      '<div class=\"lv-h\"><b id=\"lvTitle\">' + (LV.blk ? '🎬 「' + esc(LV.blk.t) + '」这一块在做什么' : '🎬 第 ' + n + ' 行在做什么') + '</b>' +")
sub("      '<pre class=\"lv-code\"><code>' + hlLine(line.trim(), s.l) + '</code></pre>' +\n      (ex ? '<p class=\"lv-ex\">",
    "      (LV.blk ? '<pre class=\"lv-code lvb-code\">' + LV.blk.lines.map((l, i) => '<span class=\"lvb-l\" data-n=\"' + LV.blk.nums[i] + '\">' + (l ? hlLine(l, s.l) : ' ') + '</span>').join('') + '</pre><p class=\"lv-ex lvb-ex\"></p>' :\n      '<pre class=\"lv-code\"><code>' + hlLine(line.trim(), s.l) + '</code></pre>') +\n      (!LV.blk && ex ? '<p class=\"lv-ex\">")
sub("  const s = LV.sol, tr = s.tr, steps = tr.steps, n = LV.line, lines = s.c.split('\\n');",
    "  const s = LV.sol, tr = s.tr, steps = tr.steps, lines = s.c.split('\\n'), n = LV.blk ? ((steps[LV.runs[Math.floor(pos / 2)]] || {}).l || LV.line) : LV.line;")
sub("    info: '<div class=\"scene-h' + (after ? '' : ' idle') + '\">' + head + '</div>' +",
    "    info: '<div class=\"scene-h' + (after ? '' : ' idle') + '\">' + (LV.blk && !input ? (after ? (ends ? '第 ' + n + ' 行交出了最终答案' : '第 ' + n + ' 行跑完以后') : '第 ' + n + ' 行马上要跑' + (j === 0 ? '<span class=\"lv-tip\">按 ▶ 播放 或「下一步」，一行一行看这一块怎么跑</span>' : '')) : head) + '</div>' +")
sub("    : '第 ' + (j + 1) + ' 次 / 共 ' + runs + ' 次 · ' + (LV.pos % 2 ? '跑完以后' : '跑之前');",
    "    : LV.blk ? '第 ' + (j + 1) + ' 步 / 共 ' + runs + ' 步 · ' + (LV.pos % 2 ? '跑完以后' : '跑之前') : '第 ' + (j + 1) + ' 次 / 共 ' + runs + ' 次 · ' + (LV.pos % 2 ? '跑完以后' : '跑之前');")
sub("  const pic = lvPic(LV.pos), z = LV.zoom || 1;",
    "  const pic = lvPic(LV.pos), z = LV.zoom || 1;\n  if (LV.blk) lvBlockLight(box);")
open('template.html', 'w', encoding='utf-8').write(t)
print('patch_blocks: 🧱 分块学代码')
