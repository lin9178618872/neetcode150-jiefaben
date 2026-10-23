"""v141 ✏️ 一步一步画导图 (the user: 「你给neetcode 150，算法随想录跟接着刷每道题跟变形题都把那个导图按钮变成画出每一道题的导图的步骤吧」):
every 🧠 map (the problem's 导图 and each variant card's 🧠 思维导图) now opens as a drawing lesson: step 1 is only the middle
(the problem and its 口诀), each 「下一步 ▶」 draws one more node in order — a branch, then the items under it — and the line under
the map says what was just drawn and what comes next (「先自己想，再按下一步」), so it can be recalled before it shows.
⏯ 自动画 draws on its own; 「🖼️ 直接看整张图」 shows the whole map and is remembered for every map (ls 'mmStep'); 「✏️ 一步一步画」
starts again from step 1. Run after patch_mmap (and patch_up / patch_clean)."""
t = open('template.html', encoding='utf-8').read()

def sub(a, b, n=1):
    global t
    assert t.count(a) == n, (t.count(a), a[:90])
    t = t.replace(a, b)

sub("""  return '<details class="mmap"' + (MMAP.open""", """  return mmStepHTML('<details class="mmap"' + (MMAP.open""")
sub("""      '</ul></div></div></details>';""", """      '</ul></div></div></details>');""")
sub("""  return '<div class="mini-mm" hidden><div class="mm-wrap">""", """  return mmStepHTML('<div class="mini-mm" hidden><div class="mm-wrap">""")
sub("""    '</ul></div></div></div>';
}""", """    '</ul></div></div></div>');
}""")
sub("/* ---------- 📝 解题总结：", """/* ---------- ✏️ v141 一步一步画导图：中间 → 一枝 → 这枝下面的每一条，每一步先说「下一步画什么」 ---------- */
const MMS = {on: ls.get('mmStep', true) !== false};
const MM_TIP = {
  '📖 题意': '先用一句话说清这题要做什么', '🧰 招式': '这题靠哪几招解出来', '🔑 关键行': '代码里最关键的几行，和它为什么这样写',
  '👣 步骤': '按顺序一步一步怎么做', '⏱️ 复杂度': '时间和空间各是多少', '⚠️ 易错': '最容易写错的地方', '🧭 会怎么变': '面试官会把这题往哪几个方向改',
  '🔄 题目变了': '原题是什么、这题改成了什么', '✅ 照旧的': '哪些和原题的做法一样，可以照抄', '💡 变的地方': '因为题目改了，解法哪里要跟着变',
  '🪜 改代码': '从「我的解法」出发，代码一步一步怎么改', '🧭 变形方向': '这道题属于哪个变形方向'
};
function mmStepBarHTML(on, n, first){
  return '<div class="mm-bar"><div class="mm-ctl">' +
    '<button type="button" class="mm-sb" data-mms="prev" title="收回刚画的那一步"' + (on ? '' : ' hidden') + '>◀ 上一步</button>' +
    '<button type="button" class="mm-sb mm-next" data-mms="next" title="画下一步"' + (on ? '' : ' hidden') + '>下一步 ▶</button>' +
    '<button type="button" class="mm-sb" data-mms="auto" title="自己一步一步画下去"' + (on ? '' : ' hidden') + '>⏯ 自动画</button>' +
    '<button type="button" class="mm-sb" data-mms="all" title="不用一步一步画，直接看整张图（以后打开的导图也这样）"' + (on ? '' : ' hidden') + '>🖼️ 直接看整张图</button>' +
    '<button type="button" class="mm-sb" data-mms="draw" title="从中间开始，一步一步把这张图画出来（以后打开的导图也这样）"' + (on ? ' hidden' : '') + '>✏️ 一步一步画这张图</button>' +
    '</div><p class="mm-cap"' + (on ? '' : ' hidden') + '>' + (on ? mmCapText(1, n, '中间先写题目和它的一句话', first) : '') + '</p></div>';
}
/** the line under the map: what step k drew, and what step k + 1 will draw */
function mmCapText(k, n, now, next){
  return '<b>第 ' + k + ' / ' + n + ' 步</b> · ' + esc(now) + '<span>' + (k < n ? '下一步：' + esc(next) + ' —— 先自己想，再按「下一步 ▶」' :
    '🎉 画完了！合上眼睛，从中间开始把整张图在脑子里再画一遍') + '</span>';
}
function mmStepHTML(html){
  const n = 1 + (html.match(/<li/g) || []).length, b = html.match(/class="mm-n mm-k">([^<]*)</);
  const first = b ? '从中间拉出一枝「' + b[1] + '」' + (MM_TIP[b[1]] ? '：' + MM_TIP[b[1]] : '') : '';
  return html.replace('<div class="mm-wrap">', mmStepBarHTML(MMS.on, n, first) + '<div class="mm-wrap">')
    .replace('<div class="mm-root">', '<div class="mm-root mm-on">')
    .replace('<div class="mm">', '<div class="mm' + (MMS.on ? ' mm-draw' : '') + '" data-k="' + (MMS.on ? 1 : n) + '">');
}
function mmNodes(mm){ return Array.from(mm.querySelectorAll('.mm-root, li')); }
function mmSay(el){
  if (el.classList.contains('mm-root')) return '中间先写题目和它的一句话';
  const lab = s => (s && s.textContent || '').trim();
  if (el.classList.contains('mm-b')) { const L = lab(el.querySelector(':scope>.mm-k')); return '从中间拉出一枝「' + L + '」' + (MM_TIP[L] ? '：' + MM_TIP[L] : ''); }
  const br = el.parentElement.closest('li'), L = lab(br && br.querySelector(':scope>.mm-k')), sib = Array.from(el.parentElement.children);
  return '在「' + L + '」下面写' + (sib.length > 1 ? '第 ' + (sib.indexOf(el) + 1) + ' 条' : '上') + '：' + lab(el).replace(/\\s+/g, ' ').replace(/ ›$/, '').slice(0, 60) + (lab(el).length > 60 ? '…' : '');
}
/** draw map `mm` up to step k (1 = only the middle) */
function mmGo(mm, k, anim){
  const ns = mmNodes(mm), n = ns.length;
  k = Math.max(1, Math.min(n, k)); mm.dataset.k = k;
  ns.forEach((el, i) => { el.classList.toggle('mm-on', i < k); el.classList.toggle('mm-new', !!anim && i === k - 1); });
  mm.querySelectorAll('.mm-b').forEach(b => b.classList.toggle('mm-kids', !!b.querySelector('ul>li.mm-on')));
  // the line down the side stops at the last drawn one
  ns.forEach(el => el.classList.toggle('mm-end', el.tagName === 'LI' && el.classList.contains('mm-on') && !!el.nextElementSibling && !el.nextElementSibling.classList.contains('mm-on')));
  mm.classList.toggle('mm-s2', k >= 2);
  const box = mm.closest('.mmap, .mini-mm'), cap = box && box.querySelector('.mm-cap');
  if (cap) {
    const nx = k >= n ? '' : ns[k].classList.contains('mm-b') ? mmSay(ns[k]) : mmSay(ns[k]).replace(/：.*$/, '');  // an item's text is what to recall: not told
    cap.innerHTML = mmCapText(k, n, mmSay(ns[k - 1]), nx);
  }
  const el = ns[k - 1], wrap = mm.closest('.mm-wrap');
  if (anim && el && wrap) {
    const r = el.getBoundingClientRect(), w = wrap.getBoundingClientRect();
    if (r.right > w.right) wrap.scrollLeft += Math.min(r.right - w.right + 16, r.left - w.left);
    else if (r.left < w.left) wrap.scrollLeft -= w.left - r.left + 16;
  }
  const nb = box && box.querySelector('.mm-next'); if (nb) nb.disabled = k >= n;
}
function mmStop(box){ if (box && box._mmT) { clearInterval(box._mmT); box._mmT = 0; const a = box.querySelector('[data-mms="auto"]'); if (a) a.textContent = '⏯ 自动画'; } }
function mmMode(box, on){
  const mm = box.querySelector('.mm'); if (!mm) return;
  mmStop(box);
  box.querySelectorAll('[data-mms]').forEach(b => { b.hidden = (b.dataset.mms === 'draw') === on; });
  box.querySelector('.mm-cap').hidden = !on;
  mm.classList.toggle('mm-draw', on);
  if (on) mmGo(mm, 1); else { mmNodes(mm).forEach(el => el.classList.remove('mm-new')); mm.dataset.k = mmNodes(mm).length; }
}
if (typeof document !== 'undefined') document.addEventListener('click', e => {
  const b = e.target.closest && e.target.closest('.mm-sb');
  if (!b) return;
  e.preventDefault();
  const box = b.closest('.mmap, .mini-mm'), mm = box && box.querySelector('.mm'), act = b.dataset.mms;
  if (!mm) return;
  if (act === 'all' || act === 'draw') { MMS.on = act === 'draw'; ls.set('mmStep', MMS.on); document.querySelectorAll('.mmap, .mini-mm').forEach(x => mmMode(x, MMS.on)); return; }
  const k = +mm.dataset.k || 1, n = mmNodes(mm).length;
  if (act === 'auto') {
    if (box._mmT) { mmStop(box); return; }
    if (k >= n) mmGo(mm, 1);
    b.textContent = '⏸ 停下';
    box._mmT = setInterval(() => { const kk = +mm.dataset.k; if (!mm.isConnected || kk >= n) { mmStop(box); return; } mmGo(mm, kk + 1, true); }, 1400);
    return;
  }
  mmStop(box);
  mmGo(mm, act === 'next' ? k + 1 : k - 1, act === 'next');
});
/* ---------- 📝 解题总结：""")
sub(".mm-wrap{overflow-x:auto;padding:4px 16px 16px}", ".mm-wrap{overflow-x:auto;padding:4px 16px 16px}"
    ".mm-bar{display:grid;gap:6px;padding:0 16px 8px}.mm-ctl{display:flex;flex-wrap:wrap;gap:6px}"
    ".mm-sb{padding:3px 12px;border:1px solid var(--line);border-radius:99px;background:var(--surface);color:var(--ink);font:600 12.5px/1.5 var(--sans);cursor:pointer}"
    ".mm-sb:hover:not(:disabled){border-color:var(--accent)}.mm-sb:disabled{opacity:.45;cursor:default}"
    ".mm-next{border-color:var(--accent);background:var(--accent);color:var(--accent-ink)}"
    ".mm-cap{margin:0;font-size:13px;line-height:1.6;color:var(--ink);overflow-wrap:anywhere}.mm-cap b{color:var(--accent)}"
    ".mm-cap span{display:block;color:var(--muted);font-size:12.5px}"
    ".mm-draw li{visibility:hidden}.mm-draw li.mm-on{visibility:visible}.mm-draw .mm-root:not(.mm-on){visibility:hidden}"
    ".mm-draw:not(.mm-s2)>.mm-top::before{visibility:hidden}.mm-draw .mm-b:not(.mm-kids)>ul::before{visibility:hidden}"
    ".mm-draw .mm-new>.mm-n{outline:3px solid color-mix(in srgb,var(--c) 45%,transparent);outline-offset:2px;animation:mmpop .45s ease-out}"
    ".mm-draw li.mm-end::after{bottom:50%}.mm-draw li.mm-end:first-child::after{display:none}"
    "@container (max-width:760px){.mm-draw li.mm-end::after{bottom:auto;height:17px}.mm-draw li.mm-end:first-child::after{display:block}}"
    "@keyframes mmpop{from{opacity:0;transform:scale(.85)}to{opacity:1;transform:none}}"
    "@media (prefers-reduced-motion:reduce){.mm-draw .mm-new>.mm-n{animation:none}}")
open('template.html', 'w', encoding='utf-8').write(t)
print('patched 一步一步画导图')
