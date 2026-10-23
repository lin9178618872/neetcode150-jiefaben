# One-off patch: adds the "问 Claude" (ask Claude) feature to template.html
t = File.read("template.html", encoding: "utf-8")
def rep!(t, a, b)
  raise "not found: #{a[0, 80]}" unless t.include?(a)
  t.sub!(a) { b }
end

# ---------- CSS ----------
rep!(t, ".rate{display:grid;gap:12px;", <<~'CSS'.chomp + "\n.rate{display:grid;gap:12px;")
.xl-ask{margin-left:6px;border:1px solid var(--line);background:var(--surface);color:var(--accent);font:600 11px/1 var(--sans);border-radius:5px;padding:3px 6px;opacity:0;vertical-align:1px;transition:opacity .15s}
.xl-row:hover .xl-ask,.xl-ask:focus-visible{opacity:1}
.xl-row.asking{background:var(--accent-soft);border-left-color:var(--accent)}
.xl-row.asking .xl-ask{opacity:1}
@media (hover:none){.xl-ask{opacity:1}}
.ask{background:var(--surface);border:1px solid var(--line);border-radius:14px;overflow:hidden}
.ask-h{display:flex;flex-wrap:wrap;align-items:baseline;justify-content:space-between;gap:4px 14px;padding:14px 16px 0}
.ask-h h3{margin:0;font:600 14px/1.3 var(--sans);display:flex;align-items:center;gap:8px}
.ask-h h3::before{content:"";width:8px;height:8px;border-radius:2px;background:var(--accent);transform:rotate(45deg)}
.ask-h .sub{font-size:12px;color:var(--faint)}
.thread{display:grid;gap:14px;padding:14px 16px 16px}
.thread-empty{margin:0;font-size:13px;color:var(--muted)}
.msg-q{justify-self:end;max-width:88%;background:var(--accent-soft);color:var(--ink);border-radius:12px 12px 4px 12px;padding:8px 12px;font-size:14px;line-height:1.6;white-space:pre-wrap;overflow-wrap:anywhere}
.msg-q .ctx{display:block;font:500 11.5px/1.5 var(--mono);color:var(--accent);margin-bottom:2px;white-space:normal}
.msg-a{font-size:14px;line-height:1.72;color:var(--ink);overflow-wrap:anywhere;min-width:0}
.msg-a p{margin:0 0 8px}
.msg-a p.h{font-weight:600}
.msg-a ul,.msg-a ol{margin:0 0 8px;padding-left:22px}
.msg-a li{margin:2px 0}
.msg-a pre{margin:0 0 10px;background:var(--code-bg);border:1px solid var(--code-line);border-radius:8px;padding:10px 12px;overflow-x:auto;font:400 13px/1.55 var(--mono)}
.msg-a pre code{font:inherit;white-space:pre}
.msg-a :not(pre)>code{font:500 12.5px/1.4 var(--mono);background:var(--code-line);padding:1px 4px;border-radius:4px}
.msg-a>:last-child{margin-bottom:0}
.msg-a .thinking{color:var(--faint)}
.msg-a .thinking::after{content:"";display:inline-block;width:1.2em;text-align:left;animation:dots 1.2s steps(4) infinite}
@keyframes dots{0%{content:""}25%{content:"."}50%{content:".."}75%{content:"..."}}
.msg-a .note{margin:6px 0 0;font-size:12.5px;color:var(--fuzzy)}
.ask-form{border-top:1px solid var(--line);background:var(--surface-2);padding:12px 16px 14px;display:grid;gap:10px}
.ctx-chip{display:inline-flex;align-items:center;gap:6px;max-width:100%;font-size:12.5px;color:var(--accent);background:var(--accent-soft);border-radius:6px;padding:3px 4px 3px 8px}
.ctx-chip code{font:500 12px/1.3 var(--mono);white-space:nowrap;overflow:hidden;text-overflow:ellipsis;min-width:0}
.ctx-chip button{border:0;background:transparent;color:inherit;font-size:15px;line-height:1;padding:0 4px}
.quick{display:flex;flex-wrap:wrap;gap:6px}
.quick button{border:1px solid var(--line);background:var(--surface);border-radius:99px;padding:4px 11px;font-size:12.5px;color:var(--muted)}
.quick button:hover{color:var(--accent);border-color:var(--accent)}
.ask-row{display:flex;gap:8px;align-items:flex-end}
.ask-row textarea{flex:1;min-width:0;min-height:44px;max-height:180px;resize:vertical;border:1px solid var(--line);border-radius:10px;background:var(--surface);color:var(--ink);font:14px/1.5 var(--sans);padding:10px 12px}
.ask-row textarea:focus{outline:none;border-color:var(--accent);box-shadow:0 0 0 3px var(--accent-soft)}
.ask-row .btn{height:44px;padding:0 16px;flex:none}
.ask-row .btn.stop{background:var(--surface);color:var(--forgot);border-color:var(--forgot)}
.ask-err{margin:0;font-size:12.5px;color:var(--forgot)}
.ask-foot{display:flex;flex-wrap:wrap;justify-content:space-between;gap:4px 12px;font-size:12px;color:var(--faint)}
.ask-foot button{border:0;background:transparent;color:var(--muted);font-size:12px;padding:0}
.ask-foot button:hover{color:var(--forgot)}
.ask.off .ask-form textarea,.ask.off .quick,.ask.off #askSend{opacity:.5;pointer-events:none}
CSS

