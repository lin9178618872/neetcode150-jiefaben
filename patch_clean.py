"""v140 🧹 干净的代码 (the user: 「你帮我添加一个按钮在旁边，用来给这些题目删除了修改痕迹，然后很干净的代码」): on every card's 👀 答案和解析,
above the line-by-line table, a button switches between the table (改 / 新 marks, 「原来是」 lines, each line's explanation,
✂️ the lines taken out) and just the answer code, highlighted, nothing else. One choice for all cards, remembered (ls 'cleanCode').
Run after patch_midf."""
t = open('template.html', encoding='utf-8').read()

def sub(a, b, n=1):
    global t
    assert t.count(a) == n, (t.count(a), a[:90])
    t = t.replace(a, b)

sub("""    varyLegend(m) + '<div class="mini-xl" aria-label="参考答案，每一行右边是它的解析">' + m.code.split('\\n').map((ln, i) => {""",
    """    cleanBarHTML() + '<div class="ans-clean"><pre><code>' + highlight({c: m.code, l: 'py'}) + '</code></pre></div>' +
    '<div class="ans-ann">' + varyLegend(m) + '<div class="mini-xl" aria-label="参考答案，每一行右边是它的解析">' + m.code.split('\\n').map((ln, i) => {""")
sub("""    }).join('') + '</div>' + varyGone(m);
}""", """    }).join('') + '</div>' + varyGone(m) + '</div>';
}
/** 🧹 v140: the switch between the line-by-line table and the clean code (one choice for every card) */
const CLEAN = {on: ls.get('cleanCode', false) === true};
function cleanLabel(){ return CLEAN.on ? '📝 看逐行解析和改动' : '🧹 看干净的代码'; }
function cleanBarHTML(){
  return '<div class="clean-bar"><button type="button" class="clean-b" aria-pressed="' + CLEAN.on + '" title="' +
    '去掉「改 / 新」标记、「原来是」和每行的解析，只留下干净的答案代码；再按一下回来">' + cleanLabel() + '</button></div>';
}
function cleanSet(on){
  CLEAN.on = on; ls.set('cleanCode', on);
  document.documentElement.classList.toggle('clean-code', on);
  document.querySelectorAll('.clean-b').forEach(b => { b.textContent = cleanLabel(); b.setAttribute('aria-pressed', String(on)); });
}
if (typeof document !== 'undefined') {
  document.documentElement.classList.toggle('clean-code', CLEAN.on);
  document.addEventListener('click', e => { const b = e.target.closest && e.target.closest('.clean-b'); if (b) cleanSet(!CLEAN.on); });
}""")
sub(".v-mid{", ".clean-bar{display:flex;justify-content:flex-end;margin:2px 0 4px}"
    ".clean-b{padding:3px 12px;border:1px solid var(--line);border-radius:99px;background:var(--surface);color:var(--ink);font:600 12.5px/1.5 var(--sans);cursor:pointer}"
    ".clean-b:hover{border-color:var(--accent)}.clean-b[aria-pressed=\"true\"]{border-color:var(--accent);color:var(--accent)}"
    ".ans-clean{display:none}.ans-clean pre{margin:0;padding:12px 14px;border:1px solid var(--code-line);border-radius:10px;background:var(--code-bg);font:13.5px/1.7 var(--mono);overflow-x:auto}"
    "html.clean-code .ans-clean{display:block}html.clean-code .ans-ann{display:none}"
    ".v-mid{")
open('template.html', 'w', encoding='utf-8').write(t)
print('patched 干净的代码')
