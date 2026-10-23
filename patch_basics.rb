# One-off patch: the 入门基础 view (prerequisite modules with runnable examples and linked practice problems)
t = File.read("template.html", encoding: "utf-8")
def rep!(t, a, b)
  raise "not found: #{a[0, 90]}" unless t.include?(a)
  t.sub!(a) { b }
end

CSS = <<~'CSS'
/* ---------- 入门基础 ---------- */
.bs{display:none;overflow:auto;min-height:0}
.app[data-view="basics"] .main{display:none}
.app[data-view="basics"] .bs{display:block}
.app[data-view="basics"] .bs-link{border-color:var(--accent);background:var(--accent-soft)}
.bs-link{display:inline-flex;align-items:center;gap:8px;text-decoration:none;color:var(--ink);font-size:13px;font-weight:600;border:1px solid var(--line);border-radius:8px;padding:5px 11px;background:var(--surface)}
.bs-link:hover{border-color:var(--accent)}
.bs-wrap{max-width:1180px;margin:0 auto;padding-block:24px 72px;padding-inline:28px;display:grid;gap:22px}
.bs-head{display:grid;gap:8px;justify-items:start}
.bs-head h2{margin:0;font:700 clamp(26px,3.2vw,36px)/1.1 var(--display);letter-spacing:-.01em}
.bs-head p{margin:0;color:var(--muted);font-size:14px;max-width:70ch;line-height:1.7}
.bs-body{display:grid;grid-template-columns:250px minmax(0,1fr);gap:28px;align-items:start}
.bs-toc{position:sticky;top:0;display:grid;gap:3px;max-height:calc(100vh - 150px);overflow:auto}
.bs-toc button{display:flex;width:100%;gap:8px;align-items:baseline;border:0;background:transparent;text-align:left;padding:6px 9px;border-radius:7px;font-size:13.5px;line-height:1.35;color:var(--ink)}
.bs-toc button:hover{background:var(--surface)}
.bs-toc button[aria-current="true"]{background:var(--accent-soft);color:var(--accent);font-weight:600}
.bs-toc button i{font-style:normal;font:500 11px/1.4 var(--mono);color:var(--faint);flex:none;width:18px}
.bs-toc button[aria-current="true"] i{color:var(--accent)}
.bs-main{display:grid;gap:18px;min-width:0}
.bs-mod{display:grid;gap:8px}
.bs-mod h3{margin:0;font:700 22px/1.25 var(--display)}
.bs-why{margin:0;font-size:14px;line-height:1.7;color:var(--muted);border-left:3px solid var(--accent);padding-left:12px}
.bs-sec{background:var(--surface);border:1px solid var(--line);border-radius:12px;padding:14px 16px;display:grid;gap:9px}
.bs-sec h4{margin:0;font:600 15px/1.4 var(--sans)}
.bs-sec p{margin:0;font-size:14px;line-height:1.75}
.bs-sec code{font:500 12.5px/1.4 var(--mono);background:var(--code-line);padding:1px 5px;border-radius:4px}
.bs-code{background:var(--code-bg);border:1px solid var(--code-line);border-radius:9px;overflow:hidden}
.bs-code pre{margin:0;padding:12px 14px;overflow-x:auto;font:400 13px/1.6 var(--mono);color:var(--ink)}
.bs-code pre code{background:none;padding:0;font:inherit;white-space:pre}
.bs-out{border-top:1px dashed var(--code-line);padding:8px 14px;font:400 12.5px/1.6 var(--mono);color:var(--muted);white-space:pre-wrap}
.bs-out b{color:var(--got);font-weight:600;margin-right:6px}
.bs-copy{border:0;background:transparent;color:var(--accent);font:500 12px/1 var(--sans);padding:6px 14px;justify-self:start}
.bs-checks{display:grid;gap:6px}
.bs-checks details{border:1px solid var(--line);border-radius:9px;background:var(--surface);padding:9px 12px}
.bs-checks summary{cursor:pointer;font-size:14px;font-weight:600}
.bs-checks p{margin:7px 0 0;font-size:13.5px;line-height:1.7;color:var(--muted)}
.bs-probs{display:flex;flex-wrap:wrap;gap:6px;align-items:center}
.bs-probs .lbl{font-size:12.5px;color:var(--faint)}
.bs-probs a{font-size:12.5px;border:1px solid var(--line);border-radius:99px;padding:3px 10px;color:var(--ink);text-decoration:none;background:var(--surface)}
.bs-probs a:hover{border-color:var(--accent);color:var(--accent)}
.bs-probs a.miss{color:var(--faint)}
.pre-chips{display:flex;flex-wrap:wrap;gap:6px;align-items:center;font-size:12.5px;color:var(--faint)}
.pre-chips a{color:var(--accent);text-decoration:none;border:1px solid var(--accent-soft);background:var(--accent-soft);border-radius:99px;padding:2px 9px}
.pre-chips a:hover{text-decoration:underline}
@media (max-width:860px){
  .bs{overflow:visible}
  .bs-wrap{padding-inline:16px;padding-block:18px 56px;gap:16px}
  .bs-body{grid-template-columns:minmax(0,1fr);gap:16px}
  .bs-toc{position:static;max-height:none;border:1px solid var(--line);border-radius:12px;padding:8px;background:var(--surface-2)}
}
CSS
rep!(t, "/* ---------- 问答本 ---------- */", CSS + "/* ---------- 问答本 ---------- */")

