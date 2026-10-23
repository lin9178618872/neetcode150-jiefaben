"""🔊 点一下朗读: a speaker button on 整体思路, on every line's 解析, and on the 「题目在说什么」 card.
Same Mandarin voice and speed as 播放讲解. Run after patch_tiyi.py."""
t = open('template.html', encoding='utf-8').read()

def sub(a, b):
    global t
    assert t.count(a) == 1, a[:80]
    t = t.replace(a, b)

sub("function plainText(s){ return String(s).replace(/`/g, ''); }\n", r"""function plainText(s){ return String(s).replace(/`/g, ''); }
/* ---------- 🔊 点一下朗读：整体思路、每一行的解析、题目在说什么 ---------- */
const SAY = {btn: null, gen: 0, timers: [], el: null};
function sayBtn(kind, label, line){
  if (!speechOK()) return '';
  return '<button type="button" class="say' + (kind === 'line' ? ' say-ln' : '') + '" data-say="' + kind + '"' + (line ? ' data-line="' + line + '"' : '') +
    ' aria-pressed="false" aria-label="' + esc(label) + '" title="' + esc(label) + '，再点一下停止">' + (kind === 'line' ? '🔊' : '🔊 朗读') + '</button>';
}
/** what the voice should say: no backticks, and the comparison signs as words */
function speakable(s){
  return plainText(s).replace(/\s*!=\s*/g, ' 不等于 ').replace(/\s*==\s*/g, ' 等于 ').replace(/\s*<=\s*/g, ' 小于等于 ')
    .replace(/\s*>=\s*/g, ' 大于等于 ').replace(/\s*(->|→)\s*/g, ' 到 ');
}
/** Chrome stops one utterance after about 15 seconds, so long text is read sentence by sentence */
function sayChunks(text){
  const out = [];
  let cur = '';
  (text.match(/[^。！？；!?;]+[。！？；!?;]*/g) || [text]).forEach(seg => {
    if (cur && (cur + seg).length > 110) { out.push(cur); cur = ''; }
    cur += seg;
    while (cur.length > 150) {
      const cut = Math.max(cur.lastIndexOf('，', 150), cur.lastIndexOf(',', 150), 60);
      out.push(cur.slice(0, cut + 1)); cur = cur.slice(cut + 1);
    }
  });
  if (cur.trim()) out.push(cur);
  return out;
}
function sayParts(btn){
  const p = curP(), kind = btn.dataset.say;
  if (!p) return [];
  if (kind === 'ti') {
    const c = p.ti, box = btn.closest('.tiyi');
    if (!c || !box) return [];
    const el = k => box.querySelector('[data-k="' + k + '"]');
    const parts = [{el: el('one'), text: c.one}, {el: el('story'), text: '打个比方：' + c.story},
      {el: el('give'), text: '给你：' + (c.give || []).join('；')}, {el: el('want'), text: '要你交：' + c.want}];
    if (c.ex && c.ex.in) parts.push({el: el('ex'), text: '看个例子。输入：' + c.ex.in + '。输出：' + c.ex.out + '。' + c.ex.why});
    if (c.watch && c.watch.length) parts.push({el: el('watch'), text: '要小心：' + c.watch.join('；')});
    return parts;
  }
  const s = solsFor(p)[S.sol];
  if (kind === 'idea') return s.idea ? [{el: document.querySelector('#codeBody .idea .idea-text'), text: s.idea, sweep: true}] : [];
  const n = +btn.dataset.line, ex = s.ex && s.ex[n - 1];
  return ex ? [{el: document.querySelector('#codeBody .xl-row[data-line="' + n + '"] .ex-text'), text: ex, sweep: true}] : [];
}
function sayLight(el, sweep, ms){
  if (SAY.el && SAY.el !== el) { SAY.el.classList.remove('reading', 'sync', 'say-now'); SAY.el.style.backgroundSize = ''; SAY.el.style.removeProperty('--rd'); SAY.el.style.removeProperty('--rdl'); }
  SAY.el = el;
  if (!el || el.classList.contains('reading') || el.classList.contains('say-now')) return;
  if (!sweep) { el.classList.add('say-now'); return; }
  el.classList.add('reading');
  if (RMOTION.matches) { el.classList.add('sync'); el.style.backgroundSize = '100% 100%'; return; }
  el.style.setProperty('--rd', Math.round(ms) + 'ms'); el.style.setProperty('--rdl', '0ms');
}
function saySync(el, frac){
  if (!el || SAY.el !== el || !el.classList.contains('reading')) return;
  el.classList.add('sync');
  el.style.backgroundSize = Math.round(Math.max(0, Math.min(1, frac)) * 100) + '% 100%';
}
/** quiet: the speech already ended (or 播放讲解 took over), so do not cancel it */
function sayStop(quiet){
  SAY.gen++;
  SAY.timers.forEach(clearTimeout); SAY.timers = [];
  sayLight(null);
  const b = SAY.btn;
  SAY.btn = null;
  if (!b) return;
  b.classList.remove('on'); b.setAttribute('aria-pressed', 'false');
  b.textContent = b.classList.contains('say-ln') ? '🔊' : '🔊 朗读';
  if (!quiet && speechOK()) { try { window.speechSynthesis.cancel(); } catch (e) {} }
}
function sayStart(btn){
  const parts = sayParts(btn).filter(x => x.text && String(x.text).trim());
  if (!parts.length) return;
  if (PLAY.on) stopPlay();
  sayStop();
  if (!speechOK()) { toast('这个浏览器不能朗读'); return; }
  const gen = ++SAY.gen, rate = PLAY.rate || 1, v = zhVoice();
  SAY.btn = btn; btn.classList.add('on'); btn.setAttribute('aria-pressed', 'true');
  btn.textContent = btn.classList.contains('say-ln') ? '⏹' : '⏹ 停止';
  const items = [];
  parts.forEach(pt => {
    const text = speakable(pt.text);
    let off = 0;
    sayChunks(text).forEach(ch => { items.push({pt: pt, ch: ch, off: off, len: text.length}); off += ch.length; });
  });
  let started = false, chars = 0;
  items.forEach((it, k) => {
    chars += it.ch.length;
    const u = new SpeechSynthesisUtterance(it.ch);
    u.lang = 'zh-CN'; u.rate = rate;
    if (v) u.voice = v;
    u.onstart = () => {
      if (gen !== SAY.gen) return;
      started = true;
      sayLight(it.pt.el, it.pt.sweep, it.len * 250 / rate);
    };
    u.onboundary = e => { if (gen === SAY.gen && typeof e.charIndex === 'number') saySync(it.pt.el, (it.off + e.charIndex) / it.len); };
    u.onend = () => {
      if (gen !== SAY.gen) return;
      saySync(it.pt.el, (it.off + it.ch.length) / it.len);
      if (k === items.length - 1) SAY.timers.push(setTimeout(() => { if (gen === SAY.gen) sayStop(true); }, 600));
    };
    u.onerror = e => {
      if (gen !== SAY.gen) return;
      sayStop(true);
      if (e && e.error && !/interrupted|canceled/.test(e.error)) toast('没能读出来（' + e.error + '）');
    };
    try { window.speechSynthesis.speak(u); } catch (e) { sayStop(); toast('这个浏览器不能朗读'); }
  });
  // no sound device, or no voice that speaks Chinese
  SAY.timers.push(setTimeout(() => {
    if (gen !== SAY.gen || started) return;
    sayStop(); toast('没有读出声音：看看音量，或者这台设备没有中文语音');
  }, 2500));
  // some browsers never say that they finished
  SAY.timers.push(setTimeout(() => { if (gen === SAY.gen) sayStop(); }, (chars * 420 + 6000) / rate));
}
if (typeof document !== 'undefined') document.addEventListener('click', e => {
  const b = e.target.closest && e.target.closest('.say');
  if (!b) return;
  e.preventDefault();
  if (SAY.btn === b) sayStop(); else sayStart(b);
});
""")

