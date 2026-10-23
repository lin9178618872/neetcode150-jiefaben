# One-off patch: "遮住解析" — cover each line's explanation, reveal one by one (flashcard style)
t = File.read("template.html", encoding: "utf-8")
def rep!(t, a, b)
  raise "not found: #{a[0, 80]}" unless t.include?(a)
  t.sub!(a) { b }
end

# CSS
rep!(t, ".xl-gap{height:10px}", <<~'CSS'.chomp)
.xl-gap{height:10px}
.ex-cover{display:none;border:1px dashed var(--line);background:var(--surface-2);color:var(--faint);font:500 12px/1.5 var(--sans);border-radius:6px;padding:2px 10px;cursor:pointer;text-align:left}
.ex-cover:hover{color:var(--accent);border-color:var(--accent);background:var(--accent-soft)}
.xl-row.ex-hidden .ex-text{display:none}
.xl-row.ex-hidden .ex-cover{display:inline-block}
.xl-row.ex-flash .ex-text{animation:exIn .35s ease}
@keyframes exIn{from{background:var(--accent-soft)}to{background:transparent}}
CSS

# state
rep!(t, "S.explain = ls.get('explain', true) !== false;",
        "S.explain = ls.get('explain', true) !== false;\nS.hideEx = ls.get('hideEx', false) === true;\nS.exShown = new Set();")

# each explained row: text + cover
rep!(t, %q{h += '<div class="xl-row' + (ASK.line === i + 1 ? ' asking' : '') + '" data-line="' + (i + 1) + '"><span class="xl-n">' + (i + 1) + '</span><pre class="xl-code"><code>' + hlLine(ln, s.l) + '</code></pre><div class="xl-ex">' + fmtEx(s.ex[i] || '') +},
        %q{h += '<div class="xl-row' + (ASK.line === i + 1 ? ' asking' : '') + (S.hideEx && !S.exShown.has(i + 1) ? ' ex-hidden' : '') + '" data-line="' + (i + 1) + '"><span class="xl-n">' + (i + 1) + '</span><pre class="xl-code"><code>' + hlLine(ln, s.l) + '</code></pre><div class="xl-ex"><span class="ex-text">' + fmtEx(s.ex[i] || '') + '</span><button type="button" class="ex-cover" data-line="' + (i + 1) + '">点击查看这一行的解析</button>' +})

# controls in the solution meta bar
rep!(t, %q{    (hasEx ? '<button type="button" id="exBtn" aria-pressed="' + S.explain + '">' + (S.explain ? '收起逐行解释' : '显示逐行解释') + '</button>' : '') +},
        %q{    (hasEx && S.explain ? '<button type="button" id="hideExBtn" aria-pressed="' + S.hideEx + '">' + (S.hideEx ? '遮住解析：开' : '遮住解析：关') + '</button>' +
      (S.hideEx ? '<button type="button" id="nextExBtn"></button><button type="button" id="allExBtn">全部揭开</button>' : '') : '') +
    (hasEx ? '<button type="button" id="exBtn" aria-pressed="' + S.explain + '">' + (S.explain ? '收起逐行解释' : '显示逐行解释') + '</button>' : '') +})
rep!(t, "  if (hasEx) $('#exBtn').onclick = toggleExplain;\n}",
        "  if (hasEx) $('#exBtn').onclick = toggleExplain;\n" \
        "  const hb = $('#hideExBtn');\n" \
        "  if (hb) hb.onclick = () => { S.hideEx = !S.hideEx; ls.set('hideEx', S.hideEx); S.exShown = new Set(); renderSol(); };\n" \
        "  const nb = $('#nextExBtn'); if (nb) nb.onclick = revealNextEx;\n" \
        "  const ab = $('#allExBtn'); if (ab) ab.onclick = revealAllEx;\n" \
        "  updateExControls();\n" \
        "}\n" \
        "function revealEx(n, flash){\n" \
        "  S.exShown.add(n);\n" \
        "  const row = document.querySelector('#codeBody .xl-row[data-line=\"' + n + '\"]');\n" \
        "  if (row) { row.classList.remove('ex-hidden'); if (flash) { row.classList.remove('ex-flash'); void row.offsetWidth; row.classList.add('ex-flash'); } }\n" \
        "  updateExControls();\n" \
        "}\n" \
        "function revealNextEx(){\n" \
        "  const row = document.querySelector('#codeBody .xl-row.ex-hidden');\n" \
        "  if (!row) return false;\n" \
        "  revealEx(+row.dataset.line, true);\n" \
        "  row.scrollIntoView({block: 'nearest', behavior: 'smooth'});\n" \
        "  return true;\n" \
        "}\n" \
        "function revealAllEx(){\n" \
        "  document.querySelectorAll('#codeBody .xl-row.ex-hidden').forEach(r => { S.exShown.add(+r.dataset.line); r.classList.remove('ex-hidden'); });\n" \
        "  updateExControls();\n" \
        "}\n" \
        "function updateExControls(){\n" \
        "  const nb = $('#nextExBtn'), ab = $('#allExBtn'); if (!nb) return;\n" \
        "  const left = document.querySelectorAll('#codeBody .xl-row.ex-hidden').length;\n" \
        "  nb.textContent = '揭开下一行（还剩 ' + left + '）';\n" \
        "  nb.hidden = ab.hidden = left === 0;\n" \
        "}")

# click a cover to reveal that line
rep!(t, "  $('#codeBody').onclick = e => { const b = e.target.closest('.xl-ask'); if (b) attachLine(+b.dataset.line); };",
        "  $('#codeBody').onclick = e => {\n" \
        "    const c = e.target.closest('.ex-cover'); if (c) { revealEx(+c.dataset.line, true); return; }\n" \
        "    const b = e.target.closest('.xl-ask'); if (b) attachLine(+b.dataset.line);\n" \
        "  };")

# a new solution or problem starts covered again
rep!(t, "S.sol = +t.dataset.i; ASK.line = null; renderSol();", "S.sol = +t.dataset.i; ASK.line = null; S.exShown = new Set(); renderSol();")
rep!(t, "if (id !== S.cur) { S.cur = id; S.sol = 0; S.revealed = false;", "if (id !== S.cur) { S.cur = id; S.sol = 0; S.revealed = false; S.exShown = new Set();")

# keyboard: Space shows the code first, then the next hidden explanation; N does the latter directly
rep!(t, "  else if (k === ' ') { if (S.cur) { reveal(); e.preventDefault(); } }",
        "  else if (k === ' ') {\n" \
        "    if (S.cur) {\n" \
        "      const cw = $('#codeWrap');\n" \
        "      if (cw && cw.classList.contains('veiled')) reveal(); else if (S.hideEx) revealNextEx();\n" \
        "      e.preventDefault();\n" \
        "    }\n" \
        "  }\n" \
        "  else if ((k === 'n' || k === 'N') && detailShown && S.hideEx) revealNextEx();")
rep!(t, "<span><kbd>E</kbd> 逐行解释</span>", "<span><kbd>E</kbd> 逐行解释</span><span><kbd>N</kbd> 揭开下一行解析</span>")

File.write("template.html", t)
puts "patched"