# ---------- markup: ask section between solutions and rating ----------
rep!(t, %q{    '<section class="rate" id="rate"></section>' +}, <<~'JS'.chomp)
    '<section class="ask" id="ask" hidden aria-label="问 Claude">' +
      '<div class="ask-h"><h3>问 Claude</h3><span class="sub">Claude 能看到这道题、你当前这份代码和逐行解释</span></div>' +
      '<div class="thread" id="thread" aria-live="polite"></div>' +
      '<div class="ask-form">' +
        '<div id="askCtx" hidden></div>' +
        '<div class="quick" id="askQuick"></div>' +
        '<div class="ask-row"><textarea id="askInput" rows="2" placeholder="哪里看不懂就直接问，比如：为什么要用集合而不是列表？"></textarea>' +
        '<button class="btn primary" type="button" id="askSend">发送</button></div>' +
        '<p class="ask-err" id="askErr" hidden></p>' +
        '<div class="ask-foot"><span>提问会用你自己的 Claude 用量，第一次会请你确认 · Enter 发送，Shift+Enter 换行</span><button type="button" id="askClear" hidden>清空这题的对话</button></div>' +
      '</div>' +
    '</section>' +
    '<section class="rate" id="rate"></section>' +
JS

rep!(t, "<span><kbd>E</kbd> 逐行解释</span>", "<span><kbd>E</kbd> 逐行解释</span><span><kbd>Q</kbd> 问 Claude</span>")

# ---------- per-line "问" button ----------
rep!(t, %q{'</code></pre><div class="xl-ex">' + fmtEx(s.ex[i] || '') + '</div></div>';},
        %q{'</code></pre><div class="xl-ex">' + fmtEx(s.ex[i] || '') + (ASK.state === 'on' ? '<button type="button" class="xl-ask" data-line="' + (i + 1) + '" aria-label="问 Claude 第 ' + (i + 1) + ' 行">问</button>' : '') + '</div></div>';})
rep!(t, %q{h += '<div class="xl-row"><span class="xl-n">'},
        %q{h += '<div class="xl-row' + (ASK.line === i + 1 ? ' asking' : '') + '" data-line="' + (i + 1) + '"><span class="xl-n">'})

# tab change clears the attached line
rep!(t, "$('#tabs').onclick = e => { const t = e.target.closest('.tab'); if (!t) return; S.sol = +t.dataset.i; renderSol(); };",
        "$('#tabs').onclick = e => { const t = e.target.closest('.tab'); if (!t) return; S.sol = +t.dataset.i; ASK.line = null; renderSol(); renderAskForm(); };\n  $('#codeBody').onclick = e => { const b = e.target.closest('.xl-ask'); if (b) attachLine(+b.dataset.line); };\n  wireAsk();\n  renderAsk();")

