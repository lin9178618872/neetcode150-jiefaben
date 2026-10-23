# One-off patch: mark each solution's key lines, a 这题的关键 card, focus mode, and a 默写 (write-from-memory) drill
t = File.read("template.html", encoding: "utf-8")
def rep!(t, a, b)
  raise "not found: #{a[0, 90]}" unless t.include?(a)
  t.sub!(a) { b }
end
def repfn!(t, from, upto, b)
  i = t.index(from) or raise "no start: #{from}"
  j = t.index(upto, i) or raise "no end: #{upto}"
  t[i...j] = b
end

# ---- colour tokens (gold = key line) ----
rep!(t, "  --hl:#FFE45C;\n", "  --hl:#FFE45C;\n  --key:#8F5B00;\n  --key-ink:#FFFFFF;\n  --key-soft:#FFF6DD;\n  --key-line:#E2AE3A;\n")
n = t.scan("--hl:rgba(255,222,80,.32);").size
raise "dark token blocks: #{n}" unless n == 2
t.gsub!("--hl:rgba(255,222,80,.32);", "--hl:rgba(255,222,80,.32);--key:#F2C35B;--key-ink:#1B1403;--key-soft:rgba(242,195,91,.09);--key-line:#B8871F;")

CSS = <<'CSS'
.keyc{padding:12px 20px 14px;border-bottom:1px solid var(--code-line);background:var(--key-soft);display:grid;gap:9px}
.keyc-h{display:flex;flex-wrap:wrap;align-items:baseline;gap:6px 12px}
.keyc-h .tag{font:600 11px/1 var(--sans);letter-spacing:.06em;color:var(--key-ink);background:var(--key);border-radius:4px;padding:4px 7px;white-space:nowrap}
.keyc-sum{font-size:14px;line-height:1.65;color:var(--ink);font-weight:500;max-width:78ch}
.keyc-sum code,.keyc-why code,.keyc-how code,.dr-fb div code{font:500 12px/1.4 var(--mono);color:var(--ink);background:var(--surface);padding:1px 4px;border-radius:4px;overflow-wrap:anywhere}
.keyc-list{list-style:none;margin:0;padding:0;display:grid;gap:8px}
.keyc-list>li{display:grid;gap:3px}
.keyc-go{display:flex;align-items:baseline;gap:10px;width:100%;text-align:left;border:1px solid var(--key-line);background:var(--surface);border-radius:8px;padding:6px 10px;cursor:pointer;color:var(--ink);font:inherit}
.keyc-go:hover{box-shadow:0 0 0 2px var(--key-line)}
.keyc-go .kl{flex:none;font:600 11.5px/1.6 var(--sans);color:var(--key);white-space:nowrap}
.keyc-go pre{margin:0;min-width:0;font:600 13px/1.6 var(--mono);white-space:pre-wrap;overflow-wrap:anywhere}
.keyc-why{margin:0;padding-left:12px;font-size:13px;line-height:1.6;color:var(--muted)}
.keyc details{font-size:13px;line-height:1.65;color:var(--muted)}
.keyc summary{cursor:pointer;color:var(--key);font-weight:600;width:max-content;max-width:100%}
.keyc-how ol{margin:6px 0 0;padding-left:1.5em;display:grid;gap:4px;max-width:80ch}
.keyc-how b{color:var(--ink)}
.keyc-cat ul{list-style:none;margin:6px 0 0;padding:0;display:grid;gap:5px}
.keyc-cat li{display:grid;grid-template-columns:minmax(0,15em) minmax(0,1fr);gap:2px 12px;align-items:baseline}
.keyc-cat a{color:var(--ink);text-decoration:none;font-size:12.5px}
.keyc-cat a:hover{color:var(--accent);text-decoration:underline}
.keyc-cat li.me a{color:var(--key);font-weight:600}
.keyc-cat pre{margin:0;font:500 12px/1.5 var(--mono);color:var(--ink);white-space:pre-wrap;overflow-wrap:anywhere;min-width:0}
@media (max-width:640px){.keyc{padding-inline:14px}.keyc-cat li{grid-template-columns:minmax(0,1fr)}}
.kb{display:inline-block;margin-right:6px;font:600 10.5px/1.5 var(--sans);color:var(--key);border:1px solid var(--key-line);background:var(--surface);border-radius:4px;padding:0 5px;vertical-align:1px;white-space:nowrap}
.kb.top{color:var(--key-ink);background:var(--key);border-color:var(--key)}
.kstar{font-style:normal;color:var(--key);margin-right:2px}
.xl-row.key{background:var(--key-soft);border-left-color:var(--key-line)}
.xl-row.key .xl-n{color:var(--key);font-weight:600}
.xl-row.key .xl-code{font-weight:600}
.xl-row.key.playing{background:var(--accent-soft);border-left-color:var(--accent)}
.flash-key{animation:keyFlash 1.6s ease}
@keyframes keyFlash{0%,45%{box-shadow:inset 0 0 0 2px var(--key)}100%{box-shadow:inset 0 0 0 2px transparent}}
.sk-row.key{background:var(--key-soft);box-shadow:inset 3px 0 0 var(--key-line);grid-template-columns:2.8em minmax(0,1fr) auto}
.sk-row.key .sk-n{color:var(--key);font-weight:600}
.sk-row.key.h .sk-t{color:var(--key)}
.sk-row.key.peek .sk-t{color:var(--ink);font-weight:600}
.sk-row.key.peek .sk-t code{opacity:1}
.sk-peek{align-self:center;border:1px dashed var(--key-line);background:var(--surface);color:var(--key);font:600 11px/1.4 var(--sans);border-radius:5px;padding:2px 8px;cursor:pointer;white-space:nowrap}
.skel-tip b.k{color:var(--key)}
.pl-ln.pl-key{background:var(--key-soft);box-shadow:0 0 0 3px var(--key-soft),inset 0 -2px 0 var(--key-line);border-radius:2px;font-weight:600}
#codeBody.kfocus .xl-row:not(.key),#codeBody.kfocus .sk-row:not(.key),#codeBody.kfocus .pl-ln:not(.pl-key),#codeBody.kfocus .dr-row:not(.key){opacity:.3;transition:opacity .2s}
#codeBody.kfocus .xl-row:not(.key):hover,#codeBody.kfocus .sk-row:not(.key):hover,#codeBody.kfocus .dr-row:not(.key):hover{opacity:.85}
#codeBody.kfocus .xl-row.playing{opacity:1}
.step-key{font-size:13px;line-height:1.6;color:var(--ink);border-left:3px solid var(--key-line);background:var(--key-soft);padding:5px 9px;border-radius:0 6px 6px 0}
.step-key b{color:var(--key)}
.drill{padding:10px 0 14px}
.dr-row{display:grid;grid-template-columns:2.8em minmax(0,1fr);column-gap:16px;align-items:baseline;padding:3px 18px 3px 0}
.dr-row.key{background:var(--key-soft);box-shadow:inset 3px 0 0 var(--key-line);padding-block:8px;align-items:start}
.dr-row.key .sk-n{color:var(--key);font-weight:600;line-height:2.2}
.dr-box{display:grid;gap:6px;min-width:0}
.dr-in{margin-left:calc(min(var(--ind,0ch),24%) - 9px);width:calc(100% - min(var(--ind,0ch),24%) + 9px);font:500 13.5px/1.5 var(--mono);color:var(--ink);background:var(--surface);border:1px solid var(--key-line);border-radius:6px;padding:4px 8px}
.dr-in:focus{outline:2px solid var(--key-line);outline-offset:1px}
.dr-row.ok .dr-in{border-color:var(--got);box-shadow:0 0 0 1px var(--got)}
.dr-row.bad .dr-in{border-color:var(--forgot);box-shadow:0 0 0 1px var(--forgot)}
.dr-acts{display:flex;flex-wrap:wrap;gap:6px}
.dr-acts button{border:1px solid var(--line);background:var(--surface);color:var(--ink);border-radius:6px;font:600 12px/1 var(--sans);padding:6px 10px;cursor:pointer}
.dr-acts button:hover{border-color:var(--key-line)}
.dr-acts .dr-check{border-color:var(--key-line);color:var(--key)}
.dr-fb{display:grid;gap:4px;font-size:13px;line-height:1.6;color:var(--muted)}
.dr-fb:empty{display:none}
.dr-fb pre{margin:0;font:600 13px/1.5 var(--mono);color:var(--ink);white-space:pre-wrap;overflow-wrap:anywhere;background:var(--surface);border:1px solid var(--line);border-radius:6px;padding:4px 8px}
.dr-ok{color:var(--got);font-weight:600}
.dr-bad{color:var(--forgot);font-weight:600}
CSS
rep!(t, ".xl{padding:8px 0 16px}", CSS + ".xl{padding:8px 0 16px}")

