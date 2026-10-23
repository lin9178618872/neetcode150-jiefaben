"""v128 🧭 这题如果变形，会往哪几个方向变？ (the user: 「在每一题原题下面写一个按钮出来，假如他变形的话大概会有哪几个方向会变形？」,
chose NeetCode 150 only, 5–8 directions with explanations): under 「我的解法」 of each NeetCode 150 problem, a folded button; opened,
a one-line tip and the directions (tiyi/dirs/<id>.json → p.dirs = {tip, dirs: [{name, how, fix, hard, cards, site}]}), each
with how the question changes, what the solution must change, how much harder, the site's own cards made that way (a button
that shows the card — turning 新手模式 off / showing the hidden 变形题 when needed — and scrolls to it) and the site problems
that ARE that variation. Run after patch_sim."""
t = open('template.html', encoding='utf-8').read()

def sub(a, b, n=1):
    global t
    assert t.count(a) == n, (t.count(a), a[:90])
    t = t.replace(a, b)

sub("""    '</section>' +
sumHTML(p) +
nbLaterHTML(p) +""", """    '</section>' +
dirsHTML(p) +
sumHTML(p) +
nbLaterHTML(p) +""")

sub("""/** 🔗 the site problems most like this card (m.sim)""", """/** 🧭 v128 which ways this problem is usually changed (p.dirs), folded under 「我的解法」 */
const DIR_HARD = ['', '差不多', '难一点', '难不少', '难很多'];
function dirsHTML(p){
  const D = p.dirs;
  if (!D || !D.dirs || !D.dirs.length) return '';
  const card = lv => { const v = (p.vary || [])[+lv.slice(1)], L = MINI_LV[lv];
    return v && L ? '<button type="button" class="dir-card" data-dirgo="' + lv + '" title="跳到这张卡（藏着的话先显示）">' + L.icon + ' ' + esc(L.name) + '「' + esc(v.title) + '」</button>' : ''; };
  const site = id => { const q = byId.get(id); if (!q) return '';
    return '<a class="dir-site" href="#/' + esc(q.id) + '">' + (q.n ? esc(q.n) + '. ' : '') + esc(q.name) + (q.cn ? ' <span class="sim-cn">' + esc(q.cn) + '</span>' : '') +
      ' <span class="sim-src">' + (SIM_SRC[q.src] || '') + '</span></a>'; };
  return '<details class="dirs"><summary><span class="dirs-t">🧭 这题如果变形，会往哪几个方向变？</span><span class="dirs-n">' + D.dirs.length + ' 个方向</span></summary>' +
    '<div class="dirs-body">' + (D.tip ? '<p class="dirs-tip">💡 ' + fmtEx(D.tip) + '</p>' : '') +
    '<ol class="dirs-list">' + D.dirs.map(d => {
      const cs = (d.cards || []).map(card).filter(Boolean), ss = (d.site || []).map(site).filter(Boolean);
      return '<li><div class="dir-h"><b>' + esc(d.name) + '</b><span class="dir-hard h' + d.hard + '" title="比原题">' +
          '<i></i><i></i><i></i><i></i>' + (DIR_HARD[d.hard] || '') + '</span></div>' +
        '<p><span class="dir-k">题目变成</span>' + fmtEx(d.how) + '</p>' +
        '<p><span class="dir-k">解法要改</span>' + fmtEx(d.fix) + '</p>' +
        (cs.length ? '<div class="dir-row"><span class="dir-k">练这张卡</span>' + cs.join('') + '</div>' : '') +
        (ss.length ? '<div class="dir-row"><span class="dir-k">网站上的题</span>' + ss.join('') + '</div>' : '') + '</li>';
    }).join('') + '</ol></div></details>';
}
/** a direction's card button: show the card (新手模式 off, the hidden 变形题 shown, a folded 🏢 card opened), then scroll to it */
function dirsGo(lv){
  const go = () => {
    if (/^v[014]$/.test(lv) && HIDE.vary) { HIDE.vary = false; ls.set('hideVary', false); hideApply(); }
    const el = $('#detail .mini.lv-' + lv);
    if (!el) return;
    el.classList.remove('v2-fold');
    el.scrollIntoView({block: 'start'});        // straight there (thousands of px down), then the card flashes
    el.classList.remove('dir-flash'); void el.offsetWidth; el.classList.add('dir-flash');
  };
  if (NBM.on) { nbSet(false); setTimeout(go, 150); }     // 新手模式 off draws the problem again: scroll once it is drawn
  else go();
}
if (typeof document !== 'undefined') document.addEventListener('click', e => {
  const b = e.target.closest && e.target.closest('.dir-card');
  if (b) dirsGo(b.dataset.dirgo);
});
/** 🔗 the site problems most like this card (m.sim)""")