# the buttons
sub("""'<div class="idea"><div class="idea-h"><span class="tag">整体思路</span>' + (s.cx ? '<span class="cx">' + esc(s.cx) + '</span>' : '') + '</div>""",
    """'<div class="idea"><div class="idea-h"><span class="tag">整体思路</span>' + (s.cx ? '<span class="cx">' + esc(s.cx) + '</span>' : '') + sayBtn('idea', '朗读整体思路') + '</div>""")
sub('''\'<span class="ex-text">\' + fmtEx(s.ex[i] || \'\') + \'</span><button type="button" class="ex-cover"''',
    '''\'<span class="ex-text">\' + fmtEx(s.ex[i] || \'\') + \'</span>\' + (s.ex[i] ? sayBtn(\'line\', \'朗读第 \' + (i + 1) + \' 行的解析\', i + 1) : \'\') + \'<button type="button" class="ex-cover"''')

# stop reading when what it reads is redrawn, and when 播放讲解 starts
sub("function renderDetail(){\n", "function renderDetail(){\n  if (SAY.btn) sayStop();\n")
sub("function renderSol(){\n", "function renderSol(){\n  if (SAY.btn && SAY.btn.closest('#codeBody')) sayStop();\n")
sub("function startPlay(){\n  const p = curP(); if (!p) return;\n", "function startPlay(){\n  const p = curP(); if (!p) return;\n  sayStop();\n")

css = """/* ---------- 🔊 点一下朗读 ---------- */
.say{flex:none;display:inline-flex;align-items:center;gap:4px;height:24px;padding:0 10px;border:1px solid var(--line);border-radius:99px;background:var(--surface);color:var(--muted);font:600 12px/1 var(--sans);white-space:nowrap;cursor:pointer}
.say:hover{border-color:var(--accent);color:var(--accent)}
.say.on,.say-ln.on{border-color:var(--accent);background:var(--accent);color:var(--accent-ink);opacity:1}
.idea-h .say{margin-left:auto}
.say-ln{height:20px;margin-left:6px;padding:0 5px;border-color:transparent;background:transparent;font-size:11px;vertical-align:1px;opacity:.5}
.say-ln:hover{border-color:var(--line);background:var(--surface)}
.xl-row:hover .say-ln,.say-ln:focus-visible{opacity:1}
.xl-row.ex-hidden .say-ln{display:none}
@media (hover:none){.say-ln{opacity:.9}}
.say-now{border-radius:8px;background:color-mix(in srgb,var(--hl) 38%,transparent);box-shadow:0 0 0 5px color-mix(in srgb,var(--hl) 38%,transparent)}
"""
sub("/* ---------- 题目在说什么（小学生版） ---------- */\n", css + "/* ---------- 题目在说什么（小学生版） ---------- */\n")
# the header's 「仅保存在本浏览器」 pill was styled as `.sync` — and the voice marks the text it is reading with the class `sync`
# too (saySync), which made that text small, grey, one long line with a dot in front. The pill's look is for the pill only.
for a in ('.sync{font-size:12px;', '.sync::before{', '.sync[data-s="db"]::before{', '.sync[data-s="saving"]::before{'):
    sub(a, '#' + a[1:])
open('template.html', 'w', encoding='utf-8').write(t)
print('patched 朗读 buttons; template bytes', len(t.encode('utf-8')))
