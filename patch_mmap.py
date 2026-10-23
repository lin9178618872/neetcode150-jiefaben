"""v134 🧠 思维导图 (the user: 「给我每道题加一个新标签是画出思维导图，让我更容易记住每道题的解法」; NeetCode 150, 代码随想录 and
接着刷 only; chose 「用现有讲解自动画」): under 📝 解题总结, a mind map drawn from what the problem already has — no new text.
  root   number · name · 🎵 口诀 (p.sum.rhyme)
  📖 题意   p.ti.one
  🧰 招式   p.sum.tricks (「名字：说明」 → name in bold)
  🔑 关键行 the ★ lines of the solution the summary was written from (keySol(p), only when it is that same solution) + why
  👣 步骤   p.sum.steps (a long step loses its （…） aside; the whole step is its tooltip)
  ⏱️ 复杂度 p.sum.cx, split into 时间 / 空间
  ⚠️ 易错   p.sum.traps
  🧭 会怎么变 the 🧭 变形方向 names (p.dirs), each opening that direction
Left-to-right tree with lines; on a narrow screen it turns into a top-down indented tree. Folded with 先遮住代码 like the
summary; open by default (ls 'mmapOpen'). A tab 「导图」 in the bar of sections. Run after patch_star."""
t = open('template.html', encoding='utf-8').read()

def sub(a, b, n=1):
    global t
    assert t.count(a) == n, (t.count(a), a[:90])
    t = t.replace(a, b)

