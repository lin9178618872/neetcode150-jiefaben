# One-off patch: make the animation explain each step in plain Chinese, with the changed values called out
t = File.read("template.html", encoding: "utf-8")
def rep!(t, a, b)
  raise "not found: #{a[0, 80]}" unless t.include?(a)
  t.sub!(a) { b }
end

CSS = <<~'CSS'
.step-card{display:grid;gap:7px;padding:10px 12px;border:1px solid var(--accent);border-radius:10px;background:var(--accent-soft)}
.step-line{display:flex;flex-wrap:wrap;align-items:baseline;gap:8px}
.step-line .ln{font:600 11px/1.4 var(--sans);color:var(--accent);background:var(--surface);border-radius:4px;padding:2px 6px;white-space:nowrap}
.step-line pre{margin:0;font:600 13px/1.5 var(--mono);color:var(--ink);white-space:pre-wrap;overflow-wrap:anywhere;min-width:0}
.step-ex{font-size:13px;line-height:1.6;color:var(--muted)}
.step-ex code{font:500 12px/1.4 var(--mono);color:var(--ink);background:var(--surface);padding:1px 4px;border-radius:4px}
.step-chg{display:grid;gap:3px;font-size:13px;line-height:1.6;color:var(--ink);border-top:1px dashed var(--line);padding-top:6px}
.step-chg .lbl{font:600 11px/1.4 var(--sans);letter-spacing:.06em;color:var(--faint)}
.step-chg b{font-family:var(--mono);font-weight:600;color:var(--accent)}
.step-chg i{font-style:normal;font-family:var(--mono);color:var(--got);font-weight:600}
.step-chg s{color:var(--faint)}
.bx.added,.chip-v.added,.kv span.added{border-color:var(--got);background:var(--surface);box-shadow:0 0 0 2px var(--surface-2)}
.bx.added .bx-v,.chip-v.added,.kv span.added b{color:var(--got)}
CSS
rep!(t, ".anim-h .ret{", CSS + ".anim-h .ret{")

