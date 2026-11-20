"""v196 🔎 讲解里的灰色字点一下就解析 (the user, screenshot of 原题 line notes: 「请你再注释中这些灰色的关键字加上点击一下就解析的功能」,
then 「你帮我解析原题跟过渡题的就够了」). Only the line notes of the original (#codeBody .xl) and of the ③ 🌉 过渡题 card.
Pointing at a grey `chip` (a tap on phones) shows a small dark 白话 tooltip, no jumping (the user: 「鼠标指着就显示简单解析就好了，不要跳转」):
  · Python words / operators / methods → the 🆕 knowledge-point explanation (KP.pts: what + 小例子 + 打出来 + 什么时候用),
    or a hand-written extra from tiyi/chipex/extra.py (examples run at build time, so 打出来 is real);
  · the code's own names (variables, params, function names, attributes) → where it first shows up (line + that line's note),
    and the other lines that use it (click to jump there);
  · anything else (a number…) → one plain sentence.
Runs before patch_fontsize."""
import json, sys
sys.path.insert(0, 'tiyi/chipex')
from extra import check
X = check()
t = open('template.html', encoding='utf-8').read()

def sub(a, b, n=1):
    global t
    assert t.count(a) == n, (t.count(a), a[:90])
    t = t.replace(a, b)

SEL = '#codeBody .xl .xl-ex .ex-text code, .mini.lv-brg .mini-xl .xl-ex .ex-text code'
CSS = """/* ---------- v196 🔎 讲解里的灰色字点一下就解析 ---------- */
:is(#codeBody .xl,.mini.lv-brg .mini-xl) .xl-ex .ex-text code{cursor:pointer;text-decoration:underline dotted color-mix(in srgb,var(--accent) 70%,transparent);text-underline-offset:3px}
:is(#codeBody .xl,.mini.lv-brg .mini-xl) .xl-ex .ex-text code:hover{background:var(--accent-soft);color:var(--accent)}
:is(#codeBody .xl,.mini.lv-brg .mini-xl) .xl-ex .ex-text code.cx-on{background:var(--accent);color:var(--surface)}
.cx-tip,#cxTip{position:fixed;z-index:9999;max-width:min(380px,calc(100vw - 16px));padding:10px 14px 8px;border-radius:12px;background:color-mix(in srgb,var(--ink) 92%,var(--accent));color:var(--surface);box-shadow:0 8px 24px rgba(0,0,0,.25);font:14px/1.7 var(--sans);pointer-events:none}
#cxTip[hidden]{display:none}
#cxTip .cx-tag{display:inline-block;margin-bottom:4px;padding:0 8px;border-radius:5px;background:color-mix(in srgb,var(--surface) 16%,transparent);font:600 12px/1.7 var(--sans)}
#cxTip p{margin:0 0 3px}
#cxTip b{color:color-mix(in srgb,var(--got,#4ade80) 55%,var(--surface))}
#cxTip code{padding:0 4px;border-radius:4px;background:color-mix(in srgb,var(--surface) 14%,transparent);color:inherit;font:500 12.5px/1.5 var(--mono)}
"""
sub('/* ---------- 入门基础 ---------- */\n.bs{display:none;', CSS + '/* ---------- 入门基础 ---------- */\n.bs{display:none;')

