"""v120 🧗 进阶小题 (the user: 「把 neetcode 150 系列的全部需要改的都改吧」, after the ladder review): a problem may get a fourth
step p.mid between 🧩 热身小题 and 原题 (tiyi/ladderfix → build.rb). Its card is drawn like the 热身小题 (miniHTML lv 'mid'),
with 🔍 和热身小题比 (mid.m2d rows m/d), 🔍 和原题比 (mid.m2s rows d/s) and 🪜 怎么变成原题 (mid.evo); the 热身小题 of such a
problem then goes 🪜 to the 进阶小题 (mini.evo, lines of the mid code) and has no 和原题比. Ladder ① ② ③ 🧗 ④ 原题 …
Run after patch_kidanim."""
t = open('template.html', encoding='utf-8').read()

def sub(a, b, n=1):
    global t
    assert t.count(a) == n, (t.count(a), a[:90])
    t = t.replace(a, b)

# the level
sub("  mini: {name: '热身小题', icon: '🧩', sub: '第 ② 级：会了它，原题就解决一大半', pad: 'miniPad', key: 'mini.', bridge: '🔗 怎么用到原题'},\n",
    "  mini: {name: '热身小题', icon: '🧩', sub: '第 ② 级：会了它，原题就解决一大半', pad: 'miniPad', key: 'mini.', bridge: '🔗 怎么用到原题'},\n"
    "  mid: {name: '进阶小题', icon: '🧗', sub: '第 ③ 级：再多走一步，就是原题', pad: 'midPad', key: 'mid.', bridge: '🔗 怎么用到原题'},\n")
sub("  mini: {name: 'Warm-up', sub: 'Step ②: once you can do it, the original problem is half solved'},\n",
    "  mini: {name: 'Warm-up', sub: 'Step ②: once you can do it, the original problem is half solved'},\n"
    "  mid: {name: 'Step-up', sub: 'Step ③: one more step and it is the original problem'},\n")
sub("(lv === 'baby' ? p.baby : lv === 'mini' ? p.mini : (p.vary || [])[+lv.slice(1)])", "(lv === 'baby' ? p.baby : lv === 'mini' ? p.mini : lv === 'mid' ? p.mid : (p.vary || [])[+lv.slice(1)])")
sub("bi(p.baby || L.vary ? L.sub : '会了它，原题就解决一大半', m.en && EN_LV[lv].sub)",
    "bi(lv === 'mini' && p.mid ? '第 ② 级：会了它，进阶小题就不难' : p.baby || L.vary ? L.sub : '会了它，原题就解决一大半', m.en && (lv === 'mini' && p.mid ? 'Step ②: once you can do it, the step-up is easy' : EN_LV[lv].sub))")
sub("'<p class=\"mini-bridge\"><span>' + L.bridge + '</span>'", "'<p class=\"mini-bridge\"><span>' + (lv === 'mini' && p.mid ? '🔗 怎么用到进阶小题' : L.bridge) + '</span>'")
# the card's buttons and panels
sub("      (lv === 'mini' && m.m2s && evoSol(p) ? ",
    "      (lv === 'mid' && m.m2d && p.mini ? '<button type=\"button\" class=\"mini-b\" data-mini=\"m2d\" aria-expanded=\"false\" title=\"和热身小题的答案一行一行对着看：哪里一样、哪里改了、哪里是新加的\">🔍 和热身小题比</button>' : '') +\n"
    "      (lv === 'mid' && m.m2s && evoSol(p) ? '<button type=\"button\" class=\"mini-b\" data-mini=\"d2s\" aria-expanded=\"false\" title=\"和原题的解法一行一行对着看：哪里一样、哪里改了、哪里是新加的\">🔍 和原题比</button>' : '') +\n"
    "      (lv === 'mini' && m.m2s && !p.mid && evoSol(p) ? ")
sub("(m.evo && evoSol(p) ? '<button type=\"button\" class=\"mini-b\" data-mini=\"evo\" aria-expanded=\"false\" title=\"热身小题的答案，一步一步怎么长成原题的解法\">🪜 怎么变成原题</button>' : '')",
    "(m.evo && (lv === 'mini' || lv === 'mid') && evoFrom(p, lv).target ? '<button type=\"button\" class=\"mini-b\" data-mini=\"evo\" aria-expanded=\"false\" title=\"' + L.name + '的答案，一步一步怎么长成' + evoFrom(p, lv).toName + '\">🪜 怎么变成' + evoFrom(p, lv).toName + '</button>' : '')")
sub("(lv === 'mini' ? b2mHTML(p, 'b2m') + b2mHTML(p, 'm2s') + evoHTML(p) : lv === 'baby' ?",
    "(lv === 'mini' ? b2mHTML(p, 'b2m') + (p.mid ? '' : b2mHTML(p, 'm2s')) + evoHTML(p, 'mini') : lv === 'mid' ? b2mHTML(p, 'm2d') + b2mHTML(p, 'd2s') + evoHTML(p, 'mid') : lv === 'baby' ?")
