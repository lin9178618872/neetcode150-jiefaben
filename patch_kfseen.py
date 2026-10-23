"""v115 ✅ 学过了 (the user: 「把类似的重复关键句标记吧，学完再重新看见类似的没有意义」): in ⭐ 先看关键的几行, a ★ line whose
招式 (k.p, the same pattern 🔗 同一招 uses) already came up in an earlier problem — the 题单 in course order NeetCode 150 →
代码随想录 → 接着刷 → 大厂真题, each grouped by category as the page lists it — or in any problem the user has rated, is marked
「✅ 学过了」 with where it was learned, its explanation folded behind 「再看一遍讲解」, and moved after the new lines.
Run after patch_kffirst."""
t = open('template.html', encoding='utf-8').read()

def sub(a, b):
    global t
    assert t.count(a) == 1, (t.count(a), a[:80])
    t = t.replace(a, b)

js = r"""/* ---------- ✅ v115 学过了：a key line whose 招式 an earlier problem (course order) or a rated problem already taught ---------- */
let COURSE_AT = null;
function courseAt(){
  if (COURSE_AT) return COURSE_AT;
  COURSE_AT = new Map(); let n = 0;
  ['nc', 'carl', 'ext', 'zt'].forEach(src => {
    const cats = new Map();
    DATA.forEach(q => { if (q.src !== src) return; if (!cats.has(q.cat)) cats.set(q.cat, []); cats.get(q.cat).push(q); });
    cats.forEach(a => a.forEach(q => COURSE_AT.set(q.id, n++)));
  });
  return COURSE_AT;
}
/** {pat, o: the occurrence to point to, rated} or null when this line's 招式 is new here */
function kfSeen(p, k){
  if (!k.p || !PATS[k.p]) return null;
  const at = courseAt(), me = at.has(p.id) ? at.get(p.id) : Infinity;
  let first = null, done = null;
  (patOcc()[k.p] || []).forEach(o => {
    if (o.q === p) return;
    const a = at.get(o.q.id);
    if (a < me && (!first || a < at.get(first.q.id))) first = o;
    if (statusOf(o.q.id) !== 'new' && (!done || a < at.get(done.q.id))) done = o;
  });
  return done || first ? {pat: PATS[k.p], o: done || first, rated: !!done} : null;
}
function kfSeenHTML(sn){
  const q = sn.o.q, list = LISTS[q.src] ? esc(LISTS[q.src].label) + ' 的 ' : '';
  const go = '" href="#/' + esc(q.id) + '" data-id="' + esc(q.id) + '" data-l="' + sn.o.l + '"';
  return '<div class="kf-seen-l"><p><span class="kf-seen-b">✅ 学过了</span>同一招「' + esc(sn.pat.name) + '」：' +
      (sn.rated ? '你在 ' : '在前面 ') + list + '<a class="kf-seen-go' + go + '>' + esc((q.n ? '#' + q.n + ' ' : '') + q.name) + '</a>' +
      ' 的第 ' + sn.o.l + ' 行' + (sn.rated ? '学过（打过分）' : '第一次学') + '，就是这一句：</p>' +
    '<a class="kf-seen-go kf-seen-code' + go + ' title="去那题看这一行"><code>' + hlLine(sn.o.code, 'py') + '</code><span class="kf-seen-arr">去那题看 →</span></a>' +
    (sn.o.why ? '<p class="kf-seen-why"><b>在那题：</b>' + fmtEx(sn.o.why) + '</p>' : '') +
    '<p class="kf-seen-tip">不用再学；忘了就点「再看一遍讲解」</p></div>';
}
"""
sub("const KF_OPEN = new Set();\n", js + "const KF_OPEN = new Set();\n")
sub("  const items = s.key.map((k0, i) => {\n    const k = Object.assign({}, k0, (s.kx || [])[i] || {}), x = ex[k.l - 1] || '';\n    return '<li class=\"kf-it\" data-i=\"' + i + '\">' +",
    "  const seenOf = s.key.map(k0 => kfSeen(p, k0));\n"
    "  const itemsA = s.key.map((k0, i) => {\n    const k = Object.assign({}, k0, (s.kx || [])[i] || {}), x = ex[k.l - 1] || '', sn = seenOf[i];\n"
    "    return '<li class=\"kf-it' + (sn ? ' kf-seen' : '') + '\" data-i=\"' + i + '\">' +")
