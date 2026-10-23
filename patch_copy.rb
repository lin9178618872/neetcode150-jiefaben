# One-off patch: reliable copy (clipboard API + execCommand fallback) and a copy-then-open-LeetCode button
t = File.read("template.html", encoding: "utf-8")
def rep!(t, a, b)
  raise "not found: #{a[0, 90]}" unless t.include?(a)
  t.sub!(a) { b }
end

# a copy helper that also works where the clipboard API is blocked (iframes, file://)
rep!(t, "let toastTimer;", <<~'JS'.chomp + "\nlet toastTimer;")
function copySync(txt){
  try {
    const ta = document.createElement('textarea');
    ta.value = txt;
    ta.setAttribute('readonly', '');
    ta.style.cssText = 'position:fixed;top:0;left:0;width:1px;height:1px;opacity:0';
    document.body.appendChild(ta);
    ta.select();
    ta.setSelectionRange(0, txt.length);
    const ok = document.execCommand('copy');
    ta.remove();
    return ok;
  } catch (e) { return false; }
}
function copyCodeText(txt){
  if (copySync(txt)) { if (navigator.clipboard) navigator.clipboard.writeText(txt).catch(() => {}); return true; }
  if (navigator.clipboard) { navigator.clipboard.writeText(txt).catch(() => {}); return true; }
  return false;
}
JS

# the existing copy button uses it
rep!(t, <<~'OLD'.chomp, <<~'NEW'.chomp)
async function copyCode(){
  reveal();
  const s = solsFor(curP())[S.sol];
  try { await navigator.clipboard.writeText(s.c); toast('已复制代码'); }
  catch(e) {
    const r = document.createRange(); r.selectNodeContents($('#code') || $('#codeBody'));
    const sel = getSelection(); sel.removeAllRanges(); sel.addRange(r);
    toast('已选中代码，按 ⌘C / Ctrl+C 复制');
  }
}
OLD
function copyCode(){
  reveal();
  const s = solsFor(curP())[S.sol];
  if (copyCodeText(s.c)) { toast('已复制代码，去 LeetCode 粘贴就能测'); return; }
  const r = document.createRange(); r.selectNodeContents($('#code') || $('#codeBody'));
  const sel = getSelection(); sel.removeAllRanges(); sel.addRange(r);
  toast('已选中代码，按 ⌘C / Ctrl+C 复制');
}
function copyAndOpen(){
  const p = curP(), s = solsFor(p)[S.sol];
  const ok = copyCodeText(s.c);                 // copy first: the click is still trusted
  if (p.lc) window.open(p.lc, '_blank', 'noopener');
  toast(ok ? '代码已复制，LeetCode 已在新标签打开' : 'LeetCode 已打开，复制没成功，用「复制代码」再试一次');
}
NEW

# a second button next to 复制代码
rep!(t, "'<button type=\"button\" id=\"copyBtn\">复制代码</button>';",
        "'<button type=\"button\" id=\"copyBtn\">复制代码</button>' +\n" \
        "    (curP().lc ? '<button type=\"button\" id=\"copyGoBtn\">复制并去 LeetCode ↗</button>' : '');")
rep!(t, "  $('#copyBtn').onclick = copyCode;\n  if (hasEx) $('#exBtn').onclick = toggleExplain;",
        "  $('#copyBtn').onclick = copyCode;\n  const cg = $('#copyGoBtn'); if (cg) cg.onclick = copyAndOpen;\n  if (hasEx) $('#exBtn').onclick = toggleExplain;")

# keyboard: C copies the current solution
rep!(t, "  else if ((k === 'q' || k === 'Q') && detailShown && ASK.state === 'on')",
        "  else if ((k === 'c' || k === 'C') && detailShown) copyCode();\n" \
        "  else if ((k === 'q' || k === 'Q') && detailShown && ASK.state === 'on')")
rep!(t, "<span><kbd>Q</kbd> 问 Claude</span>", "<span><kbd>C</kbd> 复制代码</span><span><kbd>Q</kbd> 问 Claude</span>")

File.write("template.html", t)
puts "patched"
