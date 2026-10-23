"""🍼 宝宝题 above every 热身小题: the same card, drawn for p.baby (code: vivid_baby.js + vivid_baby.css, data: p.baby from
tiyi/baby, p.baby.tr from tiyi/baby_tr). Run after patch_evo.py (before patch_mobile.py)."""
t = open('template.html', encoding='utf-8').read()

def sub(a, b, n=1):
    global t
    assert t.count(a) == n, (t.count(a), a[:80])
    t = t.replace(a, b)

sub("function buildSteps(s){", open('vivid_baby.js', encoding='utf-8').read() + "function buildSteps(s){")
# the card: which one it is, its title, its own answer box, where its 🔗 leads; 🪜 only on the 热身小题
sub("""function miniHTML(p){
  const m = p.mini;
  if (!m) return '';
  let saved = null;
  saved = ls.get('mini.' + p.id, null);""", """function miniHTML(p, lv){
  lv = miniLvOf(lv);
  const m = miniOf(p, lv), L = MINI_LV[lv];
  if (!m) return '';
  let saved = null;
  saved = ls.get(L.key + p.id, null);""")
sub("""  return '<section class="mini" aria-label="热身小题">' +
    '<div class="mini-h"><h3>🧩 热身小题：' + esc(m.title) + '</h3><span class="mini-sub">会了它，原题就解决一大半</span>' + sayBtn('mini', '朗读热身小题') + '</div>' +""",
    """  return '<section class="mini lv-' + lv + '" data-lv="' + lv + '" aria-label="' + L.name + '">' +
    (lv === 'baby' ? miniLadder(p) : '') +
    '<div class="mini-h"><h3>' + L.icon + ' ' + L.name + '：' + esc(m.title) + '</h3><span class="mini-sub">' + (p.baby ? L.sub : '会了它，原题就解决一大半') + '</span>' + sayBtn('mini', '朗读' + L.name) + '</div>' +""")
sub("""'<textarea class="mini-pad" id="miniPad" rows="4\"""", """'<textarea class="mini-pad" id="' + L.pad + '" rows="4\"""")
sub("""      '<p class="mini-bridge"><span>🔗 怎么用到原题</span>' + fmtEx(m.bridge) + '</p></div>' +
    evoHTML(p) +""", """      '<p class="mini-bridge"><span>' + L.bridge + '</span>' + fmtEx(m.bridge) + '</p></div>' +
    (lv === 'mini' ? evoHTML(p) : '') +""")
# 🔊 the card's own words
sub("  const p = curP(), m = p && p.mini, box = btn.closest('.mini');", "  const p = curP(), box = btn.closest('.mini'), m = miniOf(p, box);", 2)
sub("text: '热身小题：' + m.title + '。' + m.ask", "text: MINI_LV[miniLvOf(box)].name + '：' + m.title + '。' + m.ask")
# what you write is kept per card
sub("""  let miniT = null;
  document.addEventListener('input', e => {
    if (e.target.id !== 'miniPad') return;
    const id = S.cur, v = e.target.value;
    clearTimeout(miniT);
    miniT = setTimeout(() => ls.set('mini.' + id, v), 400);
  });""", """  const miniT = {};
  document.addEventListener('input', e => {
    if (e.target.id !== 'miniPad' && e.target.id !== 'babyPad') return;
    const key = MINI_LV[miniLvOf(e.target)].key + S.cur, v = e.target.value;
    clearTimeout(miniT[key]);
    miniT[key] = setTimeout(() => ls.set(key, v), 400);
  });""")
sub("    if (e.target.id !== 'miniPad' || e.key !== 'Tab' || e.shiftKey) return;",
    "    if ((e.target.id !== 'miniPad' && e.target.id !== 'babyPad') || e.key !== 'Tab' || e.shiftKey) return;")
# 🎬 the stage plays the card it was opened on
sub("const MA = {i: 0, playing: false,", "const MA = {lv: 'mini', i: 0, playing: false,")
sub("function maTr(){ const p = curP(); return p && p.mini && p.mini.tr && p.mini.tr.steps && p.mini.tr.steps.length ? p.mini.tr : null; }",
    "function maTr(){ const m = miniOf(curP(), MA.lv); return m && m.tr && m.tr.steps && m.tr.steps.length ? m.tr : null; }")
sub("  const p = curP(), m = p.mini, tr = m.tr, steps = tr.steps,", "  const p = curP(), m = miniOf(p, MA.lv), tr = m.tr, steps = tr.steps,")
sub("const lines = curP().mini.code.split('\\n'), row =", "const lines = miniOf(curP(), MA.lv).code.split('\\n'), row =")
sub("""  const sec = btn && btn.closest('.mini'), host = sec && sec.querySelector('.ma-host'), p = curP(), tr = maTr();
  if (!host || !tr) return;
  maStop();""", """  const sec = btn && btn.closest('.mini'), host = sec && sec.querySelector('.ma-host'), p = curP();
  if (!host || !miniOf(p, sec) || !miniOf(p, sec).tr) return;
  maStop();
  if (open) maCloseOthers(sec);
  MA.lv = miniLvOf(sec);
  const tr = maTr();
  if (!tr) return;""")
sub("  host.innerHTML = maStageHTML(p.mini, tr);", "  host.innerHTML = maStageHTML(miniOf(p, MA.lv), tr);")
# the 宝宝题 comes first: ① 宝宝题 → ② 热身小题 → ③ 原题 (the solutions below)
sub("    '</div>' +\n    miniHTML(p) +\n    '<section class=\"sols\"", "    '</div>' +\n    miniHTML(p, 'baby') +\n    miniHTML(p) +\n    '<section class=\"sols\"")
sub("/* ---------- 右边的解析：荧光笔底色 ---------- */\n", open('vivid_baby.css', encoding='utf-8').read() + "/* ---------- 右边的解析：荧光笔底色 ---------- */\n")
open('template.html', 'w', encoding='utf-8').write(t)
print('patched 宝宝题; template bytes', len(t.encode('utf-8')))