# ---- change detection + plain-Chinese phrasing ----
HELPERS = <<~'JS'
function listOf(v){
  if (Array.isArray(v)) return {kind: 'list', items: v};
  if (v && (v.__t === 'deque' || v.__t === 'tuple')) return {kind: 'list', items: v.v || []};
  if (v && v.__t === 'set') return {kind: 'set', items: v.v || []};
  return null;
}
function keyOf(x){ try { return JSON.stringify(x); } catch (e) { return String(x); } }
/** What changed between two values of the same variable, in words a beginner can follow. */
function describeChange(name, oldV, newV){
  const nm = '<b>' + esc(name) + '</b>';
  if (oldV === undefined) {
    if (isPrim(newV)) return nm + ' 有了值 <i>' + esc(shortVal(newV)) + '</i>';
    const l0 = listOf(newV);
    if (l0 && !l0.items.length) return nm + ' 建好了，现在是空的';
    if (newV && newV.__t === 'dict' && !Object.keys(newV.v || {}).length) return nm + ' 建好了，现在是空的';
    return nm + ' 建好了：<i>' + esc(shortVal(newV)) + '</i>';
  }
  if (isPrim(oldV) && isPrim(newV)) return nm + '：<s>' + esc(shortVal(oldV)) + '</s> → <i>' + esc(shortVal(newV)) + '</i>';
  const a = listOf(oldV), b = listOf(newV);
  if (a && b && a.kind === b.kind) {
    const ak = a.items.map(keyOf), bk = b.items.map(keyOf);
    const added = b.items.filter((x, i) => ak.indexOf(keyOf(x)) < 0 || bk.indexOf(keyOf(x)) !== ak.indexOf(keyOf(x)) && i >= a.items.length);
    const removed = a.items.filter(x => bk.indexOf(keyOf(x)) < 0);
    if (added.length && !removed.length) return nm + ' 加入了 <i>' + esc(added.map(shortVal).join('、')) + '</i>';
    if (removed.length && !added.length) return nm + ' 去掉了 <s>' + esc(removed.map(shortVal).join('、')) + '</s>';
    if (b.items.length !== a.items.length) return nm + ' 现在有 <i>' + b.items.length + '</i> 个元素';
    return nm + ' 里的值更新了：<i>' + esc(shortVal(newV)) + '</i>';
  }
  if (oldV && newV && oldV.__t === 'dict' && newV.__t === 'dict') {
    const ov = oldV.v || {}, nv = newV.v || {};
    const addedK = Object.keys(nv).filter(k => !(k in ov));
    const changedK = Object.keys(nv).filter(k => k in ov && keyOf(ov[k]) !== keyOf(nv[k]));
    const goneK = Object.keys(ov).filter(k => !(k in nv));
    if (addedK.length) return nm + ' 记下了 <i>' + esc(addedK.map(k => k + ' → ' + shortVal(nv[k])).join('、')) + '</i>';
    if (changedK.length) return nm + ' 把 <i>' + esc(changedK.map(k => k + ' 改成 ' + shortVal(nv[k])).join('、')) + '</i>';
    if (goneK.length) return nm + ' 删掉了 <s>' + esc(goneK.join('、')) + '</s>';
  }
  if (newV && (newV.__t === 'llist' || newV.__t === 'tree')) return nm + ' 的结构变了：<i>' + esc(shortVal(newV)) + '</i>';
  return nm + ' 变成 <i>' + esc(shortVal(newV)) + '</i>';
}
/** Which entries are new, so the renderer can outline them. */
function addedMarks(oldV, newV){
  const out = new Set();
  const a = listOf(oldV), b = listOf(newV);
  if (b) {
    const ak = a ? a.items.map(keyOf) : [];
    b.items.forEach((x, i) => { if (ak.indexOf(keyOf(x)) < 0) out.add(b.kind === 'set' ? keyOf(x) : i); });
    return out;
  }
  if (newV && newV.__t === 'dict') {
    const ov = (oldV && oldV.__t === 'dict' && oldV.v) || {}, nv = newV.v || {};
    Object.keys(nv).forEach(k => { if (!(k in ov) || keyOf(ov[k]) !== keyOf(nv[k])) out.add(k); });
  }
  return out;
}
JS
rep!(t, "function sameVal(a, b){", HELPERS + "function sameVal(a, b){")

# ---- renderers take an "added" set ----
rep!(t, "function boxesHTML(arr, marks){\n  return '<div class=\"boxes\">' + arr.map((x, i) => {\n    const m = marks && marks[i];\n    return '<div class=\"bx' + (m ? ' bx-mark' : '') + '\">",
        "function boxesHTML(arr, marks, hi){\n  return '<div class=\"boxes\">' + arr.map((x, i) => {\n    const m = marks && marks[i];\n    return '<div class=\"bx' + (m ? ' bx-mark' : '') + (hi && hi.has(i) ? ' added' : '') + '\">")
rep!(t, "function valueHTML(name, v, state){", "function valueHTML(name, v, state, hi){")
rep!(t, "    if (v.every(isPrim)) return boxesHTML(v, pointerMarks(state, name, v));",
        "    if (v.every(isPrim)) return boxesHTML(v, pointerMarks(state, name, v), hi);")
rep!(t, "    return '<div class=\"chips\">' + v.map(x => '<span class=\"chip-v\">' + esc(shortVal(x)) + '</span>').join('') + '</div>';",
        "    return '<div class=\"chips\">' + v.map((x, i) => '<span class=\"chip-v' + (hi && hi.has(i) ? ' added' : '') + '\">' + esc(shortVal(x)) + '</span>').join('') + '</div>';")
rep!(t, "  if (v.__t === 'set') return (v.v || []).length ? '<div class=\"chips\">' + v.v.map(x => '<span class=\"chip-v\">' + esc(shortVal(x)) + '</span>').join('') + '</div>' : '<span class=\"anim-empty\">空集合</span>';",
        "  if (v.__t === 'set') return (v.v || []).length ? '<div class=\"chips\">' + v.v.map(x => '<span class=\"chip-v' + (hi && hi.has(keyOf(x)) ? ' added' : '') + '\">' + esc(shortVal(x)) + '</span>').join('') + '</div>' : '<span class=\"anim-empty\">空集合</span>';")
