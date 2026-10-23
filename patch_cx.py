"""v142 ⏱️ 复杂度 (the user: 「给我写上neetcode 150，算法随想录跟接着刷里面的题目跟变形题你每条解法的算法复杂度」):
- every card (🍼 / 🧩 / 🧗 / 🔀 / 🏢 / 🧭 / ⬆️) of nc / carl / ext: a 「⏱️ 复杂度 时间 O(…) · 空间 O(…)」 line in its 👀 答案和解析, right under
  the answer (build.rb m["cx"] = {t, s, d: what the letters are, w: why} — written by agents (tiyi/cx) or read off 面试时这样说);
  the card's 🧠 map takes its 复杂度 branch from it too;
- each solution's own 「时间 · 空间」 (s.cx, in the 整体思路 header) becomes the same visible chip, and shows even without 整体思路.
Run after patch_mmstep."""
t = open('template.html', encoding='utf-8').read()

def sub(a, b, n=1):
    global t
    assert t.count(a) == n, (t.count(a), a[:90])
    t = t.replace(a, b)

sub("""    '<div class="mini-ans" hidden>' + miniExHTML(m) +""", """    '<div class="mini-ans" hidden>' + miniExHTML(m) + cardCxHTML(m) +""")
sub("""  String(m.talk || '').replace(/(时间|空间)[^O。；]{0,10}(O\\((?:[^()]|\\([^()]*\\))*\\))/g, (a, k, o) => { if (!seen[k]) { seen[k] = 1; cx.push(leaf('<b>' + k + ' ' + esc(o) + '</b>')); } return a; });""",
    """  if (m.cx) { cx.push(leaf('<b>时间 ' + esc(m.cx.t) + '</b>'), leaf('<b>空间 ' + esc(m.cx.s) + '</b>')); if (m.cx.w) cx.push(leaf(fmtEx(m.cx.w))); }
  else String(m.talk || '').replace(/(时间|空间)[^O。；]{0,10}(O\\((?:[^()]|\\([^()]*\\))*\\))/g, (a, k, o) => { if (!seen[k]) { seen[k] = 1; cx.push(leaf('<b>' + k + ' ' + esc(o) + '</b>')); } return a; });""")
sub("""  if (s.idea) body += '<div class="idea"><div class="idea-h"><span class="tag">整体思路</span>' + (s.cx ? '<span class="cx">' + esc(s.cx) + '</span>' : '') +""",
    """  if (!s.idea && s.cx) body += '<p class="sol-cx"><span class="cx">⏱️ ' + esc(s.cx) + '</span></p>';
  if (s.idea) body += '<div class="idea"><div class="idea-h"><span class="tag">整体思路</span>' + (s.cx ? '<span class="cx" title="这份解法的时间复杂度和空间复杂度">⏱️ ' + esc(s.cx) + '</span>' : '') +""")
sub("function miniExHTML(m){", """/** ⏱️ v142: the card's 时间 / 空间 complexity, under its answer */
function cardCxHTML(m){
  const c = m && m.cx;
  if (!c) return '';
  return '<div class="mini-cx"><p class="mini-cx-h"><span class="tag">⏱️ 复杂度</span><b>时间 ' + esc(c.t) + '</b><b>空间 ' + esc(c.s) + '</b>' +
    (c.d ? '<span class="mini-cx-d">' + fmtEx(c.d) + '</span>' : '') + '</p>' +
    (c.w ? '<p class="mini-cx-w">' + fmtEx(c.w) + '</p>' : '') +
    (c.tw ? '<p class="mini-cx-tw">⚠️ 下面「🎤 面试时这样说」里的复杂度写得不对，以这里为准：' + fmtEx(c.tw) + '</p>' : '') + '</div>';
}
function miniExHTML(m){""")
sub(".idea-h .cx{font:500 12px/1.3 var(--mono);color:var(--muted)}",
    ".idea-h .cx{font:600 12.5px/1.4 var(--mono);color:var(--ink);background:color-mix(in srgb,var(--accent) 10%,var(--surface));border:1px solid color-mix(in srgb,var(--accent) 30%,var(--line));border-radius:99px;padding:1px 10px;overflow-wrap:anywhere}"
    ".sol-cx{margin:8px 0}.sol-cx .cx{font:600 12.5px/1.4 var(--mono);color:var(--ink);background:color-mix(in srgb,var(--accent) 10%,var(--surface));border:1px solid color-mix(in srgb,var(--accent) 30%,var(--line));border-radius:99px;padding:2px 10px}"
    ".mini-cx{margin:10px 0;padding:8px 12px;border:1px solid color-mix(in srgb,var(--accent) 30%,var(--line));border-radius:10px;background:color-mix(in srgb,var(--accent) 6%,var(--surface))}"
    ".mini-cx-h{display:flex;flex-wrap:wrap;align-items:baseline;gap:4px 12px;margin:0}.mini-cx-h b{font:600 13.5px/1.5 var(--mono);color:var(--ink)}"
    ".mini-cx-d{font-size:12.5px;color:var(--muted);min-width:0;overflow-wrap:anywhere}"
    ".mini-cx-w{margin:4px 0 0;font-size:13px;line-height:1.65;color:var(--ink);overflow-wrap:anywhere}"
    ".mini-cx-tw{margin:6px 0 0;padding:4px 8px;border-radius:6px;background:color-mix(in srgb,var(--forgot) 12%,var(--surface));font-size:13px;line-height:1.6;color:var(--ink);overflow-wrap:anywhere}")
open('template.html', 'w', encoding='utf-8').write(t)
print('patched 复杂度')