JS = r"""/* ---------- 🔎 v196 讲解里的灰色字点一下就解析 (patch_chipex.py) ---------- */
const CX_X = __X__;
const CX_SEL = '__SEL__';
const CX_KW = {def: 'def', return: 'return', if: 'if', else: 'else', elif: 'elif', for: 'for', while: 'while', break: 'break', continue: 'continue',
  and: 'andor', or: 'andor', not: 'not', True: 'bool', False: 'bool', None: 'none', class: 'class', self: 'init', __init__: 'init', lambda: 'lambda',
  nonlocal: 'nonlocal', in: 'in', is: 'is_none', del: 'x_del', pass: 'x_pass', import: 'x_import', from: 'x_import'};
const CX_FN = {range: 'range', len: 'len', enumerate: 'enumerate', zip: 'zip', sorted: 'sorted', reversed: 'reversed', min: 'minmax', max: 'minmax',
  sum: 'sum', abs: 'abs', any: 'any_all', all: 'any_all', ord: 'ord_chr', chr: 'ord_chr', divmod: 'divmod', set: 'set', dict: 'dict', list: 'list',
  tuple: 'tuple', int: 'int_str', str: 'int_str', float: 'inf', inf: 'inf', pow: 'x_pow', bin: 'x_bin', print: 'x_print', iter: 'x_iter', next: 'x_iter',
  frozenset: 'x_frozenset', deque: 'deque', Counter: 'counter', defaultdict: 'defaultdict', OrderedDict: 'x_move_to_end', heapq: 'heapq',
  heappush: 'heapq', heappop: 'heapq', heapify: 'heapq', heappushpop: 'heapq', heapreplace: 'heapq', nlargest: 'heapq', nsmallest: 'heapq',
  bisect: 'bisect', bisect_left: 'bisect', bisect_right: 'bisect', insort: 'bisect', cache: 'cache', lru_cache: 'cache', math: 'math', gcd: 'math',
  lcm: 'math', sqrt: 'math', isqrt: 'math', comb: 'math', factorial: 'math', ceil: 'math', floor: 'math', itertools: 'itertools',
  permutations: 'itertools', combinations: 'itertools', accumulate: 'itertools', product: 'itertools', random: 'x_random', randint: 'x_random',
  choice: 'x_random', ListNode: 'listnode', TreeNode: 'treenode', Solution: 'x_solution', List: 'typehint', Optional: 'typehint'};
const CX_ME = {append: 'append', pop: 'pop', insert: 'insert', sort: 'list_sort', get: 'dict_get', items: 'dict_iter', keys: 'dict_iter',
  values: 'dict_iter', add: 'set_add', remove: 'set_remove', discard: 'set_remove', popleft: 'deque', appendleft: 'deque', most_common: 'counter',
  setdefault: 'x_setdefault', count: 'x_count', index: 'x_index', reverse: 'x_reverse', extend: 'x_extend', update: 'x_update', clear: 'x_clear',
  copy: 'copy', bit_length: 'x_bit_length', popitem: 'x_popitem', move_to_end: 'x_move_to_end', next: 'listnode', left: 'treenode', right: 'treenode'};
['split', 'join', 'lower', 'upper', 'strip', 'lstrip', 'rstrip', 'isalnum', 'isdigit', 'isalpha', 'isupper', 'islower', 'startswith', 'endswith',
 'replace', 'find', 'rfind', 'zfill', 'swapcase', 'partition'].forEach(w => { CX_ME[w] = 'str_methods'; });
function cxPt(k){ return CX_X[k] || (KP.pts && KP.pts[k]) || null; }
function cxRe(s){ return s.replace(/[.*+?^${}()|[\]\\]/g, '\\$&'); }
/** the lines of the code this note belongs to: [{n, code, el}] */
function cxRows(row){
  return [...row.parentElement.querySelectorAll(':scope > .xl-row')].map(r => {
    const c = r.querySelector('.xl-code > code');
    return {n: +(r.dataset.line || r.dataset.mline || 0), code: c ? c.textContent : '', el: r};
  });
}
/** what a chip is: knowledge points and the code's own names */
function cxAnalyze(t, code, all){
  const s = t.trim(), keys = [], names = [];
  const add = k => { if (k && cxPt(k) && !keys.includes(k)) keys.push(k); };
  const word = w => new RegExp('(^|[^.\\w])' + cxRe(w) + '\\b').test(all);
  if (/^->/.test(s) || /^(List|list|Optional|Dict|dict|Set|set|Tuple|tuple)\[.*\]$/.test(s) || (/^(int|str|bool|float)$/.test(s) && !new RegExp('\\b' + s + '\\s*\\(').test(code))) {
    add('typehint'); return {keys, names};
  }
  if (/^(['"]).*\1$/.test(s)) { add('x_str'); return {keys, names}; }
  if (/^[+\-*\/]$/.test(s)) { add(s === '*' && /\]\s*\*/.test(code) ? 'list_mul' : 'x_arith'); return {keys, names}; }
  if (/^\{\s*\}$/.test(s)) add('dict');
  if (/^\[\s*\]$/.test(s)) add('list');
  if (/^[\[{(].*\bfor\b/.test(s)) add(s[0] === '[' ? 'listcomp' : s[0] === '(' ? 'genexp' : /:/.test(s) ? 'dictcomp' : 'setcomp');
  else if (/\w\(.*\bfor\b.*\bin\b/.test(s)) add('genexp');
  if (/\[\s*::\s*-1\s*\]/.test(s)) add('slice_rev');
  else if (/\[\s*:\s*\]/.test(s)) add('copy');
  else if (/\[[^\[\]]*:[^\[\]]*\]/.test(s) && !/^[\[{]/.test(s)) add('slice');
  else if (/\[\s*-\s*\d+\s*\]/.test(s)) add('neg_index');
  else if (/[\w)\]]\s*\[[^\]]+\]/.test(s) || /^\[-?\d+\]$/.test(s)) add('index');
  if (/\[[^\]]*\]\s*\*/.test(s)) add('list_mul');
  if (/\bif\b.*\belse\b/.test(s) && !/^if\b/.test(s)) add('ternary');
  if (/^f['"]/.test(s)) add('fstring');
  if (/\bnot\s+in\b/.test(s)) add('in');
  if (/\bis\s+(not\s+)?None\b/.test(s)) add('is_none');
  if (/^\w+(\s*,\s*\w+)+\s*=[^=]/.test(s)) add('unpack');
  const forLine = /^\s*for\b/.test(code), loopy = /\bfor\b/.test(s);
  const re = /(\.)?([A-Za-z_]\w*)(\s*\()?/g;
  let m;
  while ((m = re.exec(s))) {
    const dot = !!m[1], w = m[2], call = !!m[3];
    if (/^\d/.test(w) || (m.index > 0 && /['"]/.test(s[m.index - 1]) && /^(['"]).*\1/.test(s.slice(m.index - 1)))) continue;
    if (!dot && CX_KW[w]) {
      if (w === 'in') { if (!loopy && !keys.includes('in')) add(s === 'in' && forLine ? 'for' : 'in'); continue; }
      if (w === 'not' && /\bnot\s+in\b/.test(s)) continue;
      if (w === 'is' && !/None/.test(s + code)) continue;
      if (w === 'class' && /\bSolution\b/.test(s)) { add('x_solution'); continue; }
      add(CX_KW[w]); continue;
    }
    if (w === 'Solution') { add('x_solution'); continue; }
    const attrIn = new RegExp('\\.' + cxRe(w) + '\\b');
    if (dot || (CX_ME[w] && !CX_FN[w] && !word(w) && attrIn.test(all))) {
      if (w === 'val') { add(/\.(left|right)\b/.test(all) ? 'treenode' : /\.next\b/.test(all) ? 'listnode' : null); if (!/\.(left|right|next)\b/.test(all)) names.push(w); continue; }
      if ((w === 'left' || w === 'right') && !/\.(left|right)\b.*/.test(all)) { names.push(w); continue; }
      if (CX_ME[w]) { if (!(w === 'next' && call)) { add(CX_ME[w]); continue; } }
      if (CX_FN[w] && call) { add(CX_FN[w]); continue; }
      if (dot && /^(math|heapq|bisect|random|itertools|collections)$/.test((s.slice(0, m.index).match(/(\w+)$/) || [])[1] || '')) { add(CX_FN[w] || CX_FN[s.slice(0, m.index).match(/(\w+)$/)[1]]); continue; }
      names.push(w); continue;
    }
    if (CX_FN[w] && (call || new RegExp('\\b' + cxRe(w) + '\\s*\\(').test(all) || !word(w))) {
      if (w === 'next' && /\.next\b/.test(all) && !call) { add('listnode'); continue; }
      add(CX_FN[w]); continue;
    }
    if (word(w) || attrIn.test(all)) { if (!names.includes(w)) names.push(w); continue; }
    if (CX_ME[w]) add(CX_ME[w]);
  }
  if (/\/\/=?/.test(s)) add('floordiv');
  if (/\*\*/.test(s)) add('power');
  if (/(\+|-|\*|\/\/|\/|%|\|)=(?!=)/.test(s)) add('augassign');
  if (/%(?!=)/.test(s) && !/^(['"])/.test(s)) add('mod');
  if (/==|!=|<=|>=/.test(s) || /(^|[^<>=\-])[<>](?![<>=])/.test(s.replace(/->/g, ''))) add('compare');
  if (/<<|>>|\^|~/.test(s) || (/[&|]/.test(s) && !/[&|]=/.test(s))) add('bitops');
  if (!keys.length && !names.length) {
    if (/^\(.*,.*\)$/.test(s)) add('tuple');
    else if (/^\[.*\]$/.test(s)) add('list');
    else if (/^\{.*:.*\}$/.test(s)) add('dict');
  }
  return {keys: keys.slice(0, 3), names: names.slice(0, 3)};
}
function cxTipHTML(chip){
  const row = chip.closest('.xl-row'), rows = cxRows(row), me = rows.find(r => r.el === row) || {n: 0, code: ''};
  const t = chip.textContent;
  try {   // v197: what this word does in THIS line (tiyi/chipctx → zt/chip.js), the general meaning only where there is none
    const p = curP(), ar = chip.closest('#codeBody') ? 's' : 'b', d = window.NC_CHIP && p && NC_CHIP[p.id] && NC_CHIP[p.id][ar];
    const w = d && d[me.code.trim()] && d[me.code.trim()][t];
    if (w) return '<span class="cx-tag">白话</span><p><b>' + esc(t) + '</b>：' + fmtEx(w) + '</p>';
  } catch (e) {}
  const a = cxAnalyze(t, me.code, rows.map(r => r.code).join('\n')), L = [];
  a.keys.forEach(k => { const x = cxPt(k); L.push('<b>' + esc(x.name) + '</b>：' + fmtEx(x.what || '')); });
  a.names.forEach(w => {
    const re = new RegExp('(^|[^.\\w])' + cxRe(w) + '\\b'), ra = new RegExp('\\.' + cxRe(w) + '\\b');
    let uses = rows.filter(r => re.test(r.code)), attr = false;
    if (!uses.length) { uses = rows.filter(r => ra.test(r.code)); attr = true; }
    if (!uses.length) return;
    const f = uses[0], fc = f.code.trim();
    let kind = '代码自己起的名字（不是 Python 自带的词）';
    if (new RegExp('^def\\s+' + cxRe(w) + '\\b').test(fc)) kind = '这个函数（方法）自己起的名字';
    else if (new RegExp('^class\\s+' + cxRe(w) + '\\b').test(fc)) kind = '代码自己造的一种东西（class）的名字';
    else if (/^def\b/.test(fc)) kind = '从 <code>def</code> 那一行交进来的东西（参数）';
    else if (new RegExp('^for\\b.*\\b' + cxRe(w) + '\\b.*\\bin\\b').test(fc)) kind = '<code>for</code> 每一轮拿出来的那个，每一轮换一个值';
    else if (attr) kind = '代码自己给东西加的一个格子（属性）';
    L.push('<b>' + esc(w) + '</b>：' + kind + '。' + (f.n === me.n ? '就是在这一行第一次出现。' : '第 ' + f.n + ' 行第一次出现：<code>' + esc(fc.length > 46 ? fc.slice(0, 44) + '…' : fc) + '</code>'));
  });
  if (!L.length) L.push('<b>' + esc(t) + '</b>：直接写在代码里的值（或符号），照着读就行。');
  return '<span class="cx-tag">白话</span>' + L.map(x => '<p>' + x + '</p>').join('');
}
const CXT = {el: null, chip: null};
function cxHide(){ if (CXT.el) CXT.el.hidden = true; if (CXT.chip) CXT.chip.classList.remove('cx-on'); CXT.chip = null; }
function cxShow(chip){
  if (CXT.chip === chip) return;
  cxHide();
  if (!CXT.el) { CXT.el = document.createElement('div'); CXT.el.id = 'cxTip'; CXT.el.setAttribute('role', 'tooltip'); document.body.appendChild(CXT.el); }
  const el = CXT.el;
  el.innerHTML = cxTipHTML(chip); el.hidden = false; el.style.left = '0px'; el.style.top = '0px';
  CXT.chip = chip; chip.classList.add('cx-on');
  cxPlace();
}
function cxPlace(){
  const el = CXT.el, chip = CXT.chip;
  if (!el || !chip) return;
  const r = chip.getBoundingClientRect();
  if (!chip.isConnected || r.bottom < 0 || r.top > window.innerHeight || !r.width) { cxHide(); return; }
  const W = document.documentElement.clientWidth, H = window.innerHeight, w = el.offsetWidth, h = el.offsetHeight;
  const box = (chip.closest('#codeBody, .mini') || document.body).getBoundingClientRect(), lo = Math.max(8, box.left), hi = Math.min(W - 8, box.right);
  const x = Math.max(lo, Math.min(r.left, hi - w)), y = r.bottom + 8 + h <= H - 8 || r.top - 8 - h < 8 ? r.bottom + 8 : r.top - 8 - h;
  el.style.left = x + 'px'; el.style.top = y + 'px';
}
if (typeof document !== 'undefined') {
  document.addEventListener('pointerover', e => {
    if (e.pointerType === 'touch') return;
    const c = e.target.closest && e.target.closest(CX_SEL);
    if (c) cxShow(c);
  });
  document.addEventListener('pointerout', e => {
    if (e.pointerType === 'touch' || !CXT.chip) return;
    if (e.target.closest && e.target.closest(CX_SEL) === CXT.chip && !(e.relatedTarget && CXT.chip.contains(e.relatedTarget))) cxHide();
  });
  document.addEventListener('click', e => {   // phones (no mouse): a tap shows it, a second tap or a tap elsewhere hides it
    const c = e.target.closest && e.target.closest(CX_SEL);
    if (!c) { if (CXT.chip) cxHide(); return; }
    e.stopPropagation();
    if (CXT.chip === c && e.pointerType !== 'mouse' && !matchMedia('(hover:hover)').matches) cxHide(); else cxShow(c);
  }, true);
  window.addEventListener('scroll', cxPlace, true);
}
""".replace('__X__', json.dumps(X, ensure_ascii=False)).replace('__SEL__', SEL)
sub("/* ---------- 🍃 v193 中等题先收起宝宝题 (patch_medskip.py) ---------- */", JS + "/* ---------- 🍃 v193 中等题先收起宝宝题 (patch_medskip.py) ---------- */")
open('template.html', 'w', encoding='utf-8').write(t)
print('patch_chipex: 🔎 灰色字点一下就解析 (原题 + 过渡题), extras', len(X))
