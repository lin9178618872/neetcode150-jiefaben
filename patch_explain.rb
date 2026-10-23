# One-off patch: adds the idea block and line-by-line explanation view to template.html
t = File.read("template.html", encoding: "utf-8")
def rep!(t, a, b)
  raise "not found: #{a[0, 70]}" unless t.include?(a)
  t.sub!(a) { b }
end

rep!(t, ".sheet{max-width:900px;", ".sheet{max-width:1040px;")

rep!(t, <<~'OLD'.chomp, <<~'NEW'.chomp)
.code-wrap{position:relative;background:var(--code-bg);border-top:1px solid var(--code-line)}
.code-wrap pre{margin:0;padding:18px 20px 22px;overflow-x:auto;font:400 13.5px/1.62 var(--mono);color:var(--ink);tab-size:4;min-height:120px}
.code-wrap code{font:inherit;white-space:pre}
.code-wrap.veiled pre{filter:blur(7px);user-select:none;pointer-events:none;opacity:.55}
OLD
.code-wrap{position:relative;background:var(--code-bg);border-top:1px solid var(--code-line);container-type:inline-size}
.code-body{min-height:140px}
.code-wrap pre.plain{margin:0;padding:18px 20px 22px;overflow-x:auto;font:400 13.5px/1.62 var(--mono);color:var(--ink);tab-size:4}
.code-wrap pre.plain code{font:inherit;white-space:pre}
.code-wrap.veiled .code-body{filter:blur(7px);user-select:none;pointer-events:none;opacity:.55}
.idea{padding:14px 20px 16px;border-bottom:1px solid var(--code-line);background:var(--surface);display:grid;gap:8px}
.idea-h{display:flex;flex-wrap:wrap;align-items:center;gap:6px 12px}
.idea-h .tag{font:600 11px/1 var(--sans);letter-spacing:.06em;color:var(--accent);background:var(--accent-soft);border-radius:4px;padding:4px 7px}
.idea-h .cx{font:500 12px/1.3 var(--mono);color:var(--muted)}
.idea p{margin:0;font-size:14px;line-height:1.7;max-width:78ch}
.xl{padding:8px 0 16px}
.xl-row{display:grid;grid-template-columns:2.8em minmax(0,1.1fr) minmax(0,1fr);column-gap:16px;align-items:baseline;padding:5px 18px 5px 0;border-left:3px solid transparent}
.xl-row:hover{background:var(--surface);border-left-color:var(--accent)}
.xl-n{font:400 11px/1.6 var(--mono);color:var(--faint);text-align:right;user-select:none}
.xl-code{margin:0;font:400 13px/1.6 var(--mono);color:var(--ink);white-space:pre-wrap;overflow-wrap:anywhere;tab-size:4}
.xl-code code{font:inherit}
.xl-ex{font-size:13.5px;line-height:1.6;color:var(--muted)}
.xl-ex code,.idea code{font:500 12px/1.4 var(--mono);color:var(--ink);background:var(--code-line);padding:1px 4px;border-radius:4px;overflow-wrap:anywhere}
.xl-gap{height:10px}
@container (max-width:640px){
  .xl-row{grid-template-columns:2.2em minmax(0,1fr);column-gap:10px;padding-right:12px}
  .xl-ex{grid-column:2;margin:3px 0 4px;padding-left:10px;border-left:2px solid var(--line)}
  .idea{padding-inline:14px}
}
NEW

rep!(t, "  .code-wrap pre{font-size:12.5px;padding:14px}", "  .code-wrap pre.plain{font-size:12.5px;padding:14px}\n  .xl-code{font-size:12.5px}")

rep!(t, %q{'<div class="code-wrap" id="codeWrap"><pre><code id="code"></code></pre>' +},
        %q{'<div class="code-wrap" id="codeWrap"><div class="code-body" id="codeBody"></div>' +})

rep!(t, "S.recall = ls.get('recall', true) !== false;",
        "S.recall = ls.get('recall', true) !== false;\nS.explain = ls.get('explain', true) !== false;")

a = t.index("function renderSol(){")
b = t.index("function renderRate(){")
raise "renderSol not found" unless a && b
t[a...b] = <<~'JS'
function fmtEx(s){ return esc(s).replace(/`([^`]+)`/g, '<code>$1</code>'); }
function hlLine(line, l){
  try { if (window.hljs) return window.hljs.highlight(line, {language: l === 'py' ? 'python' : 'java', ignoreIllegals: true}).value; } catch(e){}
  return esc(line);
}
function explained(s){
  let h = '<div class="xl">';
  s.c.split('\n').forEach((ln, i) => {
    if (!ln.trim()) { h += '<div class="xl-gap"></div>'; return; }
    h += '<div class="xl-row"><span class="xl-n">' + (i + 1) + '</span><pre class="xl-code"><code>' + hlLine(ln, s.l) + '</code></pre><div class="xl-ex">' + fmtEx(s.ex[i] || '') + '</div></div>';
  });
  return h + '</div>';
}
function renderSol(){
  const p = curP(), sols = solsFor(p), s = sols[S.sol];
  const hasEx = Array.isArray(s.ex);
  document.querySelectorAll('#tabs .tab').forEach((t, i) => t.setAttribute('aria-selected', i === S.sol));
  $('#solMeta').innerHTML =
    '<span>' + LANG_CN[s.l] + '</span>' +
    '<span>' + (s.d === s.d2 ? s.d + ' 提交' : s.d + ' 首次 · ' + s.d2 + ' 最近') + '</span>' +
    (s.n > 1 ? '<span>同样的代码通过 ' + s.n + ' 次</span>' : '') +
    (s.ms != null ? '<span>' + s.ms + ' ms</span>' : '') +
    '<span class="sp"></span>' +
    (hasEx ? '<button type="button" id="exBtn" aria-pressed="' + S.explain + '">' + (S.explain ? '收起逐行解释' : '显示逐行解释') + '</button>' : '') +
    '<button type="button" id="copyBtn">复制代码</button>';
  let body = '';
  if (s.idea) body += '<div class="idea"><div class="idea-h"><span class="tag">整体思路</span>' + (s.cx ? '<span class="cx">' + esc(s.cx) + '</span>' : '') + '</div><p>' + fmtEx(s.idea) + '</p></div>';
  body += (hasEx && S.explain) ? explained(s) : '<pre class="plain"><code id="code">' + highlight(s) + '</code></pre>';
  $('#codeBody').innerHTML = body;
  $('#codeWrap').classList.toggle('veiled', S.recall && !S.revealed);
  $('#copyBtn').onclick = copyCode;
  if (hasEx) $('#exBtn').onclick = toggleExplain;
}
function toggleExplain(){
  const s = solsFor(curP())[S.sol];
  if (!Array.isArray(s.ex)) return;
  S.explain = !S.explain; ls.set('explain', S.explain);
  reveal();
  renderSol();
}
JS

rep!(t, "const r = document.createRange(); r.selectNodeContents($('#code'));",
        "const r = document.createRange(); r.selectNodeContents($('#code') || $('#codeBody'));")

rep!(t, "  else if (k === 'r' || k === 'R') random();",
        "  else if (k === 'r' || k === 'R') random();\n  else if ((k === 'e' || k === 'E') && detailShown) toggleExplain();")
rep!(t, "<span><kbd>空格</kbd> 显示代码</span>", "<span><kbd>空格</kbd> 显示代码</span><span><kbd>E</kbd> 逐行解释</span>")

File.write("template.html", t)
puts "patched"