sub(".mini-sim{display:grid;", ".dirs{margin:14px 0 4px;border:1px solid var(--line);border-radius:12px;background:var(--surface)}"
    ".dirs>summary{display:flex;flex-wrap:wrap;align-items:center;gap:4px 10px;padding:12px 16px;cursor:pointer;list-style:none}"
    ".dirs>summary::-webkit-details-marker{display:none}"
    ".dirs-t{font-weight:700;font-size:15px;color:var(--accent)}.dirs>summary::after{content:'▸ 展开';margin-left:auto;font-size:12.5px;color:var(--accent)}.dirs[open]>summary::after{content:'▾ 收起'}"
    ".dirs-n{font-size:12.5px;color:var(--muted)}"
    ".dirs-body{display:grid;gap:12px;padding:0 16px 16px}.dirs-tip{margin:0;font-size:14px;line-height:1.7;color:var(--ink)}"
    ".dirs-list{display:grid;gap:10px;margin:0;padding:0;list-style:none;counter-reset:dir}"
    ".dirs-list>li{display:grid;gap:6px;min-width:0;padding:10px 12px 10px 40px;border:1px solid var(--line);border-radius:10px;background:var(--bg);position:relative;counter-increment:dir}"
    ".dirs-list>li::before{content:counter(dir);position:absolute;left:12px;top:10px;width:20px;height:20px;border-radius:50%;background:var(--accent);color:var(--accent-ink);font:700 12px/20px var(--sans);text-align:center}"
    ".dir-h{display:flex;flex-wrap:wrap;align-items:center;gap:4px 10px}.dir-h b{font-size:14.5px}"
    ".dir-hard{display:inline-flex;align-items:center;gap:2px;font-size:12px;color:var(--muted)}.dir-hard i{width:7px;height:7px;border-radius:2px;background:var(--line)}"
    ".dir-hard i:last-of-type{margin-right:4px}.dir-hard.h1 i:nth-child(-n+1),.dir-hard.h2 i:nth-child(-n+2),.dir-hard.h3 i:nth-child(-n+3),.dir-hard.h4 i:nth-child(-n+4){background:var(--accent)}"
    ".dirs-list p{margin:0;font-size:13.5px;line-height:1.7;color:var(--ink)}"
    ".dir-k{display:inline-block;margin-right:8px;padding:0 6px;border-radius:4px;background:var(--line);font-size:11.5px;font-weight:600;color:var(--muted);vertical-align:1px}"
    ".dir-row{display:flex;flex-wrap:wrap;align-items:baseline;gap:6px 8px;font-size:13.5px}"
    ".dir-card{padding:2px 10px;border:1px solid var(--accent);border-radius:99px;background:var(--surface);color:var(--accent);font:600 12.5px/1.6 var(--sans);cursor:pointer;text-align:left}"
    ".dir-site{color:var(--accent);font-weight:600;text-decoration:none}.dir-site:hover{text-decoration:underline}"
    ".mini.dir-flash{animation:keyFlash 1.6s ease}"
    ".mini-sim{display:grid;")
# p.dirs is packed with the other details (build.rb HEAVY_P), so the page must know it is one
sub("const NCZ_P = ['vary', 'mini', 'ti', 'baby', 'sum', 'exo', 'mid'],", "const NCZ_P = ['vary', 'mini', 'ti', 'baby', 'sum', 'exo', 'mid', 'dirs'],")
open('template.html', 'w', encoding='utf-8').write(t)
print('patched 变形方向')