# 🔍 comparisons: 热身小题 → 进阶小题, 进阶小题 → 原题
sub("        data: p => p.mini && p.mini.m2s, aSol: p => p.mini && {c: p.mini.code, l: 'py'}, bSol: p => evoSol(p)}\n};",
    "        data: p => p.mini && p.mini.m2s, aSol: p => p.mini && {c: p.mini.code, l: 'py'}, bSol: p => evoSol(p)},\n"
    "  m2d: {a: 'm', b: 'd', aName: '热身小题', bName: '进阶小题', aHead: '🧩 热身小题的答案', bHead: '🧗 进阶小题的答案', btn: '🔍 和热身小题比',\n"
    "        data: p => p.mid && p.mini && p.mid.m2d, aSol: p => p.mini && {c: p.mini.code, l: 'py'}, bSol: p => p.mid && {c: p.mid.code, l: 'py'}},\n"
    "  d2s: {a: 'd', b: 's', aName: '进阶小题', bName: '原题', aHead: '🧗 进阶小题的答案', bHead: '📘 原题的解法', btn: '🔍 和原题比',\n"
    "        data: p => p.mid && p.mid.m2s, aSol: p => p.mid && {c: p.mid.code, l: 'py'}, bSol: p => evoSol(p)}\n};")
sub("function b2mSteps(p){\n  const e = p.mini && p.mini.evo, own = {};\n  if (!e) return own;\n  (e.base || []).forEach(n => { own[n] = {k: 0, t: '起点：热身小题已经会的'}; });",
    "function b2mSteps(p, lv){\n  const c = lv === 'mid' ? p.mid : p.mini, e = c && c.evo, own = {};\n  if (!e) return own;\n  (e.base || []).forEach(n => { own[n] = {k: 0, t: '起点：' + (lv === 'mid' ? '进阶小题' : '热身小题') + '已经会的'}; });")
sub("m2s = C === CMP.m2s, own = m2s ? b2mSteps(p) : {};", "m2s = C.b === 's', own = m2s ? b2mSteps(p, C === CMP.d2s ? 'mid' : 'mini') : {};")
sub("'<div class=\"mini-b2m\" data-cmp=\"' + (m2s ? 'm2s' : 'b2m') + '\" hidden>'", "'<div class=\"mini-b2m\" data-cmp=\"' + (kind || 'b2m') + '\" hidden>'")
sub("(m2s && p.mini.evo ? '标签后面的小圆圈，是这一行在「🪜 怎么变成原题」里属于哪一步（<span class=\"evo-b b0 b2m-st\">起</span>是热身小题本来就会的）。' : '')",
    "(m2s && (C === CMP.d2s ? p.mid : p.mini).evo ? '标签后面的小圆圈，是这一行在「🪜 怎么变成原题」里属于哪一步（<span class=\"evo-b b0 b2m-st\">起</span>是' + C.aName + '本来就会的）。' : '')")
sub("e.target.closest('.mini-b[data-mini=\"b2m\"], .mini-b[data-mini=\"m2s\"]')", "e.target.closest('.mini-b[data-mini=\"b2m\"], .mini-b[data-mini=\"m2s\"], .mini-b[data-mini=\"m2d\"], .mini-b[data-mini=\"d2s\"]')")
# 🪜 steps: from the 热身小题 to the 进阶小题 (when there is one) or to 原题, and from the 进阶小题 to 原题
sub("function evoHTML(p){\n  const m = p.mini, e = m && m.evo, s = e && evoSol(p);",
    """/** whose 🪜 steps (the card), where they lead (the code they build: the 进阶小题's, or the solution's) and the two names */
function evoFrom(p, lv){
  const card = lv === 'mid' ? p.mid : p.mini, toMid = lv === 'mini' && !!p.mid;
  return {card, toMid, fromName: lv === 'mid' ? '进阶小题' : '热身小题', toName: toMid ? '进阶小题' : '原题',
    target: toMid ? {c: p.mid.code, l: 'py', ex: p.mid.ex || []} : evoSol(p)};
}
function evoHTML(p, lv){
  lv = lv || 'mini';
  const F = evoFrom(p, lv), m = F.card, e = m && m.evo, s = e && F.target;""")
sub("  return '<div class=\"mini-evo\" hidden>' +\n    '<div class=\"evo-h\"><h4>🪜 从热身小题一步一步变成原题</h4><span class=\"evo-sub\">讲的是下面「我的解法」里 ' + esc(evoSolName(p, s)) + ' 那一份</span>' +",
    "  return '<div class=\"mini-evo\" data-lv=\"' + lv + '\" hidden>' +\n    '<div class=\"evo-h\"><h4>🪜 从' + F.fromName + '一步一步变成' + F.toName + '</h4><span class=\"evo-sub\">' + (F.toMid ? '讲的是下面的「🧗 进阶小题」' : '讲的是下面「我的解法」里 ' + esc(evoSolName(p, s)) + ' 那一份') + '</span>' +")