# route: reset per-problem ask UI state
rep!(t, "if (id !== S.cur) { S.cur = id; S.sol = 0; S.revealed = false; ls.set('last', id); }",
        "if (id !== S.cur) { S.cur = id; S.sol = 0; S.revealed = false; ASK.line = null; ASK.err = ''; ls.set('last', id); }")

# store: keep the collection ref, reload Q&A for the open problem once db is ready
rep!(t, "    store.refs.notes = col.doc('notes');", "    store.refs.notes = col.doc('notes');\n    store.col = col;")
rep!(t, "  subscribe('prog'); subscribe('notes');", "  subscribe('prog'); subscribe('notes');\n  if (S.cur) loadQA(S.cur);")

# keyboard
rep!(t, "  else if ((k === 'e' || k === 'E') && detailShown) toggleExplain();",
        "  else if ((k === 'e' || k === 'E') && detailShown) toggleExplain();\n  else if ((k === 'q' || k === 'Q') && detailShown && ASK.state === 'on') { $('#askInput').focus(); e.preventDefault(); }")

# boot
rep!(t, "initStore();\n})();", "initStore();\ninitAsk();\n})();")

# ---------- JS: ask Claude ----------
rep!(t, "/* ---------- actions ---------- */", <<~'JS' + "/* ---------- actions ---------- */")
/* ---------- ask Claude (sample capability) ---------- */
const ASK = {sample: null, state: 'pending', ctl: null, busy: false, pid: null, line: null, err: ''};
const QA = {}, QA_db = {}, qaChain = {};
const ASK_OFF = {not_granted: 1, sampling_disabled: 1, not_declared: 1, capability_disabled: 1, capability_removed: 1};
const ASK_ERR = {
  not_granted: '这个页面还没被允许使用 Claude，问答先关掉了。刷新页面后可以重新允许。',
  sampling_disabled: '你的账号现在不能在页面里使用 Claude。',
  not_declared: '问答功能在这里用不了。', capability_disabled: '问答功能在这里用不了。', capability_removed: '问答功能在这里用不了。',
  rate_limited: '提问太频繁或已经到用量上限了，过一会儿再试。',
  session_expired: '登录已过期，请重新登录 Claude 后再试。',
  refused: 'Claude 没有回答这个问题，换个问法试试。',
  empty_completion: '没有得到回答，换个问法再试一次。',
  prompt_too_large: '这题的对话太长了，先清空对话再问。',
  upstream_error: '连接中断了，可以再发一次。'
};
const QUICK_LINE = ['这一行是什么意思？', '为什么这里要这样写？', '如果去掉这一行会怎样？'];
const QUICK_ALL = ['用一个小例子一步步走一遍这段代码', '为什么这个方法是对的？', '时间和空间复杂度是怎么算出来的？', '有没有更简单或更好的写法？'];

async function initAsk(){
  if (!window.claude || typeof window.claude.use !== 'function') { ASK.state = 'off'; return; }
  try { ASK.sample = await window.claude.use('sample'); } catch(e) { ASK.sample = null; }
  ASK.state = ASK.sample ? 'on' : 'off';
  if (ASK.state === 'on' && S.cur) { renderSol(); renderAsk(); }
}
function solLabel(s, i){ return LANG_CN[s.l] + ' · ' + (i === 0 ? '最新版' : s.d2); }
function codeLine(s, n){ return (s.c.split('\n')[n - 1] || '').trim(); }

