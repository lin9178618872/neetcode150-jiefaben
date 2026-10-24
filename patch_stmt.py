"""v152 📄 原题题目 中文 / English (the user: 「把原题题目中英文版本加上去原题解法的前面吧，先加前面三个标签」): a card right before
「我的解法」 with the statement in both languages — p.stmt = {cn, en}, one of them leetcode.cn's / NeetCode's own text, the other its
translation (tiyi/stmt, tiyi/stmt_pack.py → build.rb). 中英对照 (side by side on a wide screen) / 中文 / English, remembered
(ls 'stmtLang'); folded or not remembered too (ls 'stmtOpen'). A 「原题」 chip in the section row. Packed with the details (NCZ_P)."""
t = open('template.html', encoding='utf-8').read()

def sub(a, b, n=1):
    global t
    assert t.count(a) == n, (t.count(a), a[:90])
    t = t.replace(a, b)

sub("const NCZ_P = ['vary', 'mini', 'ti', 'baby', 'sum', 'exo', 'mid', 'dirs', 'up', 'best'],",
    "const NCZ_P = ['vary', 'mini', 'ti', 'baby', 'sum', 'exo', 'mid', 'dirs', 'up', 'best', 'stmt'],")
sub("    tiyiHTML(p) +\n    '<section class=\"sols\" aria-label=\"我的解法\">' +",
    "    tiyiHTML(p) +\n    stmtHTML(p) +\n    '<section class=\"sols\" aria-label=\"我的解法\">' +")
sub("['进阶', '#detail .mini.lv-mid'], ['解法', '#detail .sols'],",
    "['进阶', '#detail .mini.lv-mid'], ['原题', '#detail .ostmt'], ['解法', '#detail .sols'],")
sub("function tiyiHTML(p){", r"""/* v152 📄 原题题目 before 我的解法: p.stmt = {cn, en} (tiyi/stmt_pack.py). Lines are kept as they are; 示例 / 输入 / 输出 / 提示 lines
   get a look of their own. 中英对照 / 中文 / English (ls 'stmtLang'), open or folded (ls 'stmtOpen') */
function stmtLines(text){
  return String(text || '').split('\n').map(l => {
    const s = l.replace(/ /g, ' ').trim();
    if (!s) return '<div class="os-gap"></div>';
    const k = /^(示例|Example)\s*\d*\s*[:：]?$/.test(s) ? 'ex-h' : /^(输入|输出|Input|Output)\s*[:：]/.test(s) ? 'io' :
      /^(解释|Explanation)\s*[:：]/.test(s) ? 'why' : /^(提示|Constraints|进阶|Follow-up|Follow up)\s*[:：]/.test(s) ? 'sec' : /^[•*]\s/.test(s) ? 'li' : '';
    return '<div class="os-l' + (k ? ' ' + k : '') + '">' + esc(s.replace(/^\*\s/, '• ')) + '</div>';
  }).join('');
}
function stmtHTML(p){
  const s = p.stmt;
  if (!s || !(s.cn || s.en)) return '';
  let show = ls.get('stmtLang', 'both');
  if (!['both', 'cn', 'en'].includes(show)) show = 'both';
  const btn = (k, lbl) => '<button type="button" data-os="' + k + '" aria-pressed="' + (show === k) + '">' + lbl + '</button>';
  const col = (k, lbl, lang) => s[k] ? '<div class="os-col" data-lang="' + k + '" lang="' + lang + '"><div class="os-h">' + lbl + '</div>' + stmtLines(s[k]) + '</div>' : '';
  return '<details class="ostmt" data-show="' + show + '"' + (ls.get('stmtOpen', true) !== false ? ' open' : '') + '><summary><span class="tag">📄 原题题目</span>' +
    '<span class="os-sub">' + esc((p.n ? p.n + '. ' : '') + [p.cn, p.name].filter(Boolean).join(' · ')) + '</span></summary>' +
    '<div class="os-tabs" role="group" aria-label="题目语言">' + btn('both', '中英对照') + btn('cn', '中文') + btn('en', 'English') + '</div>' +
    '<div class="os-cols">' + col('cn', '中文', 'zh') + col('en', 'English', 'en') + '</div></details>';
}
if (typeof document !== 'undefined') {
  document.addEventListener('click', e => {
    const b = e.target.closest && e.target.closest('.ostmt [data-os]');
    if (!b) return;
    const box = b.closest('.ostmt');
    box.dataset.show = b.dataset.os;
    box.querySelectorAll('[data-os]').forEach(x => x.setAttribute('aria-pressed', String(x === b)));
    ls.set('stmtLang', b.dataset.os);
  });
  document.addEventListener('toggle', e => { if (e.target.classList && e.target.classList.contains('ostmt')) ls.set('stmtOpen', e.target.open); }, true);
}
function tiyiHTML(p){""")
css = (".ostmt{margin:14px 0;padding:10px 16px 14px;border:1px solid var(--line);border-radius:12px;background:var(--surface)}"
       ".ostmt>summary{display:flex;flex-wrap:wrap;align-items:baseline;gap:6px 10px;cursor:pointer;list-style:none}"
       ".ostmt>summary::-webkit-details-marker{display:none}.ostmt>summary::after{content:'▸ 展开';margin-left:auto;font-size:12px;color:var(--accent)}"
       ".ostmt[open]>summary::after{content:'▾ 收起'}.os-sub{font-size:13px;color:var(--muted)}"
       ".os-tabs{display:flex;flex-wrap:wrap;gap:6px;margin:10px 0}"
       ".os-tabs button{padding:3px 12px;border:1px solid var(--line);border-radius:99px;background:var(--surface);color:var(--ink);font:500 12.5px/1.5 var(--sans);cursor:pointer}"
       ".os-tabs button[aria-pressed=\"true\"]{background:var(--accent);border-color:var(--accent);color:var(--accent-ink)}"
       ".os-cols{display:grid;gap:12px 24px}.ostmt[data-show=\"both\"] .os-cols{grid-template-columns:repeat(auto-fit,minmax(min(100%,320px),1fr))}"
       ".ostmt[data-show=\"cn\"] .os-col[data-lang=\"en\"],.ostmt[data-show=\"en\"] .os-col[data-lang=\"cn\"]{display:none}"
       ".ostmt:not([data-show=\"both\"]) .os-h{display:none}"
       ".os-col{min-width:0;font-size:14px;line-height:1.75;color:var(--ink)}"
       ".os-h{margin-bottom:4px;font:600 12px/1.5 var(--sans);letter-spacing:.04em;color:var(--faint)}"
       ".os-l{overflow-wrap:anywhere}.os-gap{height:6px}.os-l.ex-h,.os-l.sec{margin-top:4px;font-weight:700}"
       ".os-l.io{margin:2px 0;padding:2px 8px;border-radius:6px;background:var(--code-bg);font:13px/1.65 var(--mono);white-space:pre-wrap}"
       ".os-l.why{color:var(--muted)}.os-l.li{padding-left:6px}html.m .os-tabs button{min-height:34px}")
sub(".baby-link{", css + ".baby-link{")
open('template.html', 'w', encoding='utf-8').write(t)
print('patched template.html (📄 原题题目 中文 / English)')