# ---- helpers ----
HELPERS = <<'JS'
/* ---------- 关键行 ---------- */
function keyMap(s){
  const m = new Map();
  (s && Array.isArray(s.key) ? s.key : []).forEach((k, i) => { if (!m.has(k.l)) m.set(k.l, {i: i, why: k.why || ''}); });
  return m;
}
function keyBadge(k){ return '<span class="kb' + (k.i === 0 ? ' top' : '') + '">' + (k.i === 0 ? '★ 最关键' : '★ 关键') + '</span>'; }
function keySol(p){ return (p.sols || []).find(x => Array.isArray(x.key) && x.key.length) || null; }
const KEY_HOW = [
  ['先懂', '读每一行下面的「为什么」，再用自己的话说一遍：这一行在做什么？删掉它，答案会错在哪？'],
  ['记口诀', '把最上面那句总结当口诀。下次先想起这句话，再把它翻译回代码。'],
  ['看它跑', '点「▶ 运行动画」，停在 ★ 行，看执行前后哪个变量变了、为什么这样变。'],
  ['默写', '点「✎ 默写关键行」，只凭位置把 ★ 行敲出来；写错了就对照差在哪，在笔记里记一句。'],
  ['隔天再写', '在下面打分：忘了就明天再默写，模糊隔 3 天，掌握隔一周。最后去 LeetCode 从空白开始整题写一遍。']
];
function keyCardHTML(s){
  const p = curP(), lines = s.c.split('\n'), skm = {};
  if (S.skel && Array.isArray(s.sk)) s.sk.forEach(x => { skm[x.l] = x; });
  const items = S.drill
    ? '<p class="keyc-why">默写中：★ 行的答案先藏起来了。想不起来就点那一行的「提示」。</p>'
    : '<ol class="keyc-list">' + s.key.map((k, i) => {
        const sk = skm[k.l], txt = S.skel && sk && sk.h ? sk.t : (lines[k.l - 1] || '');
        return '<li><button type="button" class="keyc-go" data-line="' + k.l + '"><span class="kl">' + (i === 0 ? '★ 最关键 · ' : '★ ') + '第 ' + k.l + ' 行</span><pre><code>' + hlLine(txt.replace(/^\s+/, ''), s.l) + '</code></pre></button>' +
          '<p class="keyc-why">' + fmtEx(k.why) + '</p></li>';
      }).join('') + '</ol>';
  const how = '<details class="keyc-how" id="keyHow"' + (ls.get('keyHow', true) ? ' open' : '') + '><summary>怎么学这几行，下次才写得出来？</summary><ol>' +
    KEY_HOW.map(x => '<li><b>' + x[0] + '：</b>' + x[1] + '</li>').join('') + '</ol></details>';
  return '<div class="keyc"><div class="keyc-h"><span class="tag">★ 这题的关键</span>' +
    (s.keysum ? '<span class="keyc-sum">' + fmtEx(s.keysum) + '</span>' : '') + '</div>' + items + how + keyCatHTML(p) + '</div>';
}
function keyCatHTML(p){
  const cats = ALL_CATS[p.src] || CATS, cat = cats.find(c => c.name === p.cat);
  if (!cat) return '';
  const hideMe = S.drill || S.skel;
  const rows = cat.items.map(q => {
    const ks = keySol(q); if (!ks) return '';
    const ln = (ks.c.split('\n')[ks.key[0].l - 1] || '').trim();
    return '<li' + (q === p ? ' class="me"' : '') + '><a href="#/' + esc(q.id) + '">' + (q.n ? q.n + '. ' : '') + esc(q.name) + '</a>' +
      '<pre><code>' + (hideMe && q === p ? '（这题先别看）' : hlLine(ln, ks.l)) + '</code></pre></li>';
  }).join('');
  if (!rows) return '';
  return '<details class="keyc-cat" id="keyCat"' + (ls.get('keyCat', false) ? ' open' : '') + '><summary>对比同类题：「' + esc(p.cat) + '」每题的 ★ 最关键行</summary><ul>' + rows + '</ul></details>';
}
function goKeyLine(n){
  const sel = ['xl-row', 'sk-row', 'pl-ln', 'dr-row'].map(c => '#codeBody .' + c + '[data-line="' + n + '"]').join(', ');
  const row = document.querySelector(sel); if (!row) return;
  const box = $('#codeBody');
  if (box.classList.contains('scoped') && box.scrollHeight > box.clientHeight + 4) {
    const r = row.getBoundingClientRect(), b = box.getBoundingClientRect();
    box.scrollTop += (r.top - b.top) - (b.height - r.height) / 2;
  } else row.scrollIntoView({block: 'nearest', behavior: 'smooth'});
  row.classList.remove('flash-key'); void row.offsetWidth; row.classList.add('flash-key');
}
// the plain code view, one span per line so key lines can be marked (spans that cross a line are closed and reopened)
function plainCode(s){
  if (!Array.isArray(s.key) || !s.key.length) return highlight(s);
  const km = keyMap(s), out = [], stack = [];
  let cur = '';
  highlight(s).split(/(<span[^>]*>|<\/span>|\n)/).forEach(tok => {
    if (!tok) return;
    if (tok === '\n') { out.push(cur + '</span>'.repeat(stack.length)); cur = stack.join(''); }
    else if (tok.indexOf('<span') === 0) { stack.push(tok); cur += tok; }
    else if (tok === '</span>') { stack.pop(); cur += tok; }
    else cur += tok;
  });
  out.push(cur + '</span>'.repeat(stack.length));
  return out.map((h, i) => {
    const m = /^[ \t]+/.exec(h), ind = m ? m[0] : '';
    return ind + '<span class="pl-ln' + (km.has(i + 1) ? ' pl-key' : '') + '" data-line="' + (i + 1) + '">' + h.slice(ind.length) + '</span>';
  }).join('\n');
}
function toggleKeyFocus(){
  const s = solsFor(curP())[S.sol];
  if (!Array.isArray(s.key) || !s.key.length) { toast('这份解法没有标关键行（关键行标在最新的 Python 解法上）'); return; }
  S.keyFocus = !S.keyFocus; ls.set('keyFocus', S.keyFocus);
  $('#codeBody').classList.toggle('kfocus', S.keyFocus);
  const b = $('#keyBtn'); if (b) { b.setAttribute('aria-pressed', S.keyFocus); b.textContent = S.keyFocus ? '取消聚焦' : '★ 聚焦关键行'; }
}
function peekKey(btn){
  const s = solsFor(curP())[S.sol], n = +btn.dataset.line;
  const row = btn.closest('.sk-row'), x = (s.sk || []).find(y => y.l === n);
  if (!row || !x) return;
  const open = row.classList.toggle('peek');
  row.querySelector('.sk-t code').innerHTML = hlLine(open ? (s.c.split('\n')[n - 1] || '') : x.t, s.l);
  btn.textContent = open ? '遮回去' : '揭开';
}