sub("<b class=\"evo-title\">起点：热身小题已经会的</b>' + evoSay('start', '朗读起点')", "<b class=\"evo-title\">起点：' + F.fromName + '已经会的</b>' + evoSay('start', '朗读起点')")
sub("'<p class=\"evo-p\"><span class=\"evo-t\" data-e=\"w' + k + '\"><b class=\"evo-l\">原题多了什么：</b>'", "'<p class=\"evo-p\"><span class=\"evo-t\" data-e=\"w' + k + '\"><b class=\"evo-l\">' + F.toName + '多了什么：</b>'")
sub("<b class=\"evo-title\">终点：合起来就是原题</b>", "<b class=\"evo-title\">终点：合起来就是' + F.toName + '</b>")
sub("'<div class=\"evo-full-h\">完整的原题解法：每一行前面的小圆圈，是它从哪一步长出来的（「起」是热身小题本来就会的）</div>'",
    "'<div class=\"evo-full-h\">完整的' + (F.toMid ? '进阶小题答案' : '原题解法') + '：每一行前面的小圆圈，是它从哪一步长出来的（「起」是' + F.fromName + '本来就会的）</div>'")
sub("  const p = curP(), e = p && p.mini && p.mini.evo, box = btn.closest('.mini-evo');\n  if (!e || !box) return [];",
    "  const p = curP(), box = btn.closest('.mini-evo'), F = p && box && evoFrom(p, box.dataset.lv || 'mini'), e = F && F.card && F.card.evo;\n  if (!e || !box) return [];")
sub("{el: el('w' + k), text: '原题多了什么：' + e.steps[k].why, sweep: true}", "{el: el('w' + k), text: F.toName + '多了什么：' + e.steps[k].why, sweep: true}")
sub("    const n = +k.slice(1), s = evoSol(p), x = s && s.ex && s.ex[n - 1];", "    const n = +k.slice(1), s = F.target, x = s && s.ex && s.ex[n - 1];")
sub("  b.textContent = part.hidden ? '🪜 怎么变成原题' : '🙈 收起演变';", "  b.textContent = part.hidden ? '🪜 怎么变成' + evoFrom(curP(), miniLvOf(b)).toName : '🙈 收起演变';")
# where it sits: after the 热身小题, in the ladder and in the section chips
sub("    (m => m ? hideBar('mini', '已隐藏（整张卡片）') + m : '')(miniHTML(p)) +\n", "    (m => m ? hideBar('mini', '已隐藏（整张卡片）') + m : '')(miniHTML(p)) +\n    miniHTML(p, 'mid') +\n")
sub("'<button type=\"button\" class=\"ms\" data-go=\"mini\" title=\"跳到 🧩 热身小题\">② 🧩 热身小题</button>' : '<span class=\"ms\">② 🧩 热身小题</span>') +",
    "'<button type=\"button\" class=\"ms\" data-go=\"mini\" title=\"跳到 🧩 热身小题\">② 🧩 热身小题</button>' : '<span class=\"ms\">② 🧩 热身小题</span>') +\n"
    "    (p && p.mid ? '<span class=\"ms-arr\" aria-hidden=\"true\">→</span><button type=\"button\" class=\"ms\" data-go=\"mid\" title=\"跳到 🧗 进阶小题\">③ 🧗 进阶小题</button>' : '') +")
sub("\">③ 原题</button>'", "\">' + (p && p.mid ? '④' : '③') + ' 原题</button>'")
sub("\">④ 🏢 大厂面试追问</button>'", "\">' + (p && p.mid ? '⑤' : '④') + ' 🏢 大厂面试追问</button>'")
sub("(p.vary.length > 2 ? '⑤' : '④') + ' 🔀 两道变形题", "(p.vary.length > 2 ? (p.mid ? '⑥' : '⑤') : (p.mid ? '⑤' : '④')) + ' 🔀 两道变形题")
sub("k === 'mini' ? $('#detail .mini.lv-mini')\n", "k === 'mini' ? $('#detail .mini.lv-mini') : k === 'mid' ? $('#detail .mini.lv-mid')\n")
sub("['热身', '#detail .hb-mini'], ", "['热身', '#detail .hb-mini'], ['进阶', '#detail .mini.lv-mid'], ")
sub("const NCZ_P = ['vary', 'mini', 'ti', 'baby', 'sum', 'exo'],", "const NCZ_P = ['vary', 'mini', 'ti', 'baby', 'sum', 'exo', 'mid'],")
open('template.html', 'w', encoding='utf-8').write(t)
print('patched 🧗 进阶小题')
