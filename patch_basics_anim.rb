# One-off patch: play the 入门基础 snippets step by step (line highlight + variables + printed output)
t = File.read("template.html", encoding: "utf-8")
def rep!(t, a, b)
  raise "not found: #{a[0, 90]}" unless t.include?(a)
  t.sub!(a) { b }
end

CSS = <<~'CSS'
.bs-code pre code .bl{display:block;padding:0 2px;border-left:3px solid transparent}
.bs-code pre code .bl.on{background:var(--accent-soft);border-left-color:var(--accent)}
.bs-play{display:flex;flex-wrap:wrap;gap:8px 10px;align-items:center;padding:8px 14px;border-top:1px dashed var(--code-line)}
.bs-play button{border:1px solid var(--line);background:var(--surface);border-radius:7px;height:28px;min-width:32px;padding:0 10px;font-size:12.5px;font-weight:600;color:var(--ink)}
.bs-play button:hover{border-color:var(--accent)}
.bs-play .pos{font:500 11.5px/1 var(--mono);color:var(--muted);font-variant-numeric:tabular-nums}
.bs-play select{height:26px;border:1px solid var(--line);border-radius:6px;background:var(--surface);color:var(--ink);font:inherit;font-size:12px;padding:0 5px}
.bs-play .sp{flex:1}
.bs-stage{display:grid;gap:8px;padding:10px 14px 12px;border-top:1px dashed var(--code-line);background:var(--surface)}
.bs-stage .vars{display:grid;gap:6px}
.bs-stage .vr{padding:4px 6px}
.bs-stage .lbl{font:600 10.5px/1 var(--sans);letter-spacing:.06em;color:var(--faint)}
.bs-stage .outbox{font:400 12.5px/1.6 var(--mono);color:var(--ink);background:var(--code-bg);border:1px solid var(--code-line);border-radius:7px;padding:7px 10px;white-space:pre-wrap;min-height:1.8em}
.bs-stage .outbox:empty::before{content:"（还没输出）";color:var(--faint)}
CSS
rep!(t, "/* ---------- 入门基础 ---------- */\n.bs{display:none;", CSS + "/* ---------- 入门基础 ---------- */\n.bs{display:none;")

# per-line code rendering + the play button
rep!(t, "      '<div class=\"bs-sec\"><h4>' + esc(s.h) + '</h4>' + mdText(s.body) +\n        (s.code ? '<div class=\"bs-code\"><pre><code>' + hlLine2(s.code) + '</code></pre>' +\n          (s.out ? '<div class=\"bs-out\"><b>输出</b>' + esc(s.out) + '</div>' : '') +\n          '<button type=\"button\" class=\"bs-copy\">复制这段</button></div>' : '') +\n      '</div>').join('') +",
        "      '<div class=\"bs-sec\"><h4>' + esc(s.h) + '</h4>' + mdText(s.body) + codeHTML(m.id, si, s) + '</div>').join('') +")
rep!(t, "    (m.sections || []).map(s =>", "    (m.sections || []).map((s, si) =>")

