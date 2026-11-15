"""v185 小题卡片看答案模式 (the user, with a screenshot of a 🍼 card's answer box + 「做题」 buttons: 「你把我每道题目先把这个隐藏起来，
然后每次都默认显示看答案和解析」). On every card (🍼 / 🍼 2 / 🌉 / 🧩 / 🧗 / 🔀 / 🏢 …, everything miniHTML draws):
  - the ✏️ answer box (textarea + 「▶ 运行我的代码」 + its output + the little note) is hidden by default; a 「✏️ 自己写」 button in the
    做题 row opens it on that one card;
  - 「👀 看答案和解析」 starts open (the button reads 「🙈 收起答案」).
Both are two rows of the 👁 显示设置 panel (ls 'cardMode' {pad, ans}; 恢复原来的样子 = these new defaults, 全部显示 = box shown too).
Runs after patch_secvis, before patch_fontsize."""
t = open('template.html', encoding='utf-8').read()

def sub(a, b, n=1):
    global t
    assert t.count(a) == n, (t.count(a), a[:90])
    t = t.replace(a, b)

CSS = """/* ---------- v185 小题卡片：答题框默认收起、答案默认展开 ---------- */
html.rm-nopad .mini:not(.pad-on) :is(.mini-pad,.mini-run-b,.mini-run-out,.mini-note){display:none!important}
html:not(.rm-nopad) .mini-pad-b{display:none}
.sv-tip2{margin-top:12px}
"""
sub('/* ---------- 入门基础 ---------- */\n.bs{display:none;', CSS + '/* ---------- 入门基础 ---------- */\n.bs{display:none;')

JS = r"""/* ---------- v185 小题卡片 (patch_readmode.py): ✏️ 答题框 hidden by default, 👀 答案和解析 open by default ---------- */
function rmGet(){ if (!rmGet.v) rmGet.v = Object.assign({pad: 'hide', ans: 'show'}, ls.get('cardMode', {}) || {}); return rmGet.v; }
function rmPadHid(){ return rmGet().pad !== 'show'; }
function rmAnsOpen(){ return rmGet().ans !== 'hide'; }
function rmAnsBtn(){ const o = rmAnsOpen(); return '<button type="button" class="mini-b" data-mini="ans" aria-expanded="' + o + '">' + (o ? '🙈 收起答案' : '👀 看答案和解析') + '</button>'; }
function rmApply(){ document.documentElement.classList.toggle('rm-nopad', rmPadHid()); }
function rmSet(k, v){
  rmGet()[k] = v; ls.set('cardMode', rmGet());
  if (k === 'ans') document.querySelectorAll('.mini').forEach(sec => {
    const a = sec.querySelector('.mini-ans'), b = sec.querySelector('.mini-b[data-mini="ans"]');
    if (!a || !b) return;
    a.hidden = v === 'hide'; b.setAttribute('aria-expanded', String(!a.hidden)); b.textContent = a.hidden ? '👀 看答案和解析' : '🙈 收起答案';
  });
  if (k === 'pad') document.querySelectorAll('.mini.pad-on').forEach(sec => { sec.classList.remove('pad-on'); const b = sec.querySelector('.mini-pad-b'); if (b) { b.textContent = '✏️ 自己写'; b.setAttribute('aria-expanded', 'false'); } });
  rmApply();
}
function rmPanelHTML(){
  const row = (k, name, h) => '<li class="sv-row' + (h ? ' off' : '') + '"><span class="sv-name">' + name + '</span><span class="sv-seg" role="group" aria-label="' + name + '">' +
    '<button type="button" data-k="' + k + '" data-v="show" aria-pressed="' + String(!h) + '">显示</button>' +
    '<button type="button" data-k="' + k + '" data-v="hide" aria-pressed="' + String(h) + '">隐藏</button></span></li>';
  return '<p class="sv-tip sv-tip2">小题卡片里（🍼 宝宝题、🌉 过渡题、🧩 热身小题、🔀 一题多变……每一张都照这样）：</p><ul class="sv-list">' +
    row('pad', '✏️ 答题框（写代码的框和「▶ 运行我的代码」；隐藏时每张卡有「✏️ 自己写」按钮）', rmPadHid()) +
    row('ans', '👀 答案和解析（一打开就显示）', !rmAnsOpen()) + '</ul>';
}
if (typeof document !== 'undefined') {
  rmApply();
  document.addEventListener('click', e => {
    const b = e.target.closest && e.target.closest('.mini-pad-b');
    if (!b) return;
    const sec = b.closest('.mini'), on = !sec.classList.contains('pad-on');
    sec.classList.toggle('pad-on', on);
    b.textContent = on ? '✏️ 收起答题框' : '✏️ 自己写'; b.setAttribute('aria-expanded', String(on));
    const pad = on && sec.querySelector('.mini-pad');
    if (pad) { pad.focus({preventScroll: true}); pad.scrollIntoView({block: 'nearest'}); }
  });
}
"""
sub("function svPanelHTML(){", JS + "function svPanelHTML(){")
sub("（🌱 新手模式开着时，一题多变、接着刷、快捷键本来就先藏起来。）</p><ul class=\"sv-list\">' + rows + '</ul>';",
    "（🌱 新手模式开着时，一题多变、接着刷、快捷键本来就先藏起来。）</p><ul class=\"sv-list\">' + rows + '</ul>' + rmPanelHTML();")
sub("function svSet(k, v){\n", "function svSet(k, v){\n  if (k === 'pad' || k === 'ans') { rmSet(k, v); return; }\n")
sub("if (t.closest('#svAll')) {", "if (t.closest('#svAll')) { rmSet('pad', 'show'); rmSet('ans', 'show');")
sub("if (t.closest('#svReset')) {", "if (t.closest('#svReset')) { rmSet('pad', 'hide'); rmSet('ans', 'show');")

# the card itself
sub('<button type="button" class="mini-b" data-mini="ans" aria-expanded="false">👀 看答案和解析</button>', "' + rmAnsBtn() + '")
sub("'<div class=\"mini-ans\" hidden>'", "'<div class=\"mini-ans\"' + (rmAnsOpen() ? '' : ' hidden') + '>'")
sub("'<div class=\"mini-btns\">' + btnGroup('做题', '<button type=\"button\" class=\"mini-run-b\"",
    "'<div class=\"mini-btns\">' + btnGroup('做题', '<button type=\"button\" class=\"mini-b mini-pad-b\" aria-expanded=\"false\" title=\"打开答题框，自己写一遍再按「▶ 运行我的代码」\">✏️ 自己写</button><button type=\"button\" class=\"mini-run-b\"")
sub("做完点「👀 看答案和解析」，看它在原题里是哪一句</p>'", "' + (rmAnsOpen() ? '下面的答案里写着它在原题里是哪一句' : '做完点「👀 看答案和解析」，看它在原题里是哪一句') + '</p>'")
open('template.html', 'w', encoding='utf-8').write(t)
print('patch_readmode: ✏️ 答题框默认收起 · 👀 答案默认展开')