rep!(t, "  if (v.__t === 'deque') return (v.v || []).length ? boxesHTML(v.v, null) : '<span class=\"anim-empty\">空队列</span>';",
        "  if (v.__t === 'deque') return (v.v || []).length ? boxesHTML(v.v, null, hi) : '<span class=\"anim-empty\">空队列</span>';")
rep!(t, "    return keys.length ? '<div class=\"kv\">' + keys.map(k => '<span><b>' + esc(k) + '</b>: ' + esc(shortVal(v.v[k])) + '</span>').join('') + '</div>' : '<span class=\"anim-empty\">空字典</span>';",
        "    return keys.length ? '<div class=\"kv\">' + keys.map(k => '<span' + (hi && hi.has(k) ? ' class=\"added\"' : '') + '><b>' + esc(k) + '</b>: ' + esc(shortVal(v.v[k])) + '</span>').join('') + '</div>' : '<span class=\"anim-empty\">空字典</span>';")

# ---- the step card, and pass the marks through ----
rep!(t, "  const tr = ANIM.tr, steps = tr.steps, st = steps[ANIM.i] || {};\n  const state = animState(ANIM.i), changed = st.d || {};",
        "  const tr = ANIM.tr, steps = tr.steps, st = steps[ANIM.i] || {};\n" \
        "  const state = animState(ANIM.i), prevState = animState(ANIM.i - 1), changed = st.d || {};\n" \
        "  const marks = {};\n" \
        "  Object.keys(changed).forEach(k => { if (!(changed[k] && changed[k].__del)) marks[k] = addedMarks(prevState[k], state[k]); });\n" \
        "  const sol = solsFor(curP())[S.sol];\n" \
        "  const codeLines = sol.c.split('\\n');\n" \
        "  const lineTxt = st.l > 0 ? (codeLines[st.l - 1] || '').replace(/^\\s+/, '') : '';\n" \
        "  const lineEx = st.l > 0 && Array.isArray(sol.ex) ? (sol.ex[st.l - 1] || '') : '';\n" \
        "  const changeTxt = Object.keys(changed).map(k => changed[k] && changed[k].__del\n" \
        "    ? '<b>' + esc(k) + '</b> 用完了，不再需要'\n" \
        "    : describeChange(k, prevState[k], state[k]));")
rep!(t, "  const varRow = n => {\n    const isAns = hasRet && sameVal(state[n], tr.ret);",
        "  const varRow = n => {\n    const isAns = hasRet && sameVal(state[n], tr.ret);\n    const hi = marks[n];")
rep!(t, "      '<div class=\"vr-v\">' + valueHTML(n, state[n], state) + '</div></div>';",
        "      '<div class=\"vr-v\">' + valueHTML(n, state[n], state, hi) + '</div></div>';")
rep!(t, "    (st.op ? '<div class=\"anim-op\">▶ ' + esc(st.op) + '</div>' : '') +",
        "    (st.op ? '<div class=\"anim-op\">▶ 现在执行：' + esc(st.op) + '</div>' : '') +\n" \
        "    (st.l > 0 ? '<div class=\"step-card\">' +\n" \
        "        '<div class=\"step-line\"><span class=\"ln\">第 ' + st.l + ' 行</span><pre><code>' + hlLine(lineTxt, sol.l) + '</code></pre></div>' +\n" \
        "        (lineEx ? '<div class=\"step-ex\">' + fmtEx(lineEx) + '</div>' : '') +\n" \
        "        (changeTxt.length ? '<div class=\"step-chg\"><span class=\"lbl\">这一步的变化</span>' + changeTxt.map(x => '<div>' + x + '</div>').join('') + '</div>'\n" \
        "          : '<div class=\"step-chg\"><span class=\"lbl\">这一步的变化</span><div>没有变量改变，只是做了判断或跳转</div></div>') +\n" \
        "      '</div>' : '') +")

File.write("template.html", t)
puts "patched"