/* ---------- 默写关键行 ---------- */
const DRILL = {ans: {}, res: {}, hint: {}};
function stripCmt(x){
  let q = '';
  for (let i = 0; i < x.length; i++) {
    const c = x[i];
    if (q) { if (c === '\\') i++; else if (c === q) q = ''; }
    else if (c === '"' || c === "'") q = c;
    else if (c === '#') return x.slice(0, i);
  }
  return x;
}
function normCode(x){ return stripCmt(String(x || '')).replace(/"/g, "'").replace(/\s+/g, '').replace(/;+$/, ''); }
function drillFB(s, n){
  const key = S.cur + ':' + n, res = DRILL.res[key], k = keyMap(s).get(n);
  const want = (s.c.split('\n')[n - 1] || '').trim(), why = k ? fmtEx(k.why) : '';
  if (res === 'ok') return '<div><span class="dr-ok">✓ 写对了！</span> ' + why + '</div>';
  if (res === 'bad') return '<div><span class="dr-bad">✗ 和你原来的代码不一样</span>，对照一下（意思一样、只是写法不同，也算对）：</div><pre><code>' + hlLine(want, s.l) + '</code></pre><div>' + why + '</div>';
  if (res === 'shown') return '<pre><code>' + hlLine(want, s.l) + '</code></pre><div>' + why + '</div>';
  if (DRILL.hint[key]) return '<div>提示：' + why + '</div>';
  return '';
}
function drillHTML(s){
  const km = keyMap(s);
  let h = '<div class="drill"><p class="skel-tip"><b class="k">默写关键行</b>★ 行被挖空了，凭记忆敲出来（缩进不用管），按 Enter 或「检查」对照你原来的代码。写完在下面打分。</p>';
  s.c.split('\n').forEach((ln, i) => {
    const n = i + 1, k = km.get(n);
    if (!ln.trim()) { h += '<div class="xl-gap"></div>'; return; }
    if (!k) { h += '<div class="dr-row" data-line="' + n + '"><span class="sk-n">' + n + '</span><pre class="sk-t"><code>' + hlLine(ln, s.l) + '</code></pre></div>'; return; }
    const key = S.cur + ':' + n, res = DRILL.res[key], ind = (/^[ \t]*/.exec(ln) || [''])[0].length;
    h += '<div class="dr-row key' + (res ? ' ' + res : '') + '" data-line="' + n + '"><span class="sk-n"><i class="kstar">★</i>' + n + '</span><div class="dr-box">' +
      '<input class="dr-in" style="--ind:' + ind + 'ch" data-line="' + n + '" value="' + esc(DRILL.ans[key] || '') + '" placeholder="' + (k.i === 0 ? '最关键的一行，写出来' : '这一行写什么？') + '" spellcheck="false" autocomplete="off" autocapitalize="off" autocorrect="off" aria-label="默写第 ' + n + ' 行">' +
      '<div class="dr-acts"><button type="button" class="dr-check" data-line="' + n + '">检查</button><button type="button" class="dr-hint" data-line="' + n + '">提示</button><button type="button" class="dr-show" data-line="' + n + '">看答案</button></div>' +
      '<div class="dr-fb">' + drillFB(s, n) + '</div></div></div>';
  });
  return h + '</div>';
}
function drillAct(n, act){
  const s = solsFor(curP())[S.sol], key = S.cur + ':' + n;
  const row = document.querySelector('#codeBody .dr-row[data-line="' + n + '"]'); if (!row) return;
  const inp = row.querySelector('.dr-in'), typed = inp ? inp.value : '';
  DRILL.ans[key] = typed;
  if (act === 'hint') DRILL.hint[key] = true;
  else if (act === 'show') DRILL.res[key] = 'shown';
  else {
    if (!typed.trim()) { toast('先凭记忆写一写，再检查'); if (inp) inp.focus(); return; }
    DRILL.res[key] = normCode(typed) === normCode(s.c.split('\n')[n - 1]) ? 'ok' : 'bad';
  }
  row.classList.remove('ok', 'bad', 'shown');
  if (DRILL.res[key]) row.classList.add(DRILL.res[key]);
  row.querySelector('.dr-fb').innerHTML = drillFB(s, n);
  if (act !== 'check') return;
  if (s.key.every(k => DRILL.res[S.cur + ':' + k.l] === 'ok')) toast('★ 行全部默写正确！在下面给这题打个分');
  else if (DRILL.res[key] === 'ok') { const nx = document.querySelector('#codeBody .dr-row.key:not(.ok) .dr-in'); if (nx) nx.focus({preventScroll: true}); }
}
function toggleDrill(){
  const s = solsFor(curP())[S.sol];
  if (!Array.isArray(s.key) || !s.key.length) { toast('这份解法没有标关键行（关键行标在最新的 Python 解法上）'); return; }
  S.drill = !S.drill; ls.set('drill', S.drill);
  if (S.drill) { stopPlay(); stopAnim(); if (S.skel) { S.skel = false; ls.set('skel', false); } S.revealed = true; }
  renderSol();
  if (S.drill) { const f = document.querySelector('#codeBody .dr-in'); if (f) f.focus({preventScroll: true}); }
}
JS

EXPLAINED = <<'JS'
function explained(s){
  const km = keyMap(s);
  let h = '<div class="xl">';
  s.c.split('\n').forEach((ln, i) => {
    if (!ln.trim()) { h += '<div class="xl-gap"></div>'; return; }
    const k = km.get(i + 1);
    h += '<div class="xl-row' + (k ? ' key' : '') + (ASK.line === i + 1 ? ' asking' : '') + (S.hideEx && !S.exShown.has(i + 1) ? ' ex-hidden' : '') + '" data-line="' + (i + 1) + '"><span class="xl-n">' + (k ? '<i class="kstar">★</i>' : '') + (i + 1) + '</span><pre class="xl-code"><code>' + hlLine(ln, s.l) + '</code></pre><div class="xl-ex">' + (k ? keyBadge(k) : '') + '<span class="ex-text">' + fmtEx(s.ex[i] || '') + '</span><button type="button" class="ex-cover" data-line="' + (i + 1) + '">点击查看这一行的解析</button>' + (ASK.state === 'on' ? '<button type="button" class="xl-ask" data-line="' + (i + 1) + '" aria-label="问 Claude 第 ' + (i + 1) + ' 行">问</button>' : '') + '</div></div>';
  });
  return h + '</div>';
}
JS
repfn!(t, "function explained(s){", "\nfunction renderSol(){", HELPERS + EXPLAINED.chomp)

SKEL = <<'JS'
function skeletonHTML(s){
  const kept = s.sk.filter(x => !x.h).length, masked = s.sk.length - kept, km = keyMap(s);
  return '<div class="skel">' +
    '<p class="skel-tip"><b>骨架模式</b>只留下结构：<code>def</code> / 循环 / 判断 / <code>return</code>。' +
    '灰色的 … 是被遮住的细节（' + masked + ' 行），先自己回想它写了什么，再切回完整代码对照。</p>' +
    (km.size ? '<p class="skel-tip"><b class="k">★ 金色行</b>是这题最关键的，先把它们回想出来；想不起来再点「揭开」。</p>' : '') +
    s.sk.map(x => {
      const k = km.get(x.l);
      return '<div class="sk-row' + (x.h ? ' h' : '') + (k ? ' key' : '') + '" data-line="' + x.l + '"><span class="sk-n">' + (k ? '<i class="kstar">★</i>' : '') + x.l + '</span>' +
        '<pre class="sk-t"><code>' + hlLine(x.t, s.l) + '</code></pre>' +
        (k && x.h ? '<button type="button" class="sk-peek" data-line="' + x.l + '">揭开</button>' : '') + '</div>';
    }).join('') +
  '</div>';
}
JS
repfn!(t, "function skeletonHTML(s){", "\nfunction toggleSkel(){", SKEL.chomp)

STEPS = <<'JS'
function buildSteps(s){
  const steps = [], km = keyMap(s);
  if (s.idea) steps.push({kind: 'idea', text: '整体思路。' + plainText(s.idea) + (s.cx ? ' 复杂度：' + s.cx.replace(/·/g, '，') : '') + (s.keysum ? ' 这题的关键：' + plainText(s.keysum) : '')});
  s.c.split('\n').forEach((ln, i) => {
    const ex = s.ex && s.ex[i];
    if (!ln.trim() || !ex) return;
    const k = km.get(i + 1);
    steps.push({kind: 'line', line: i + 1, text: '第 ' + (i + 1) + ' 行' + (k ? '，' + (k.i === 0 ? '这是全题最关键的一行' : '这是关键行') : '') + '。' + plainText(ex) + (k ? ' 为什么关键：' + plainText(k.why) : '')});
  });
  return steps;
}
JS
repfn!(t, "function buildSteps(s){", "\nif (typeof window !== 'undefined' && window.speechSynthesis) {", STEPS.chomp)

# ---- renderSol: buttons, card, drill / plain view, focus class, wiring ----
rep!(t, "  const hasEx = Array.isArray(s.ex);\n  document.querySelectorAll('#tabs .tab')",
        "  const hasEx = Array.isArray(s.ex);\n  const hasKey = Array.isArray(s.key) && s.key.length > 0;\n  document.querySelectorAll('#tabs .tab')")
rep!(t, "    (Array.isArray(s.sk) ? '<button type=\"button\" id=\"skelBtn\"",
        "    (hasKey ? '<button type=\"button\" id=\"keyBtn\" aria-pressed=\"' + S.keyFocus + '\">' + (S.keyFocus ? '取消聚焦' : '★ 聚焦关键行') + '</button>' +\n" \
        "      '<button type=\"button\" id=\"drillBtn\" aria-pressed=\"' + S.drill + '\">' + (S.drill ? '结束默写' : '✎ 默写关键行') + '</button>' : '') +\n" \
        "    (Array.isArray(s.sk) ? '<button type=\"button\" id=\"skelBtn\"")
rep!(t, "  if (S.skel && Array.isArray(s.sk)) body += skeletonHTML(s);\n  else body += (hasEx && S.explain) ? explained(s) : '<pre class=\"plain\"><code id=\"code\">' + highlight(s) + '</code></pre>';",
        "  if (hasKey) body += keyCardHTML(s);\n" \
        "  if (S.drill && hasKey) body += drillHTML(s);\n" \
        "  else if (S.skel && Array.isArray(s.sk)) body += skeletonHTML(s);\n" \
        "  else body += (hasEx && S.explain) ? explained(s) : '<pre class=\"plain\"><code id=\"code\">' + plainCode(s) + '</code></pre>';")
rep!(t, "  $('#codeBody').innerHTML = body;\n",
        "  $('#codeBody').innerHTML = body;\n  $('#codeBody').classList.toggle('kfocus', !!(S.keyFocus && hasKey));\n")
rep!(t, "  const sb = $('#skelBtn'); if (sb) sb.onclick = toggleSkel;\n",
        "  const sb = $('#skelBtn'); if (sb) sb.onclick = toggleSkel;\n" \
        "  const kb = $('#keyBtn'); if (kb) kb.onclick = toggleKeyFocus;\n" \
        "  const db = $('#drillBtn'); if (db) db.onclick = toggleDrill;\n" \
        "  const kh = $('#keyHow'); if (kh) kh.ontoggle = () => ls.set('keyHow', kh.open);\n" \
        "  const kc = $('#keyCat'); if (kc) kc.ontoggle = () => ls.set('keyCat', kc.open);\n")

# ---- clicks / typing inside the code box ----
rep!(t, "    const b = e.target.closest('.xl-ask'); if (b) attachLine(+b.dataset.line);\n  };\n",
        "    const b = e.target.closest('.xl-ask'); if (b) { attachLine(+b.dataset.line); return; }\n" \
        "    const pk = e.target.closest('.sk-peek'); if (pk) { peekKey(pk); return; }\n" \
        "    const kg = e.target.closest('.keyc-go'); if (kg) { goKeyLine(+kg.dataset.line); return; }\n" \
        "    const dr = e.target.closest('.dr-check, .dr-hint, .dr-show');\n" \
        "    if (dr) drillAct(+dr.dataset.line, dr.classList.contains('dr-check') ? 'check' : dr.classList.contains('dr-hint') ? 'hint' : 'show');\n" \
        "  };\n" \
        "  $('#codeBody').onkeydown = e => {\n" \
        "    if (e.key === 'Enter' && !e.isComposing && e.target.matches && e.target.matches('.dr-in')) { e.preventDefault(); drillAct(+e.target.dataset.line, 'check'); }\n" \
        "  };\n" \
        "  $('#codeBody').oninput = e => { if (e.target.matches && e.target.matches('.dr-in')) DRILL.ans[S.cur + ':' + e.target.dataset.line] = e.target.value; };\n")

# ---- state, mode exclusivity ----
rep!(t, "S.skel = ls.get('skel', false) === true;\n",
        "S.skel = ls.get('skel', false) === true;\nS.keyFocus = ls.get('keyFocus', false) === true;\nS.drill = ls.get('drill', false) === true;\n")
rep!(t, "  S.skel = !S.skel;\n  ls.set('skel', S.skel);\n",
        "  S.skel = !S.skel;\n  ls.set('skel', S.skel);\n  if (S.skel && S.drill) { S.drill = false; ls.set('drill', false); }\n")
off = "  if (S.skel) { S.skel = false; ls.set('skel', false); }\n"
k = t.scan(off).size
raise "skel-off lines: #{k}" unless k == 2
t.gsub!(off, off + "  if (S.drill) { S.drill = false; ls.set('drill', false); }\n")
rep!(t, "  stopPlay(); stopAnim();\n  S.explain = !S.explain;",
        "  stopPlay(); stopAnim();\n  if (S.drill) { S.drill = false; ls.set('drill', false); }\n  S.explain = !S.explain;")

# ---- animation step card: flag the key line ----
rep!(t, "  const lineEx = st.l > 0 && Array.isArray(sol.ex) ? (sol.ex[st.l - 1] || '') : '';\n",
        "  const lineEx = st.l > 0 && Array.isArray(sol.ex) ? (sol.ex[st.l - 1] || '') : '';\n  const kk = st.l > 0 ? keyMap(sol).get(st.l) : null;\n")
rep!(t, "'<div class=\"step-line\"><span class=\"ln\">即将执行 · 第 ' + st.l + ' 行</span><pre><code>'",
        "'<div class=\"step-line\"><span class=\"ln\">即将执行 · 第 ' + st.l + ' 行</span>' + (kk ? keyBadge(kk) : '') + '<pre><code>'")
rep!(t, "        (lineEx ? '<div class=\"step-ex\">' + fmtEx(lineEx) + '</div>' : '') +\n",
        "        (lineEx ? '<div class=\"step-ex\">' + fmtEx(lineEx) + '</div>' : '') +\n" \
        "        (kk ? '<div class=\"step-key\"><b>★ 为什么这行关键：</b>' + fmtEx(kk.why) + '</div>' : '') +\n")

# ---- keyboard ----
rep!(t, "  else if ((k === 's' || k === 'S') && detailShown) toggleSkel();\n",
        "  else if ((k === 's' || k === 'S') && detailShown) toggleSkel();\n" \
        "  else if ((k === 'f' || k === 'F') && detailShown) toggleKeyFocus();\n" \
        "  else if ((k === 'd' || k === 'D') && detailShown) toggleDrill();\n")
rep!(t, "<span><kbd>S</kbd> 骨架</span>", "<span><kbd>S</kbd> 骨架</span><span><kbd>F</kbd> 聚焦关键行</span><span><kbd>D</kbd> 默写关键行</span>")

File.write("template.html", t)
puts "patched: #{t.bytesize} bytes"