BS_ANIM_JS = <<~'JS'
const BTRACE = JSON.parse(document.getElementById('nc-basics-traces').textContent);
const BP = {key: null, i: 0, playing: false, timer: null, rate: Number(ls.get('bsRate', 1)) || 1};
function codeLinesHTML(code){
  return code.split('\n').map((ln, i) =>
    '<span class="bl" data-l="' + (i + 1) + '">' + (ln ? hlLine2(ln) : '&nbsp;') + '</span>').join('');
}
function codeHTML(mid, si, s){
  if (!s.code) return '';
  const tr = (BTRACE[mid] || {})[String(si)];
  const key = mid + '#' + si;
  return '<div class="bs-code" data-key="' + key + '">' +
    '<pre><code>' + codeLinesHTML(s.code) + '</code></pre>' +
    (s.out ? '<div class="bs-out"><b>输出</b>' + esc(s.out) + '</div>' : '') +
    '<div class="bs-play">' +
      (tr ? '<button type="button" class="bs-run">▶ 动画演示</button>' : '') +
      '<button type="button" class="bs-copy">复制这段</button><span class="sp"></span>' +
    '</div>' +
    '<div class="bs-stage" hidden></div>' +
  '</div>';
}
function bpStop(){
  clearTimeout(BP.timer); BP.timer = null; BP.playing = false;
  if (!BP.key) return;
  const box = document.querySelector('.bs-code[data-key="' + BP.key + '"]');
  if (box) {
    box.querySelectorAll('.bl.on').forEach(el => el.classList.remove('on'));
    const st = box.querySelector('.bs-stage'); if (st) { st.hidden = true; st.innerHTML = ''; }
    const bar = box.querySelector('.bs-play');
    if (bar) bar.innerHTML = '<button type="button" class="bs-run">▶ 动画演示</button>' +
      '<button type="button" class="bs-copy">复制这段</button><span class="sp"></span>';
  }
  BP.key = null;
}
function bpStart(key){
  if (BP.key === key) { bpToggle(); return; }
  bpStop();
  const [mid, si] = key.split('#');
  const tr = (BTRACE[mid] || {})[si];
  if (!tr) return;
  BP.key = key; BP.i = 0; BP.playing = true;
  bpGo(0);
}
function bpToggle(){
  if (!BP.key) return;
  BP.playing = !BP.playing;
  if (BP.playing) bpGo(BP.i + 1); else { clearTimeout(BP.timer); bpPaint(); }
}
function bpTrace(){
  if (!BP.key) return null;
  const [mid, si] = BP.key.split('#');
  return (BTRACE[mid] || {})[si] || null;
}
function bpState(upto){
  const tr = bpTrace(), st = {}, order = [];
  for (let k = 0; k <= upto && k < tr.steps.length; k++) {
    const d = tr.steps[k].d || {};
    for (const key in d) {
      if (d[key] && d[key].__del) delete st[key];
      else { if (order.indexOf(key) < 0) order.push(key); st[key] = d[key]; }
    }
  }
  return {st: st, order: order.filter(n => n in st)};
}
function bpGo(i){
  const tr = bpTrace(); if (!tr) return;
  clearTimeout(BP.timer);
  if (i >= tr.steps.length) { BP.playing = false; BP.i = tr.steps.length - 1; bpPaint(); return; }
  BP.i = Math.max(0, i);
  bpPaint();
  if (BP.playing) BP.timer = setTimeout(() => bpGo(BP.i + 1), 900 / BP.rate);
}
function bpPaint(){
  const tr = bpTrace(); if (!tr) return;
  const box = document.querySelector('.bs-code[data-key="' + BP.key + '"]'); if (!box) return;
  const step = tr.steps[BP.i] || {};
  box.querySelectorAll('.bl').forEach(el => el.classList.toggle('on', +el.dataset.l === step.l));
  const {st, order} = bpState(BP.i);
  const changed = step.d || {};
  const stage = box.querySelector('.bs-stage');
  stage.hidden = false;
  stage.innerHTML =
    (order.length ? '<div class="lbl">变量</div><div class="vars">' + order.map(n =>
      '<div class="vr' + (n in changed ? ' hot' : '') + '"><div class="vr-n">' + esc(n) + '</div>' +
      '<div class="vr-v">' + valueHTML(n, st[n], st) + '</div></div>').join('') + '</div>' : '') +
    '<div class="lbl">' + (step.l > 0 ? '执行到第 ' + step.l + ' 行' : '运行结束') + ' · print 输出</div>' +
    '<div class="outbox">' + esc((tr.out || '').slice(0, step.o || 0)) + '</div>';
  const bar = box.querySelector('.bs-play');
  bar.innerHTML =
    '<button type="button" class="bs-prev">◀◀</button>' +
    '<button type="button" class="bs-toggle">' + (BP.playing ? '⏸ 暂停' : '▶ 播放') + '</button>' +
    '<button type="button" class="bs-next">▶▶</button>' +
    '<span class="pos">' + (BP.i + 1) + ' / ' + tr.steps.length + ' 步</span>' +
    '<button type="button" class="bs-replay">↻ 重播</button>' +
    '<label class="pos">速度 <select class="bs-rate">' + [0.5, 1, 2, 4].map(r =>
      '<option value="' + r + '"' + (r === BP.rate ? ' selected' : '') + '>' + r + '×</option>').join('') + '</select></label>' +
    '<span class="sp"></span><button type="button" class="bs-copy">复制这段</button>' +
    '<button type="button" class="bs-stopbtn">结束</button>' +
    (tr.trunc ? '<span class="pos">（步数太多，只录了前 ' + (tr.steps.length - 1) + ' 步）</span>' : '');
}
JS
rep!(t, "function hlLine2(code){", BS_ANIM_JS + "function hlLine2(code){")

# wire the clicks in the basics view
rep!(t, "  $('#bsMain').onclick = e => {\n    const b = e.target.closest('.bs-copy'); if (!b) return;\n    const pre = b.parentElement.querySelector('pre');\n    if (pre && copyCodeText(pre.textContent)) toast('已复制这段例子'); else toast('复制失败，手动选中吧');\n  };",
        "  $('#bsMain').onclick = e => {\n" \
        "    const box = e.target.closest('.bs-code');\n" \
        "    if (e.target.closest('.bs-copy')) {\n" \
        "      const pre = box && box.querySelector('pre');\n" \
        "      if (pre && copyCodeText(pre.innerText)) toast('已复制这段例子'); else toast('复制失败，手动选中吧');\n" \
        "      return;\n" \
        "    }\n" \
        "    if (!box) return;\n" \
        "    if (e.target.closest('.bs-run')) { bpStart(box.dataset.key); return; }\n" \
        "    if (e.target.closest('.bs-toggle')) { bpToggle(); return; }\n" \
        "    if (e.target.closest('.bs-prev')) { BP.playing = false; bpGo(BP.i - 1); return; }\n" \
        "    if (e.target.closest('.bs-next')) { BP.playing = false; bpGo(BP.i + 1); return; }\n" \
        "    if (e.target.closest('.bs-replay')) { BP.playing = true; bpGo(0); return; }\n" \
        "    if (e.target.closest('.bs-stopbtn')) { bpStop(); return; }\n" \
        "  };\n" \
        "  $('#bsMain').onchange = e => {\n" \
        "    if (!e.target.classList.contains('bs-rate')) return;\n" \
        "    BP.rate = Number(e.target.value) || 1; ls.set('bsRate', BP.rate);\n" \
        "  };")

# leaving the basics view stops playback
rep!(t, "  if (id === 'basics') {", "  if (id !== 'basics') bpStop();\n  if (id === 'basics') {")

# the traces ride along with the modules
rep!(t, %q{<script type="application/json" id="nc-basics">__BASICS__</script>},
        %q{<script type="application/json" id="nc-basics">__BASICS__</script>
<script type="application/json" id="nc-basics-traces">__BTRACES__</script>})

File.write("template.html", t)
puts "patched"