# top-bar entry + container
rep!(t, %q{      <a class="nb-link" href="#/notebook" id="nbLink">问答本 <b id="nbCount">0</b></a>},
        %q{      <a class="bs-link" href="#/basics" id="bsLink">入门基础</a>
      <a class="nb-link" href="#/notebook" id="nbLink">问答本 <b id="nbCount">0</b></a>})
rep!(t, %q{  <main class="nb" id="nb" aria-label="问答本"></main>},
        %q{  <main class="nb" id="nb" aria-label="问答本"></main>
  <main class="bs" id="bs" aria-label="入门基础"></main>})

# data slot
rep!(t, %q{<script type="application/json" id="nc-data">__DATA__</script>},
        %q{<script type="application/json" id="nc-data">__DATA__</script>
<script type="application/json" id="nc-basics">__BASICS__</script>})

# ---- rendering ----
BASICS_JS = <<~'JS'
/* ---------- 入门基础 ---------- */
const BASICS = JSON.parse(document.getElementById('nc-basics').textContent);
const PRE_BY_CAT = {
  'Arrays & Hashing': ['py-collections', 'hash-stack-queue'], 'Two Pointers': ['two-pointers-window'],
  'Sliding Window': ['two-pointers-window'], 'Stack': ['hash-stack-queue'], 'Binary Search': ['binary-search'],
  'Linked List': ['linked-list'], 'Trees': ['tree-recursion'], 'Heap / Priority Queue': ['graph-greedy-heap'],
  'Backtracking': ['backtracking'], 'Tries': ['hash-stack-queue'], 'Graphs': ['graph-greedy-heap'],
  'Advanced Graphs': ['graph-greedy-heap'], '1-D Dynamic Programming': ['dp'], '2-D Dynamic Programming': ['dp'],
  'Greedy': ['graph-greedy-heap'], 'Intervals': ['arrays-strings'], 'Math & Geometry': ['py-basics'],
  'Bit Manipulation': ['py-basics'],
  '数组': ['arrays-strings'], '链表': ['linked-list'], '哈希表': ['hash-stack-queue'], '字符串': ['arrays-strings'],
  '双指针法': ['two-pointers-window'], '滑动窗口': ['two-pointers-window'], '二分查找': ['binary-search'],
  '栈与队列': ['hash-stack-queue'], '二叉树': ['tree-recursion'], '回溯算法': ['backtracking'],
  '贪心算法': ['graph-greedy-heap'], '动态规划': ['dp'], '单调栈': ['hash-stack-queue'], '图论': ['graph-greedy-heap'],
  '位运算': ['py-basics'], '数学': ['py-basics'], '其他': ['py-basics']
};
const byNum = new Map();
DATA.forEach(p => { if (p.n && !byNum.has(String(p.n))) byNum.set(String(p.n), p); });
function modById(id){ return BASICS.find(m => m.id === id); }
function mdText(s){
  return String(s).split('\n').filter(x => x.trim()).map(x => '<p>' + fmtEx(x) + '</p>').join('');
}
function probChips(nums){
  if (!nums || !nums.length) return '';
  return '<div class="bs-probs"><span class="lbl">练这几题</span>' + nums.map(n => {
    const p = byNum.get(String(n));
    return p ? '<a href="#/' + p.id + '">' + n + ' ' + esc(p.name) + '</a>'
             : '<a class="miss" href="https://leetcode.com/problemset/?search=' + n + '" target="_blank" rel="noopener">' + n + ' ↗</a>';
  }).join('') + '</div>';
}
function renderBasics(){
  const el = $('#bs'); if (!el) return;
  el.innerHTML =
    '<div class="bs-wrap">' +
      '<header class="bs-head"><h2>入门基础</h2>' +
        '<p>刷题之前该会的东西，按学习顺序排好了。每个知识点都有能直接运行的小例子和对应的练习题 —— 例子的输出是真的跑出来的，不是写上去的。卡在某类题的时候，回来看对应的模块。</p>' +
      '</header>' +
      '<div class="bs-body">' +
        '<nav class="bs-toc" id="bsToc" aria-label="模块目录">' +
          BASICS.map((m, i) => '<button type="button" data-go="' + m.id + '"><i>' + (i + 1) + '</i>' + esc(m.title) + '</button>').join('') +
        '</nav>' +
        '<div class="bs-main" id="bsMain">' + BASICS.map(modHTML).join('') + '</div>' +
      '</div>' +
    '</div>';
  $('#bsToc').onclick = e => {
    const b = e.target.closest('button[data-go]'); if (!b) return;
    const sec = document.getElementById('bs-' + b.dataset.go);
    if (sec) sec.scrollIntoView({behavior: 'smooth', block: 'start'});
  };
  $('#bsMain').onclick = e => {
    const b = e.target.closest('.bs-copy'); if (!b) return;
    const pre = b.parentElement.querySelector('pre');
    if (pre && copyCodeText(pre.textContent)) toast('已复制这段例子'); else toast('复制失败，手动选中吧');
  };
}
function modHTML(m, i){
  return '<section class="bs-mod" id="bs-' + esc(m.id) + '">' +
    '<h3>' + (i + 1) + '. ' + esc(m.title) + (m.time ? ' <span class="cn" style="font-size:13px;color:var(--faint)">' + esc(m.time) + '</span>' : '') + '</h3>' +
    (m.why ? '<p class="bs-why">' + fmtEx(m.why) + '</p>' : '') +
    (m.sections || []).map(s =>
      '<div class="bs-sec"><h4>' + esc(s.h) + '</h4>' + mdText(s.body) +
        (s.code ? '<div class="bs-code"><pre><code>' + hlLine2(s.code) + '</code></pre>' +
          (s.out ? '<div class="bs-out"><b>输出</b>' + esc(s.out) + '</div>' : '') +
          '<button type="button" class="bs-copy">复制这段</button></div>' : '') +
      '</div>').join('') +
    ((m.checks || []).length ? '<div class="bs-checks">' + m.checks.map(c =>
      '<details><summary>' + esc(c.q) + '</summary><p>' + fmtEx(c.a) + '</p></details>').join('') + '</div>' : '') +
    probChips(m.problems) +
  '</section>';
}
function hlLine2(code){
  try { if (window.hljs) return window.hljs.highlight(code, {language: 'python', ignoreIllegals: true}).value; } catch(e) {}
  return esc(code);
}
function preHTML(p){
  const ids = PRE_BY_CAT[p.cat] || [];
  if (!ids.length) return '';
  return '<div class="pre-chips"><span>不太懂的话先看</span>' + ids.map(id => {
    const m = modById(id);
    return m ? '<a href="#/basics">' + esc(m.title) + '</a>' : '';
  }).join('') + '</div>';
}
JS
rep!(t, "/* ---------- 问答本 (Q&A notebook) ---------- */", BASICS_JS + "\n/* ---------- 问答本 (Q&A notebook) ---------- */")

# route + prerequisite chips on a problem
rep!(t, "  if (id === 'notebook') {", "  if (id === 'basics') {\n    app.dataset.view = 'basics';\n    renderBasics();\n    $('#bs').scrollTop = 0; window.scrollTo(0, 0);\n    return;\n  }\n  if (id === 'notebook') {")
rep!(t, "      (p.rec ? '<p class=\"target\"><span class=\"tag\">目标</span><span>' + esc(p.rec) + '</span></p>' : '') +",
        "      (p.rec ? '<p class=\"target\"><span class=\"tag\">目标</span><span>' + esc(p.rec) + '</span></p>' : '') +\n      preHTML(p) +")
rep!(t, "  if ($('#app').dataset.view === 'notebook') { if (k === '/') { const q = $('#nbQ'); if (q) { q.focus(); e.preventDefault(); } } return; }",
        "  if ($('#app').dataset.view === 'basics') return;\n  if ($('#app').dataset.view === 'notebook') { if (k === '/') { const q = $('#nbQ'); if (q) { q.focus(); e.preventDefault(); } } return; }")

File.write("template.html", t)
puts "patched"
