/* ---------- 🧩 热身小题：把原题最关键的那一招拿出来，变成一道小题；会了它，原题就解决一大半 ----------
   Data: p.mini = {title, ask, fn, args, tests:[{in, out}], hint, code, bridge} (tiyi/mini/<id>.json; every reference
   answer was run on its tests). What the reader writes stays in this browser (ls 'mini.<id>'). */
function pyRepr(v){
  if (v === null || v === undefined) return 'None';
  if (v === true) return 'True';
  if (v === false) return 'False';
  if (typeof v === 'number') return String(v);
  if (typeof v === 'string') return JSON.stringify(v);
  if (Array.isArray(v)) return '[' + v.map(pyRepr).join(', ') + ']';
  if (typeof v === 'object') return '{' + Object.keys(v).map(k => JSON.stringify(k) + ': ' + pyRepr(v[k])).join(', ') + '}';
  return String(v);
}
function miniCall(m, t){ return m.fn + '(' + (t.in || []).map(pyRepr).join(', ') + ')'; }
function miniHTML(p){
  const m = p.mini;
  if (!m) return '';
  let saved = null;
  saved = ls.get('mini.' + p.id, null);
  const stub = 'def ' + m.fn + '(' + (m.args || []).join(', ') + '):\n    ';
  const ex = (m.tests || []).slice(0, 2).map((t, i) => '<div class="mini-ex"><span class="k">' + (i ? '再一个' : '例子') + '</span><code>' + esc(miniCall(m, t)) +
    '</code><span class="arr">→</span><code>' + esc(pyRepr(t.out)) + '</code></div>').join('');
  return '<section class="mini" aria-label="热身小题">' +
    '<div class="mini-h"><h3>🧩 热身小题：' + esc(m.title) + '</h3><span class="mini-sub">会了它，原题就解决一大半</span>' + sayBtn('mini', '朗读热身小题') + '</div>' +
    '<p class="mini-ask" data-k="ask">' + fmtEx(m.ask) + '</p>' + ex +
    '<textarea class="mini-pad" id="miniPad" rows="4" spellcheck="false" autocapitalize="off" autocomplete="off" aria-label="在这里写你的答案">' + esc(saved != null ? saved : stub) + '</textarea>' +
    '<div class="mini-btns"><button type="button" class="mini-b" data-mini="hint" aria-expanded="false">💡 提示</button>' +
      '<button type="button" class="mini-b" data-mini="ans" aria-expanded="false">👀 看答案</button>' +
      '<span class="mini-note">先自己写写看；写的东西只存在这个浏览器里</span></div>' +
    '<p class="mini-hint" hidden>💡 ' + fmtEx(m.hint) + '</p>' +
    '<div class="mini-ans" hidden><pre><code>' + highlight({c: m.code, l: 'py'}) + '</code></pre>' +
      '<p class="mini-bridge"><span>🔗 怎么用到原题</span>' + fmtEx(m.bridge) + '</p></div>' +
  '</section>';
}
function miniParts(btn){
  const p = curP(), m = p && p.mini, box = btn.closest('.mini');
  if (!m || !box) return [];
  const t = (m.tests || [])[0];
  return [{el: box.querySelector('[data-k="ask"]'), text: '热身小题：' + m.title + '。' + m.ask + (t ? ' 例子：' + miniCall(m, t) + ' 交出 ' + pyRepr(t.out) : '')}];
}
if (typeof document !== 'undefined') {
  document.addEventListener('click', e => {
    const b = e.target.closest && e.target.closest('.mini-b');
    if (!b) return;
    const box = b.closest('.mini'), part = box.querySelector(b.dataset.mini === 'hint' ? '.mini-hint' : '.mini-ans');
    part.hidden = !part.hidden;
    b.setAttribute('aria-expanded', String(!part.hidden));
    if (b.dataset.mini === 'ans') b.textContent = part.hidden ? '👀 看答案' : '🙈 收起答案';
  });
  let miniT = null;
  document.addEventListener('input', e => {
    if (e.target.id !== 'miniPad') return;
    const id = S.cur, v = e.target.value;
    clearTimeout(miniT);
    miniT = setTimeout(() => ls.set('mini.' + id, v), 400);
  });
  // Tab writes four spaces in the answer box (Esc leaves the box, as everywhere on the page)
  document.addEventListener('keydown', e => {
    if (e.target.id !== 'miniPad' || e.key !== 'Tab' || e.shiftKey) return;
    e.preventDefault();
    const ta = e.target, a = ta.selectionStart, z = ta.selectionEnd;
    ta.value = ta.value.slice(0, a) + '    ' + ta.value.slice(z);
    ta.selectionStart = ta.selectionEnd = a + 4;
    ta.dispatchEvent(new Event('input', {bubbles: true}));
  });
}