sub("sumHTML(p) +\nnbLaterHTML(p) +", "sumHTML(p) +\nmmapHTML(p) +\nnbLaterHTML(p) +")
sub("['总结', '#detail .sum-box'], ", "['总结', '#detail .sum-box'], ['导图', '#detail .mmap'], ")
sub("/* ---------- 📝 解题总结：", """/* ---------- 🧠 v134 思维导图：一张图记住这题的解法（NeetCode 150 / 代码随想录 / 接着刷），全部取自这题已有的内容 ---------- */
const MMAP = {open: ls.get('mmapOpen', true) !== false};
function mmapHTML(p){
  const m = p && p.sum;
  if (!m || !/^(nc|carl|ext)$/.test(p.src)) return '';
  const node = (html, title) => '<span class="mm-n"' + (title ? ' title="' + esc(title) + '"' : '') + '>' + html + '</span>';
  const leaf = (html, title) => '<li>' + node(html, title) + '</li>';
  const br = (k, label, items) => items.length ? '<li class="mm-b b-' + k + '"><span class="mm-n mm-k">' + label + '</span><ul>' + items.join('') + '</ul></li>' : '';
  const named = s => { const i = s.indexOf('：'); return i > 0 && i < 18 ? '<b>' + fmtEx(s.slice(0, i)) + '</b> ' + fmtEx(s.slice(i + 1)) : fmtEx(s); };
  const short = s => { const c = s.replace(/（[^（）]*）/g, '').trim(); return s.length > 30 && c.length >= 8 ? c : s; };
  // the ★ lines, when they come from the same solution as the summary (its newest Python one)
  const base = (p.sols || []).find(s => s.l === 'py'), ks = keySol(p), lines = ks && ks === base ? (ks.c || '').split('\\n') : null;
  const keys = lines ? ks.key.slice().sort((a, b) => a.l - b.l).filter(k => lines[k.l - 1]).map(k => leaf('<code>' + esc(lines[k.l - 1].trim()) + '</code> ' + fmtEx(k.why))) : [];
  const cx = String(m.cx || '').split(/[；;]/).map(x => x.trim()).filter(Boolean).map(x => leaf(named(x)));
  const dirs = ((p.dirs && p.dirs.dirs) || []).map((d, k) => '<li><button type="button" class="mm-n mm-dir" data-dir="' + k + '" title="打开「🧭 这题如果变形，会往哪几个方向变？」，看这个方向">' + esc(d.name) + ' ›</button></li>');
  return '<details class="mmap"' + (MMAP.open ? ' open' : '') + '><summary><span class="mm-t">🧠 思维导图</span><span class="mm-sub">一张图记住这题的解法：先想起中间的口诀，再顺着每一枝在脑子里过一遍</span></summary>' +
    '<div class="mm-wrap"><div class="mm">' +
      '<div class="mm-root"><b>' + esc((p.n ? p.n + '. ' : '') + p.name) + '</b>' + (p.cn ? '<span>' + esc(p.cn) + '</span>' : '') + (m.rhyme ? '<em>🎵 ' + fmtEx(m.rhyme) + '</em>' : '') + '</div>' +
      '<ul class="mm-top">' +
        br('ti', '📖 题意', p.ti && p.ti.one ? [leaf(fmtEx(p.ti.one))] : []) +
        br('tr', '🧰 招式', (m.tricks || []).map(x => leaf(named(x)))) +
        br('key', '🔑 关键行', keys) +
        br('st', '👣 步骤', (m.steps || []).map((x, i) => leaf('<i>' + (i + 1) + '</i>' + fmtEx(short(x)), short(x) !== x ? x.replace(/`/g, '') : ''))) +
        br('cx', '⏱️ 复杂度', cx) +
        br('tp', '⚠️ 易错', (m.traps || []).map(x => leaf(fmtEx(x)))) +
        br('dir', '🧭 会怎么变', dirs) +
      '</ul></div></div></details>';
}
if (typeof document !== 'undefined') {
  document.addEventListener('toggle', e => { const d = e.target; if (d && d.classList && d.classList.contains('mmap')) { MMAP.open = d.open; ls.set('mmapOpen', d.open); } }, true);
  document.addEventListener('click', e => { const b = e.target.closest && e.target.closest('.mm-dir'); if (b && typeof dirTagGo === 'function') dirTagGo(+b.dataset.dir); });
}
/* ---------- 📝 解题总结：""")
sub("#detail:has(#codeWrap.veiled) .sum-box{display:none}",
    "#detail:has(#codeWrap.veiled) .sum-box,#detail:has(#codeWrap.veiled) .mmap{display:none}"
    ".mmap{max-width:100%;margin:14px 0 4px;border:1px solid var(--line);border-radius:12px;background:var(--surface);container-type:inline-size}"
    ".mmap>summary{display:flex;flex-wrap:wrap;align-items:baseline;gap:4px 10px;padding:12px 16px;cursor:pointer;list-style:none}.mmap>summary::-webkit-details-marker{display:none}"
    ".mmap>summary::after{content:'▸ 展开';margin-left:auto;font-size:12.5px;color:var(--accent)}.mmap[open]>summary::after{content:'▾ 收起'}"
    ".mm-t{font-weight:700;font-size:15px;color:var(--accent)}.mm-sub{font-size:12.5px;color:var(--muted)}"
    ".mm-wrap{overflow-x:auto;padding:4px 16px 16px}"
    ".mm{display:flex;align-items:flex-start;width:max-content;max-width:none;--c:var(--line)}.mm>.mm-top::before{top:30px}"
    ".mm-root{display:grid;gap:3px;max-width:13em;padding:12px 14px;border-radius:14px;background:var(--accent);color:var(--accent-ink);font-size:13px;line-height:1.5}"
    ".mm-root b{font-size:15px}.mm-root em{font-style:normal;font-weight:600;margin-top:4px}.mm-root code{color:inherit;background:transparent}"
    ".mm ul{list-style:none;margin:0;padding:0 0 0 22px;display:flex;flex-direction:column;justify-content:center;position:relative}"
    ".mm ul::before{content:'';position:absolute;left:0;top:50%;width:22px;border-top:2px solid var(--c)}"
    ".mm li{position:relative;display:flex;align-items:center;padding:4px 0 4px 18px}"
    ".mm li::before{content:'';position:absolute;left:0;top:50%;width:18px;border-top:2px solid var(--c)}"
    ".mm li::after{content:'';position:absolute;left:0;top:0;bottom:0;border-left:2px solid var(--c)}"
    ".mm li:first-child::after{top:50%}.mm li:last-child::after{bottom:50%}.mm li:only-child::after{display:none}"
    ".mm-n{display:inline-block;max-width:30em;padding:4px 10px;border:1.5px solid var(--c);border-radius:8px;background:var(--bg);color:var(--ink);font:400 13.5px/1.6 var(--sans);text-align:left;overflow-wrap:anywhere}"
    ".mm-n code{font:500 12.5px/1.4 var(--mono);background:var(--code-line);padding:1px 4px;border-radius:4px}"
    ".mm-n i{display:inline-block;min-width:1.4em;margin-right:4px;font:700 12px/1 var(--mono);font-style:normal;color:var(--c)}"
    ".mm-k{font-weight:700;white-space:nowrap;background:color-mix(in srgb,var(--c) 14%,var(--bg))}"
    ".mm-dir{cursor:pointer;font-weight:600;color:var(--c)}.mm-dir:hover{background:color-mix(in srgb,var(--c) 10%,var(--bg))}"
    ".b-ti{--c:var(--muted)}.b-tr{--c:var(--accent)}.b-key{--c:var(--key)}.b-st{--c:var(--got)}.b-cx{--c:var(--muted)}.b-tp{--c:var(--forgot)}.b-dir{--c:var(--fuzzy)}"
    "@container (max-width:760px){.mm{flex-direction:column;align-items:stretch;width:auto}.mm-root{max-width:none}"
    ".mm ul{padding-left:14px}.mm ul::before{display:none}.mm-top{padding-left:10px;margin-top:6px}"
    ".mm li{flex-direction:column;align-items:flex-start;padding:4px 0 4px 16px}.mm li::before{top:17px;width:14px}"
    ".mm li::after{top:0;bottom:0}.mm li:first-child::after{top:0}.mm li:last-child::after{bottom:auto;height:17px}.mm li:only-child::after{display:block;height:17px}"
    ".mm-n{max-width:100%}.mm-k{white-space:normal}}")