sub("'<pre><code>' + hlLine((lines[k.l - 1] || '').trim(), s.l) + '</code></pre>' + (lvRuns(s, k.l).length ? lvBtn(k.l) : '') + '</div>' +\n",
    "'<pre><code>' + hlLine((lines[k.l - 1] || '').trim(), s.l) + '</code></pre>' + (lvRuns(s, k.l).length ? lvBtn(k.l) : '') + '</div>' +\n"
    "      (sn ? kfSeenHTML(sn) + '<details class=\"kf-seen-more\"><summary>再看一遍讲解</summary>' : '') +\n")
sub("      kfSimHTML(p, k0, i) + (k.how || k.when || simHas(p, k0) ? '</details>' : '') +\n    '</li>';\n  }).join('');\n",
    "      kfSimHTML(p, k0, i) + (k.how || k.when || simHas(p, k0) ? '</details>' : '') + (sn ? '</details>' : '') +\n    '</li>';\n  });\n"
    "  const nSeen = seenOf.filter(Boolean).length, allSeen = nSeen === s.key.length;\n"
    "  const items = itemsA.filter((_, i) => !seenOf[i]).concat(itemsA.filter((_, i) => seenOf[i])).join('');\n")
sub("做完再点开对答案（' + s.key.length + ' 行关键代码）</span>'",
    "做完再点开对答案（' + s.key.length + ' 行关键代码' + (allSeen ? '，都学过了' : nSeen ? '，' + nSeen + ' 行学过了' : '') + '）</span>'")
sub("'这题最关键的 ' + s.key.length + ' 行，先看懂它们，再从下面的宝宝题一步一步做；每行的「🛠️ 用法和例子」点开看'",
    "(allSeen ? '这题最关键的 ' + s.key.length + ' 行，用的招式前面都学过了 ✅，扫一眼就好，直接做下面的宝宝题' :"
    " '这题最关键的 ' + s.key.length + ' 行' + (nSeen ? '（' + nSeen + ' 行学过了，折在后面）' : '') + '，先看懂它们，再从下面的宝宝题一步一步做；每行的「🛠️ 用法和例子」点开看')")
# its link opens that problem at the line, like 同一招's rows
sub("const sg = e.target.closest('.ksim-go');", "const sg = e.target.closest('.ksim-go, .kf-seen-go');")
css = (".kf-it.kf-seen{background:var(--surface-2);border-style:dashed}.kf-seen .kb,.kf-seen .kb.top{background:var(--surface);border-color:var(--line);color:var(--muted)}"
       ".kf-seen .kf-code pre{opacity:.75}"
       ".kf-seen-l{display:grid;gap:4px;font-size:13px;line-height:1.7;color:var(--muted)}.kf-seen-l p{margin:0}"
       ".kf-seen-code{display:flex;flex-wrap:wrap;align-items:baseline;gap:2px 10px;padding:4px 10px;border-radius:6px;background:var(--code-bg);border:1px solid var(--code-line);text-decoration:none;color:var(--ink)}"
       ".kf-seen-code:hover{border-color:var(--accent)}.kf-seen-code code{flex:1 1 220px;min-width:0;font:600 13px/1.6 var(--mono);white-space:pre-wrap;overflow-wrap:anywhere}"
       ".kf-seen-arr{margin-left:auto;font-size:12px;color:var(--accent)}.kf-seen-why b{color:var(--ink);font-weight:600}.kf-seen-why code{font:500 12px/1.4 var(--mono);background:var(--code-line);padding:1px 4px;border-radius:4px;overflow-wrap:anywhere}.kf-seen-tip{font-size:12px;color:var(--faint)}"
       ".kf-seen-b{display:inline-block;margin-right:6px;padding:0 6px;border-radius:4px;"
       "background:color-mix(in srgb,var(--got) 14%,transparent);color:var(--got);font-weight:700}.kf-seen-go{color:var(--accent)}"
       ".kf-seen-more{display:grid;gap:6px}.kf-seen-more>summary{cursor:pointer;width:max-content;max-width:100%;color:var(--accent);font:600 13px/1.5 var(--sans)}"
       ".kf-seen-more[open]>summary{margin-bottom:2px}html.m .kb.top{display:inline-block}")
sub(".kf-1st{color:var(--key)}", ".kf-1st{color:var(--key)}" + css)
open('template.html', 'w', encoding='utf-8').write(t)
print('patched ✅ 学过了 key lines')
