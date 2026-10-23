/* ---------- 📖 热身小题的答案解析：答案的思路 + 每一行右边一句小学生都懂的解析（荧光笔底色，🔊 可以读） ----------
   Data: p.mini.idea, p.mini.ex = [one string per code line, "" for blank lines] (tiyi/mini_ex/<id>.json). */
function miniExHTML(m){
  if (!m.ex || !m.idea) return '<pre><code>' + highlight({c: m.code, l: 'py'}) + '</code></pre>';
  const say = (n, label) => speechOK() ? '<button type="button" class="say' + (n ? ' say-ln' : '') + '" data-say="' + (n ? 'mini-ln' : 'mini-idea') + '"' + (n ? ' data-line="' + n + '"' : '') +
    ' aria-pressed="false" aria-label="' + esc(label) + '" title="' + esc(label) + '，再点一下停止">' + (n ? '🔊' : '🔊 朗读') + '</button>' : '';
  return '<div class="idea mini-idea"><div class="idea-h"><span class="tag">答案的思路</span>' + say(0, '朗读答案的思路') + '</div>' +
      '<p><span class="idea-text">' + fmtEx(m.idea) + '</span></p></div>' +
    '<div class="mini-xl" aria-label="参考答案，每一行右边是它的解析">' + m.code.split('\n').map((ln, i) => {
      const ex = m.ex[i] || '';
      return '<div class="xl-row" data-mline="' + (i + 1) + '"><span class="xl-n">' + (i + 1) + '</span><pre class="xl-code"><code>' + hlLine(ln, 'py') + '</code></pre>' +
        '<div class="xl-ex">' + (ex ? '<span class="ex-text">' + fmtEx(ex) + '</span>' + say(i + 1, '朗读第 ' + (i + 1) + ' 行的解析') : '') + '</div></div>';
    }).join('') + '</div>';
}
/** what 🔊 reads: the idea, or one line's explanation (the highlighter follows the voice) */
function miniExParts(btn){
  const p = curP(), m = p && p.mini, box = btn.closest('.mini');
  if (!m || !m.ex || !box) return [];
  if (btn.dataset.say === 'mini-idea') return [{el: box.querySelector('.mini-idea .idea-text'), text: m.idea, sweep: true}];
  const n = +btn.dataset.line, ex = m.ex[n - 1];
  return ex ? [{el: box.querySelector('.mini-xl .xl-row[data-mline="' + n + '"] .ex-text'), text: ex, sweep: true}] : [];
}