# v135 the user: 「你给我把变形题的步骤的思维导图都加上去啊」 — every 🔀 / 🏢 / 🧭 variant card gets a 「🧠 思维导图」 button (in its 对比
# row) that opens a map of how that card is solved, again only from what the card already has:
#   root     the card's name and title + its 大白话 one line (m.plain.one)
#   🔄 题目变了   原题 m.was → 改成 m.now
#   ✅ 照旧的     the sentences of m.idea that say what stays (还是 / 同样 …) + 「其余 N 行照抄『我的解法』」
#   💡 变的地方   the other sentences of m.idea (not the example walk-through)
#   🪜 改代码     the steps of 🪜 原题怎么变成这道 (s2vOf: changed / new lines next to each other), with the old line; ✂️ the lines taken out
#   ⏱️ 复杂度     时间 / 空间 O(…) found in m.talk (the 🏢 cards' 面试时这样说)
#   ⚠️ 易错       m.plain.watch
#   🧭 变形方向   the direction the card belongs to (opens it)
sub(""">🪜 原题怎么变成这道</button>' : '') +""", """>🪜 原题怎么变成这道</button>' : '') +
      (L.vary && m.was ? '<button type="button" class="mini-b" data-mini="mm" aria-expanded="false" title="把这道题的解法画成一张图：题目改了什么、哪些照旧、代码怎么一步一步改">🧠 思维导图</button>' : '') +""")
