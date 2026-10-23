/* ---------- 📝 解题总结：代码和逐行解析的下面，一张能复习、能记住的小结 ----------
   Data: p.sum = {sum, steps[], tricks[], cx, traps[], rhyme} (tiyi/summary/<id>.json), written from the solution that has the
   recorded run (for NeetCode: the newest Python one). Hidden while 先遮住代码 still covers the code. */
function sumHTML(p){
  const m = p.sum;
  if (!m) return '';
  const list = (a, tag) => '<' + tag + '>' + (a || []).map(x => '<li>' + fmtEx(x) + '</li>').join('') + '</' + tag + '>';
  const sec = (k, lbl, html) => '<div class="sum-sec" data-k="' + k + '"><span class="sum-lbl">' + lbl + '</span>' + html + '</div>';
  const many = p.src === 'nc' && p.sols.length > 1;
  return '<section class="sum-box" aria-label="解题总结">' +
    '<div class="sum-h"><h3>📝 解题总结</h3>' + (many ? '<span class="sum-note">按「最新」那份 Python 解法总结</span>' : '') +
      sayBtn('sum', '朗读解题总结') + '</div>' +
    '<p class="sum-one" data-k="sum">' + fmtEx(m.sum) + '</p>' +
    '<div class="sum-grid">' +
      sec('steps', '👣 步骤', list(m.steps, 'ol')) +
      sec('tricks', '🧰 用到的技巧', list(m.tricks, 'ul')) +
      sec('cx', '⏱️ 复杂度', '<p>' + fmtEx(m.cx) + '</p>') +
      (m.traps && m.traps.length ? sec('traps', '⚠️ 易错点', list(m.traps, 'ul')) : '') +
    '</div>' +
    '<p class="sum-rhyme" data-k="rhyme"><span>🎵 口诀</span>' + fmtEx(m.rhyme) + '</p>' +
  '</section>';
}
/** what 🔊 reads for the summary, part by part, each part lighting up while it is read */
function sumParts(btn){
  const p = curP(), m = p && p.sum, box = btn.closest('.sum-box');
  if (!m || !box) return [];
  const el = k => box.querySelector('[data-k="' + k + '"]');
  const parts = [{el: el('sum'), text: '解题总结。' + m.sum}, {el: el('steps'), text: '步骤：' + (m.steps || []).map((x, i) => '第' + (i + 1) + '步，' + x).join('；')},
    {el: el('tricks'), text: '用到的技巧：' + (m.tricks || []).join('；')}, {el: el('cx'), text: '复杂度：' + m.cx}];
  if (m.traps && m.traps.length) parts.push({el: el('traps'), text: '易错点：' + m.traps.join('；')});
  parts.push({el: el('rhyme'), text: '口诀：' + m.rhyme});
  return parts;
}
