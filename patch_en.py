"""🌐 English on every created problem card (🍼 宝宝题, 🧩 热身小题, 🔀 变式 1 / 2, 🏢 大厂面试追问): a button in the card's header
shows the problem — title, question, examples' labels, hint, the changed condition, the interviewer's question and how to
answer it — in English, and 🔊 reads it in an English voice (code: vivid_en.js + vivid_en.css, data: m.en from tiyi/en).
Run after patch_b2m.py."""
t = open('template.html', encoding='utf-8').read()

def sub(a, b):
    global t
    assert t.count(a) == 1, (t.count(a), a[:80])
    t = t.replace(a, b)

sub("function buildSteps(s){", open('vivid_en.js', encoding='utf-8').read() + "function buildSteps(s){")
# the card: both languages side by side in the page, one of them hidden
sub("""    '<div class="mini-h"><h3>' + L.icon + ' ' + L.name + '：' + esc(m.title) + '</h3><span class="mini-sub">' + (p.baby || L.vary ? L.sub : '会了它，原题就解决一大半') + '</span>' + sayBtn('mini', '朗读' + L.name) + '</div>' +""",
    """    '<div class="mini-h"><h3>' + L.icon + ' ' + bi(L.name + '：' + esc(m.title), m.en && esc(EN_LV[lv].name + ': ' + m.en.title)) + '</h3><span class="mini-sub">' + bi(p.baby || L.vary ? L.sub : '会了它，原题就解决一大半', m.en && EN_LV[lv].sub) + '</span>' + sayBtn('mini', '朗读' + L.name) + enBtn(m) + '</div>' +""")
sub("""    '<p class="mini-ask" data-k="ask">' + fmtEx(m.ask) + '</p>' + ex +""",
    """    '<p class="mini-ask" data-k="ask">' + bi(fmtEx(m.ask), m.en && fmtEx(m.en.ask)) + '</p>' + ex +""")
sub("""'<div class="mini-ex"><span class="k">' + (i ? '再一个' : '例子') + '</span>""",
    """'<div class="mini-ex"><span class="k">' + bi(i ? '再一个' : '例子', m.en && (i ? 'Another' : 'Example')) + '</span>""")
sub("""    '<p class="mini-hint" hidden>💡 ' + fmtEx(m.hint) + '</p>' +""",
    """    '<p class="mini-hint" hidden>💡 ' + bi(fmtEx(m.hint), m.en && fmtEx(m.en.hint)) + '</p>' +""")
sub("""function varyChgHTML(m){
  return (m.q ? '<p class="vary-q" data-k="q"><span class="k">🗣️ 面试官追问</span>「' + fmtEx(m.q) + '」</p>' : '') +
    '<div class="vary-chg" data-k="chg"><div class="vc-row was"><span class="k">原题</span><span class="t">' + fmtEx(m.was) + '</span></div>' +
    '<div class="vc-row now"><span class="k">改成</span><span class="t">' + fmtEx(m.now) + '</span></div></div>';
}""", """function varyChgHTML(m){
  const e = m.en || {};
  return (m.q ? '<p class="vary-q" data-k="q"><span class="k">' + bi('🗣️ 面试官追问', e.q && '🗣️ The interviewer asks') + '</span>' + bi('「' + fmtEx(m.q) + '」', e.q && '“' + fmtEx(e.q) + '”') + '</p>' : '') +
    '<div class="vary-chg" data-k="chg"><div class="vc-row was"><span class="k">' + bi('原题', e.was && 'Original') + '</span><span class="t">' + bi(fmtEx(m.was), e.was && fmtEx(e.was)) + '</span></div>' +
    '<div class="vc-row now"><span class="k">' + bi('改成', e.now && 'Now') + '</span><span class="t">' + bi(fmtEx(m.now), e.now && fmtEx(e.now)) + '</span></div></div>';
}""")
sub("""function varyTalkHTML(m){
  return m.talk ? '<p class="mini-talk"><span>🎤 面试时这样说</span>' + fmtEx(m.talk) + '</p>' : '';
}""", """function varyTalkHTML(m){
  const e = m.en || {};
  return m.talk ? '<p class="mini-talk"><span>' + bi('🎤 面试时这样说', e.talk && '🎤 What to say in the interview') + '</span>' + bi(fmtEx(m.talk), e.talk && fmtEx(e.talk)) + '</p>' : '';
}""")
# 🔊 reads what is shown: the English with an English voice
sub("""function miniParts(btn){
  const p = curP(), box = btn.closest('.mini'), m = miniOf(p, box);
  if (!m || !box) return [];""", """function miniParts(btn){
  const p = curP(), box = btn.closest('.mini'), m = miniOf(p, box);
  if (!m || !box) return [];
  if (S.qen && m.en) return miniPartsEn(box, m);""")
sub("""  parts.forEach(pt => {
    const text = speakable(pt.text);
    let off = 0;
    sayChunks(text).forEach(ch => { items.push({pt: pt, ch: ch, off: off, len: text.length}); off += ch.length; });
  });""", """  parts.forEach(pt => {
    const en = pt.lang === 'en', text = en ? speakableEn(pt.text) : speakable(pt.text);
    let off = 0;
    (en ? sayChunksEn(text) : sayChunks(text)).forEach(ch => { items.push({pt: pt, ch: ch, off: off, len: text.length}); off += ch.length; });
  });""")
sub("""    const u = new SpeechSynthesisUtterance(it.ch);
    u.lang = 'zh-CN'; u.rate = rate;
    if (v) u.voice = v;
    u.onstart = () => {
      if (gen !== SAY.gen) return;
      started = true;
      sayLight(it.pt.el, it.pt.sweep, it.len * 250 / rate);""", """    const u = new SpeechSynthesisUtterance(it.ch), en = it.pt.lang === 'en', vv = en ? enVoice() : v;
    u.lang = en ? 'en-US' : 'zh-CN'; u.rate = rate;
    if (vv) u.voice = vv;
    u.onstart = () => {
      if (gen !== SAY.gen) return;
      started = true;
      sayLight(it.pt.el, it.pt.sweep, it.len * (en ? 65 : 250) / rate);""")
sub("/* ---------- 右边的解析：荧光笔底色 ---------- */\n", open('vivid_en.css', encoding='utf-8').read() + "/* ---------- 右边的解析：荧光笔底色 ---------- */\n")
open('template.html', 'w', encoding='utf-8').write(t)
print('patched 🌐 English; template bytes', len(t.encode('utf-8')))
