"""v125 📖 大白话题意 (the user: 「我看不懂里面题目的意思啊，我看起来很吃力啊…专门简单解析一下题目什么意思的，只解析 neetcode 150」,
then chose every small card): under the task of each NeetCode 150 card (m.plain, tiyi/plain/<id>.json) a box 「📖 题目看不懂？用大白话讲一遍」
— one sentence, a comparison from daily life, what you get, what you hand back, one example walked through, what not to get wrong.
Open by default; folding it is remembered for every card (ls plainFold). Run after patch_vary5."""
t = open('template.html', encoding='utf-8').read()

def sub(a, b, n=1):
    global t
    assert t.count(a) == n, (t.count(a), a[:90])
    t = t.replace(a, b)

sub("""    '<p class="mini-ask" data-k="ask">' + bi(fmtEx(m.ask), m.en && fmtEx(m.en.ask)) + '</p>' + ex + kpHTML(p, lv) +""",
    """    '<p class="mini-ask" data-k="ask">' + bi(fmtEx(m.ask), m.en && fmtEx(m.en.ask)) + '</p>' + plainHTML(m) + ex + kpHTML(p, lv) +""")
sub("""/** a row of buttons under a small label (按钮分组); nothing when the row has no buttons */""",
    """/** 📖 大白话题意 of a NeetCode 150 card: what the task means in plain words (folded once the reader folds one: ls plainFold) */
function plainHTML(m){
  const q = m.plain; if (!q) return '';
  const t = (m.tests || [])[q.k || 0];
  const li = a => '<ul>' + (a || []).map(x => '<li>' + fmtEx(x) + '</li>').join('') + '</ul>';
  return '<details class="mini-plain"' + (ls.get('plainFold', false) ? '' : ' open') + '><summary>📖 题目看不懂？用大白话讲一遍</summary>' +
    '<p class="pl-one">👉 ' + fmtEx(q.one) + '</p>' +
    '<p class="pl-story"><b>🎈 打个比方</b>' + fmtEx(q.story) + '</p>' +
    '<div class="pl-row"><b>📥 给你</b>' + li(q.give) + '</div>' +
    '<div class="pl-row"><b>📤 交出</b><p>' + fmtEx(q.want) + '</p></div>' +
    '<div class="pl-walk"><b>👣 用例子走一遍</b>' + (t ? '<code class="pl-call">' + esc(miniCall(m, t)) + ' → ' + esc(pyRepr(t.out)) + '</code>' : '') +
      '<p>' + fmtEx(q.walk).replace(/\\n/g, '<br>') + '</p></div>' +
    '<div class="pl-row pl-watch"><b>⚠️ 别弄错</b>' + li(q.watch) + '</div>' +
  '</details>';
}
document.addEventListener('toggle', e => { if (e.target.matches && e.target.matches('details.mini-plain')) ls.set('plainFold', !e.target.open); }, true);
/** a row of buttons under a small label (按钮分组); nothing when the row has no buttons */""")
sub(".mini-ask{margin:0;font-size:14.5px;line-height:1.75;color:var(--ink)}",
    ".mini-ask{margin:0;font-size:14.5px;line-height:1.75;color:var(--ink)}\n"
    ".mini-plain{margin:10px 0 4px;border:1px solid color-mix(in srgb,var(--got) 35%,var(--line));border-radius:10px;background:color-mix(in srgb,var(--got) 6%,var(--surface));padding:2px 12px}"
    ".mini-plain>summary{cursor:pointer;padding:7px 0;font-weight:600;color:var(--ink);font-size:14px}"
    ".mini-plain[open]>summary{border-bottom:1px dashed var(--line);margin-bottom:8px}"
    ".mini-plain p{margin:0 0 8px;font-size:14.5px;line-height:1.75;color:var(--ink)}"
    ".mini-plain .pl-one{font-weight:600;font-size:15px}"
    ".mini-plain b{display:block;font-size:12.5px;color:var(--muted);margin-bottom:2px;font-weight:600}"
    ".mini-plain ul{margin:0 0 8px;padding-left:20px;font-size:14.5px;line-height:1.7;color:var(--ink)}"
    ".mini-plain code{font:500 12.5px/1.4 var(--mono);background:var(--code-line);padding:1px 4px;border-radius:4px;overflow-wrap:anywhere}"
    ".mini-plain .pl-call{display:inline-block;margin:2px 0 6px;max-width:100%}"
    ".mini-plain .pl-watch ul{color:var(--ink)}"
    "html.m .mini-plain p,html.m .mini-plain ul{font-size:15.5px}")
open('template.html', 'w', encoding='utf-8').write(t)
print('patched 大白话题意')