async function loadQA(pid){
  if (!QA[pid]) QA[pid] = ls.get('qa.' + pid, []) || [];
  if (store.mode === 'db' && store.col && !QA_db[pid]) {
    QA_db[pid] = true;
    try {
      const snap = await store.col.doc('qa~' + pid).get();
      if (snap.exists && !(ASK.busy && ASK.pid === pid)) {
        const d = snap.data();
        QA[pid] = JSON.parse(JSON.stringify((d && d.items) || []));
        ls.set('qa.' + pid, QA[pid]);
      }
    } catch(e) {}
  }
  if (pid === S.cur) { renderThread(); renderAskForm(); }
}
function saveQA(pid){
  QA[pid] = (QA[pid] || []).filter(m => m.role === 'user' || m.content).slice(-40);
  const items = QA[pid];
  ls.set('qa.' + pid, items);
  if (store.mode !== 'db' || !store.col) return;
  const ref = store.col.doc('qa~' + pid);
  qaChain[pid] = (qaChain[pid] || Promise.resolve())
    .then(() => items.length ? ref.set({items: items, updated: new Date().toISOString()}) : ref.delete())
    .catch(() => {});
}

function mdInline(s){
  return esc(s).replace(/`([^`]+)`/g, '<code>$1</code>').replace(/\*\*([^*]+)\*\*/g, '<strong>$1</strong>');
}
function mdBlocks(text){
  let html = '', list = null, para = [];
  const flushP = () => { if (para.length) { html += '<p>' + para.map(mdInline).join('<br>') + '</p>'; para = []; } };
  const flushL = () => { if (list) { html += '<' + list.tag + '>' + list.items.map(x => '<li>' + mdInline(x) + '</li>').join('') + '</' + list.tag + '>'; list = null; } };
  text.split('\n').forEach(raw => {
    const l = raw.replace(/\s+$/, '');
    let m;
    if (!l.trim()) { flushP(); flushL(); return; }
    if ((m = l.match(/^\s*[-*•]\s+(.*)$/))) { flushP(); if (!list || list.tag !== 'ul') { flushL(); list = {tag: 'ul', items: []}; } list.items.push(m[1]); return; }
    if ((m = l.match(/^\s*\d+[.)、]\s*(.*)$/))) { flushP(); if (!list || list.tag !== 'ol') { flushL(); list = {tag: 'ol', items: []}; } list.items.push(m[1]); return; }
    if ((m = l.match(/^#{1,6}\s+(.*)$/))) { flushP(); flushL(); html += '<p class="h">' + mdInline(m[1]) + '</p>'; return; }
    flushL(); para.push(l);
  });
  flushP(); flushL();
  return html;
}
function md(src){
  return src.split('```').map((part, i) => {
    if (i % 2 === 0) return mdBlocks(part);
    const nl = part.indexOf('\n');
    const lang = nl >= 0 ? part.slice(0, nl).trim().toLowerCase() : '';
    const code = (nl >= 0 ? part.slice(nl + 1) : part).replace(/\n$/, '');
    let h = esc(code);
    try { if (window.hljs && /^(python|py|java)$/.test(lang)) h = window.hljs.highlight(code, {language: lang === 'java' ? 'java' : 'python', ignoreIllegals: true}).value; } catch(e) {}
    return '<pre><code>' + h + '</code></pre>';
  }).join('');
}

function askContext(p, s){
  const lines = s.c.split('\n');
  const numbered = lines.map((l, i) => String(i + 1).padStart(3) + '| ' + l).join('\n');
  const ex = Array.isArray(s.ex) ? lines.map((l, i) => s.ex[i] ? (i + 1) + ': ' + s.ex[i] : null).filter(Boolean).join('\n') : '';
  return [
    '你是一位耐心的编程老师。学生是 Python 初学者，正在复习自己在 NeetCode 150 上写过并且通过了的解法，遇到看不懂的地方来问你。',
    '回答要求：',
    '- 用简体中文，语气友好。先用一两句话直接回答，再展开解释。',
    '- 尽量结合学生自己的代码、变量名和行号来讲；需要时用一个很小的具体例子，一步步演示变量怎么变化。',
    '- 碰到 Python 语法或内置函数，顺便用初学者听得懂的话解释。',
    '- 一般控制在 300 字以内，除非学生要求更详细。代码用 Markdown 代码块。',
    '- 除非学生要求，不要把整份代码重写一遍。如果学生的代码有问题或可以改进，可以温和地指出。',
    '',
    '【题目】' + p.name + '（分类：' + p.cat + '，难度：' + DIFF_CN[p.diff] + '）',
    'LeetCode 链接：' + p.lc,
    p.topics.length ? '标签：' + p.topics.join(', ') : null,
    p.rec ? 'NeetCode 建议的复杂度：' + p.rec : null,
    '',
    '【学生当前看的这份解法】' + LANG_CN[s.l] + '，最近一次提交于 ' + s.d2,
    s.idea ? '整体思路：' + s.idea + (s.cx ? '（' + s.cx + '）' : '') : null,
    '```' + (s.l === 'py' ? 'python' : 'java'),
    numbered,
    '```',
    ex ? '已经给学生看过的逐行解释（供参考）：\n' + ex : null
  ].filter(x => x !== null).join('\n');
}
function userFull(m){
  return (m.ver ? '（学生当时看的是：' + m.ver + '）\n' : '') +
    (m.line ? '关于第 ' + m.line + ' 行 `' + m.code + '`：\n' : '') + m.q;
}