sub("L.vary ? s2sumHTML(m, lv) + s2vHTML(p, m, lv) : ''", "L.vary ? s2sumHTML(m, lv) + s2vHTML(p, m, lv) + cardMmHTML(p, m, lv) : ''")
sub("/* ---------- 📝 解题总结：", """/** 🧠 v135: the map of one variant card (opened by its 「🧠 思维导图」 button) */
function cardMmHTML(p, m, lv){
  const L = MINI_LV[lv];
  if (!m || !m.was || !L) return '';
  const leaf = (html, title) => '<li><span class="mm-n"' + (title ? ' title="' + esc(title) + '"' : '') + '>' + html + '</span></li>';
  const br = (k, label, items) => items.length ? '<li class="mm-b b-' + k + '"><span class="mm-n mm-k">' + label + '</span><ul>' + items.join('') + '</ul></li>' : '';
  const sents = (String(m.idea || '').match(/[^。！？]+[。！？]?/g) || []).map(x => x.trim())
    .filter(x => x && !/^(例子|比如|举个例子|以例子)/.test(x) && !/所以(交出|答案)/.test(x));
  const keep = sents.filter(x => /^(还是|同样|和原题一样|跟原题一样|照旧|仍然|依旧|原题的)/.test(x)), chg = sents.filter(x => keep.indexOf(x) < 0);
  const E = s2vOf(m);
  const steps = E ? E.steps.map((ns, k) => { const w = ns.map(n => m.marks[n].was).filter(Boolean);
    return leaf('<i>' + (k + 1) + '</i>' + fmtEx(s2vTitle(m, E, ns)) + (w.length ? '<span class="mm-was">原来：<code>' + esc(w[0].trim()) + '</code>' + (w.length > 1 ? ' 等' : '') + '</span>' : '')); }) : [];
  if (m.gone && m.gone.length) steps.push(leaf('✂️ 拿掉 ' + m.gone.length + ' 行：<code>' + esc(m.gone[0].trim()) + '</code>' + (m.gone.length > 1 ? ' 等' : '')));
  const cx = [], seen = {};
  String(m.talk || '').replace(/(时间|空间)[^O。；]{0,10}(O\\((?:[^()]|\\([^()]*\\))*\\))/g, (a, k, o) => { if (!seen[k]) { seen[k] = 1; cx.push(leaf('<b>' + k + ' ' + esc(o) + '</b>')); } return a; });
  const ds = (p.dirs && p.dirs.dirs) || [], dk = ds.findIndex(d => (d.cards || []).indexOf(lv) >= 0);
  return '<div class="mini-mm" hidden><div class="mm-wrap"><div class="mm">' +
    '<div class="mm-root"><b>' + L.icon + ' ' + esc(L.name) + '</b><span>' + esc(m.title) + '</span>' + (m.plain && m.plain.one ? '<em>' + fmtEx(m.plain.one) + '</em>' : '') + '</div>' +
    '<ul class="mm-top">' +
      br('ti', '🔄 题目变了', [leaf('<b>原题</b> ' + fmtEx(m.was)), leaf('<b>改成</b> ' + fmtEx(m.now))]) +
      br('st', '✅ 照旧的', keep.map(x => leaf(fmtEx(x))).concat(E ? [leaf('其余 ' + E.same.length + ' 行照抄「我的解法」')] : [])) +
      br('tr', '💡 变的地方', chg.map(x => leaf(fmtEx(x)))) +
      br('key', '🪜 改代码', steps) +
      br('cx', '⏱️ 复杂度', cx) +
      br('tp', '⚠️ 易错', ((m.plain && m.plain.watch) || []).map(x => leaf(fmtEx(x)))) +
      br('dir', '🧭 变形方向', dk < 0 ? [] : ['<li><button type="button" class="mm-n mm-dir" data-dir="' + dk + '" title="打开「🧭 这题如果变形，会往哪几个方向变？」，看这个方向">' + (dk + 1) + '. ' + esc(ds[dk].name) + ' ›</button></li>']) +
    '</ul></div></div></div>';
}
if (typeof document !== 'undefined') document.addEventListener('click', e => {
  const b = e.target.closest && e.target.closest('.mini-b[data-mini="mm"]');
  if (!b) return;
  const part = b.closest('.mini') && b.closest('.mini').querySelector('.mini-mm');
  if (!part) return;
  part.hidden = !part.hidden;
  b.setAttribute('aria-expanded', String(!part.hidden));
  b.textContent = part.hidden ? '🧠 思维导图' : '🙈 收起导图';
});
/* ---------- 📝 解题总结：""")
sub(".mm-wrap{overflow-x:auto;padding:4px 16px 16px}", ".mm-wrap{overflow-x:auto;padding:4px 16px 16px}"
    ".mini-mm{container-type:inline-size;border:1px solid var(--line);border-radius:10px;background:var(--surface);padding-top:12px}"
    ".mm-was{display:block;margin-top:2px;font-size:12.5px;color:var(--muted)}")
open('template.html', 'w', encoding='utf-8').write(t)
print('patched 思维导图')
