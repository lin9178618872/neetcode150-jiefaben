"""v139 🔹 中频变形 (the user: 「你帮我用另外一个符号标记哪些变形题属于中频的吧」): a variant card that is not ⭐ but whose most
similar site problem is 常考 or more (build.rb m["midf"], the same company-frequency data as ⭐) gets a 🔹 line on the card (kept
when folded), 🔹 on its 🧭 box button, and the problem's ⭐ 必刷变形 line says how many 🔹 cards it has, with their chips folded
under 「🔹 中频变形」. Run after patch_starsum."""
t = open('template.html', encoding='utf-8').read()

def sub(a, b, n=1):
    global t
    assert t.count(a) == n, (t.count(a), a[:90])
    t = t.replace(a, b)

sub("    (L.vary ? starHTML(m) : '') +\n", "    (L.vary ? starHTML(m) : '') +\n    (L.vary ? midfHTML(m) : '') +\n")
sub(":not(.v-star):not(.up-from)", ":not(.v-star):not(.up-from):not(.v-mid)", 10)
sub("(L.vary && m.star ? ' is-star' : '')", "(L.vary && m.star ? ' is-star' : '') + (L.vary && m.midf ? ' is-mid' : '')")
sub("(v.star ? '⭐ ' : '')", "(v.star ? '⭐ ' : v.midf ? '🔹 ' : '')")
sub("function starSumHTML(p){", """/** 🔹 v139: a card that is not ⭐ but like a 常考-or-more problem */
function midfHTML(m){
  const s = m.midf;
  return s ? '<p class="v-mid" title="按它最像的网站题目在大厂的真实考频（LeetCode 公司标签）估的">' +
    '<b>🔹 中频变形</b><span>也和「' + esc(s.t) + '」很像（那道题在大厂' + FQ_LV[s.lv] + (s.n ? '，最近半年 ' + s.n + ' 家考过' : '') + '），但这题已经有更像的 ⭐ 卡，考到它的机会小一些：刷完 ⭐ 有时间再刷</span></p>' : '';
}
function midfChipsHTML(p){
  const ms = (p.vary || []).map((v, k) => [v, 'v' + k]).filter(([v]) => v && v.midf);
  if (!ms.length) return '';
  return '<details class="mid-chips"><summary>🔹 另有 <b>' + ms.length + '</b> 道中频变形（排在 ⭐ 后面，有时间再刷）</summary><div class="star-chips">' +
    ms.map(([m, lv]) => { const L = MINI_LV[lv]; return '<button type="button" class="dir-card mid-chip" data-dirgo="' + lv + '" title="跳到这张卡">🔹 ' + L.icon + ' ' + esc(L.name) + '「' + esc(m.title) + '」</button>'; }).join('') + '</div></details>';
}
function starSumHTML(p){""")
sub("""  if (!n) return '<p class="target star-sum none"><span class="tag">⭐ 必刷变形</span><span>0 道：这题的变形题，像的题在大厂都考得不多，先把原题做熟就好</span></p>';""",
    """  if (!n) return '<div class="star-sum none"><p class="target"><span class="tag">⭐ 必刷变形</span><span>0 道：这题的变形题，像的题在大厂都考得不多，先把原题做熟就好</span></p>' + midfChipsHTML(p) + '</div>';""")
sub("""    '<div class="star-chips">' + vs.map(chip).join('') + us.map(chip).join('') + '</div></div>';""",
    """    '<div class="star-chips">' + vs.map(chip).join('') + us.map(chip).join('') + '</div>' + midfChipsHTML(p) + '</div>';""")
sub(".star-chips{display:flex;flex-wrap:wrap;gap:6px}",
    ".star-chips{display:flex;flex-wrap:wrap;gap:6px}"
    ".v-mid{display:flex;flex-wrap:wrap;align-items:baseline;gap:2px 10px;margin:0;padding:6px 12px;border:1px dashed color-mix(in srgb,var(--accent) 45%,var(--line));border-radius:8px;background:color-mix(in srgb,var(--accent) 6%,var(--surface));font-size:13px;line-height:1.6}"
    ".v-mid b{color:var(--ink);font-size:13.5px}.v-mid span{color:var(--muted);min-width:0;overflow-wrap:anywhere}"
    ".mid-chips>summary{cursor:pointer;font-size:13px;color:var(--muted);padding:2px 0}.mid-chips>summary b{color:var(--accent)}.mid-chips .star-chips{margin-top:6px}"
    ".mid-chip{border-style:dashed;max-width:100%;overflow-wrap:anywhere}")
open('template.html', 'w', encoding='utf-8').write(t)
print('patched 中频变形')