function renderAsk(){
  const el = $('#ask'); if (!el) return;
  el.hidden = ASK.state === 'pending' || (ASK.state === 'off' && !ASK.err);
  el.classList.toggle('off', ASK.state !== 'on');
  if (el.hidden) return;
  if (!QA[S.cur]) { QA[S.cur] = ls.get('qa.' + S.cur, []) || []; }
  renderThread(); renderAskForm();
  loadQA(S.cur);
}
function renderThread(){
  const el = $('#thread'); if (!el) return;
  const items = QA[S.cur] || [];
  if (!items.length) { el.innerHTML = '<p class="thread-empty">还没问过这题。可以点逐行解释旁边的「问」针对某一行提问，也可以直接在下面输入问题。</p>'; return; }
  const liveIdx = (ASK.busy && ASK.pid === S.cur) ? items.length - 1 : -1;
  el.innerHTML = items.map((m, i) => {
    if (m.role === 'user') {
      const ctx = [m.line ? '第 ' + m.line + ' 行 · ' + esc(m.code) : '', m.ver ? esc(m.ver) : ''].filter(Boolean).join(' · ');
      return '<div class="msg-q">' + (ctx ? '<span class="ctx">' + ctx + '</span>' : '') + esc(m.q) + '</div>';
    }
    return '<div class="msg-a"' + (i === liveIdx ? ' data-live="1"' : '') + '>' +
      (m.content ? md(m.content) : '<span class="thinking">Claude 正在思考</span>') +
      (m.note ? '<p class="note">' + esc(m.note) + '</p>' : '') + '</div>';
  }).join('');
}
function paintLive(am){
  if (ASK.pid !== S.cur) return;
  const el = document.querySelector('#thread .msg-a[data-live]');
  if (el) el.innerHTML = md(am.content);
}
function renderAskForm(){
  if (!$('#askQuick')) return;
  const p = curP(), s = solsFor(p)[S.sol];
  const ctx = $('#askCtx');
  if (ASK.line && ASK.state === 'on') {
    ctx.hidden = false;
    ctx.innerHTML = '<span class="ctx-chip">针对第 ' + ASK.line + ' 行 <code>' + esc(codeLine(s, ASK.line)) + '</code><button type="button" id="ctxX" aria-label="不针对这一行">×</button></span>';
    $('#ctxX').onclick = () => attachLine(null);
  } else { ctx.hidden = true; ctx.innerHTML = ''; }
  $('#askQuick').innerHTML = (ASK.line ? QUICK_LINE : QUICK_ALL).map(q => '<button type="button">' + esc(q) + '</button>').join('');
  const send = $('#askSend');
  const busyHere = ASK.busy && ASK.pid === S.cur;
  send.textContent = busyHere ? '停止' : '发送';
  send.classList.toggle('stop', busyHere);
  send.disabled = ASK.busy && !busyHere;
  send.title = send.disabled ? 'Claude 正在回答另一道题' : '';
  const err = $('#askErr');
  err.hidden = !ASK.err; err.textContent = ASK.err || '';
  $('#askClear').hidden = !(QA[S.cur] && QA[S.cur].length) || busyHere;
  document.querySelectorAll('#codeBody .xl-row').forEach(r => r.classList.toggle('asking', +r.dataset.line === ASK.line));
}
function attachLine(n){
  ASK.line = n;
  if (n) { reveal(); }
  renderAskForm();
  if (n) { const ta = $('#askInput'); ta.focus({preventScroll: true}); $('#ask').scrollIntoView({block: 'nearest', behavior: 'smooth'}); }
}
let clearArmed = null;
function wireAsk(){
  $('#askSend').onclick = () => { if (ASK.busy && ASK.pid === S.cur) { if (ASK.ctl) ASK.ctl.abort(); } else sendAsk(); };
  $('#askInput').addEventListener('keydown', e => {
    if (e.key === 'Enter' && !e.shiftKey && !e.isComposing && e.keyCode !== 229) { e.preventDefault(); sendAsk(); }
  });
  $('#askQuick').onclick = e => { const b = e.target.closest('button'); if (b) sendAsk(b.textContent); };
  $('#askClear').onclick = () => {
    const b = $('#askClear');
    if (clearArmed !== S.cur) {
      clearArmed = S.cur; b.textContent = '再点一次确认清空';
      setTimeout(() => { if (clearArmed) { clearArmed = null; const x = $('#askClear'); if (x) x.textContent = '清空这题的对话'; } }, 3000);
      return;
    }
    clearArmed = null; b.textContent = '清空这题的对话';
    QA[S.cur] = []; ASK.err = ''; saveQA(S.cur); renderThread(); renderAskForm();
  };
}
async function sendAsk(preset){
  if (ASK.state !== 'on' || !ASK.sample || ASK.busy) return;
  const ta = $('#askInput');
  const q = String(preset != null ? preset : ta.value).trim();
  if (!q) { ta.focus(); return; }
  const p = curP(), s = solsFor(p)[S.sol], pid = p.id;
  if (!QA[pid]) QA[pid] = [];
  const um = {role: 'user', q: q, ver: solLabel(s, S.sol), t: new Date().toISOString()};
  if (ASK.line) { um.line = ASK.line; um.code = codeLine(s, ASK.line); }
  const turns = [{role: 'user', content: askContext(p, s)}];
  QA[pid].filter(m => m.role === 'user' || m.content).slice(-12).forEach(m =>
    turns.push({role: m.role, content: m.role === 'user' ? userFull(m) : m.content.slice(0, 4000)}));
  turns.push({role: 'user', content: userFull(um)});
  const am = {role: 'assistant', content: '', t: ''};
  QA[pid].push(um, am);
  if (preset == null) ta.value = '';
  ASK.busy = true; ASK.pid = pid; ASK.line = null; ASK.err = '';
  const ctl = new AbortController(); ASK.ctl = ctl;
  renderThread(); renderAskForm();
  try {
    const r = await ASK.sample(turns, {cache: false, signal: ctl.signal, onText: u => { am.content = u.text; paintLive(am); }});
    am.content = r.text;
    if (r.truncated) am.note = '回答太长被截断了，可以让 Claude 分几次讲。';
  } catch (e) {
    const code = (e && e.code) || 'upstream_error';
    am.content = code === 'refused' ? '' : ((e && e.text) || am.content || '');
    if (code === 'cancelled') { if (am.content) am.note = '（已停止）'; }
    else if (am.content) am.note = '（回答中断了）' + (ASK_ERR[code] || ASK_ERR.upstream_error);
    else ASK.err = ASK_ERR[code] || ASK_ERR.upstream_error;
    if (ASK_OFF[code]) { ASK.state = 'off'; ASK.err = ASK_ERR[code]; }
  }
  am.t = new Date().toISOString();
  ASK.busy = false; ASK.ctl = null;
  saveQA(pid);
  if (pid === S.cur) {
    if (ASK.state === 'off') renderSol();
    renderAsk();
  }
}

JS

File.write("template.html", t)
puts "patched"
