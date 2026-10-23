# One-off patch: adds the 问答本 (Q&A notebook) view to template.html
t = File.read("template.html", encoding: "utf-8")
def rep!(t, a, b)
  raise "not found: #{a[0, 80]}" unless t.include?(a)
  t.sub!(a) { b }
end

# ---------- CSS ----------
rep!(t, "@media (max-width:860px){\n  html,body{height:auto}", <<~'CSS' + "@media (max-width:860px){\n  html,body{height:auto}")
/* ---------- 问答本 ---------- */
.nb-link{display:inline-flex;align-items:center;gap:8px;text-decoration:none;color:var(--ink);font-size:13px;font-weight:600;border:1px solid var(--line);border-radius:8px;padding:5px 8px 5px 11px;background:var(--surface)}
.nb-link b{font:600 11.5px/1 var(--mono);background:var(--accent);color:var(--accent-ink);border-radius:99px;padding:3px 7px;font-variant-numeric:tabular-nums}
.nb-link:hover{border-color:var(--accent)}
.app[data-view="notebook"] .nb-link{border-color:var(--accent);background:var(--accent-soft)}
.nb-mini{font-size:12.5px;color:var(--accent);text-decoration:none;font-weight:500;white-space:nowrap}
.nb-mini:hover{text-decoration:underline}
.nb{display:none;overflow:auto;min-height:0}
.app[data-view="notebook"] .main{display:none}
.app[data-view="notebook"] .nb{display:block}
.nb-wrap{max-width:1180px;margin:0 auto;padding-block:24px 72px;padding-inline:28px;display:grid;gap:22px}
.nb-head{display:flex;flex-wrap:wrap;align-items:flex-end;justify-content:space-between;gap:14px 24px}
.nb-title{display:grid;gap:8px;justify-items:start}
.nb-title h2{margin:0;font:700 clamp(26px,3.2vw,36px)/1.1 var(--display);letter-spacing:-.01em}
.nb-title p{margin:0;color:var(--muted);font-size:14px}
.nb-tools{display:flex;flex-wrap:wrap;gap:8px;align-items:center}
.nb-tools input{height:36px;width:240px;max-width:100%;border:1px solid var(--line);border-radius:9px;background:var(--surface);color:var(--ink);font:inherit;font-size:14px;padding:0 12px}
.nb-tools input:focus{outline:none;border-color:var(--accent);box-shadow:0 0 0 3px var(--accent-soft)}
.nb-tools .chip{padding:6px 12px;font-size:13px}
.nb-body{display:grid;grid-template-columns:250px minmax(0,1fr);gap:28px;align-items:start}
.nb-tocbox{position:sticky;top:0}
.nb-tocbox>summary{display:none}
.nb-toc{display:grid;gap:14px;max-height:calc(100vh - 170px);overflow:auto;padding:2px 4px 8px 0}
.nb-toc h4{margin:0 0 4px;padding:0 8px;font:600 11.5px/1.3 var(--sans);letter-spacing:.06em;text-transform:uppercase;color:var(--faint)}
.nb-toc button{display:flex;width:100%;justify-content:space-between;align-items:baseline;gap:8px;border:0;background:transparent;text-align:left;padding:5px 8px;border-radius:6px;font-size:13.5px;line-height:1.35;color:var(--ink)}
.nb-toc button:hover{background:var(--surface)}
.nb-toc button span{font:500 11.5px/1.4 var(--mono);color:var(--faint);flex:none}
.nb-list{display:grid;gap:30px;min-width:0}
.nb-group{display:grid;gap:10px;scroll-margin-top:12px}
.nb-gh{display:flex;flex-wrap:wrap;align-items:baseline;gap:6px 12px;padding-bottom:6px;border-bottom:1px solid var(--line)}
.nb-gh h3{margin:0;font:700 19px/1.25 var(--display)}
.nb-gh .pill{font-size:11.5px;padding:2px 8px}
.nb-gh .cat{font-size:12.5px;color:var(--faint)}
.nb-gh a{margin-left:auto;font-size:13px;color:var(--accent);text-decoration:none;font-weight:500}
.nb-gh a:hover{text-decoration:underline}
.nb-item{background:var(--surface);border:1px solid var(--line);border-radius:12px;padding:14px 16px;display:grid;gap:10px;min-width:0}
.nb-q .ctx{display:block;font:500 11.5px/1.5 var(--mono);color:var(--accent);margin-bottom:3px;overflow-wrap:anywhere}
.nb-q p{margin:0;font-weight:600;font-size:14.5px;line-height:1.55;white-space:pre-wrap;overflow-wrap:anywhere}
.nb-a{border-left:2px solid var(--line);padding-left:12px}
.nb-a.clamp{max-height:15em;overflow:hidden;-webkit-mask-image:linear-gradient(#000 62%,transparent);mask-image:linear-gradient(#000 62%,transparent)}
.nb-a .none{color:var(--faint);font-size:13px}
.nb-act{display:flex;flex-wrap:wrap;gap:6px 16px;align-items:center}
.nb-act button{border:0;background:transparent;padding:2px 0;color:var(--muted);font-size:12.5px}
.nb-act button:hover{color:var(--ink)}
.nb-act .star[aria-pressed="true"]{color:var(--fuzzy);font-weight:600}
.nb-act .del{margin-left:auto}
.nb-act .del:hover,.nb-act .del.armed{color:var(--forgot)}
.nb-empty{padding:44px 20px;text-align:center;color:var(--muted);border:1px dashed var(--line);border-radius:14px;font-size:14px;line-height:1.8}
CSS
rep!(t, "  .keys{display:none}", <<~'CSS'.chomp)
  .keys{display:none}
  .nb{overflow:visible}
  .nb-wrap{padding-inline:16px;padding-block:18px 56px;gap:18px}
  .nb-body{grid-template-columns:minmax(0,1fr);gap:18px}
  .nb-tocbox{position:static;border:1px solid var(--line);border-radius:12px;background:var(--surface-2)}
  .nb-tocbox>summary{display:block;cursor:pointer;padding:10px 14px;font-size:13.5px;font-weight:600}
  .nb-toc{max-height:none;padding:0 8px 10px}
  .nb-tools input{flex:1 1 180px;width:auto}
CSS

# ---------- top bar link + notebook container ----------
rep!(t, %q{    <div class="top-right">
      <label class="switch" for="recall">},
        %q{    <div class="top-right">
      <a class="nb-link" href="#/notebook" id="nbLink">问答本 <b id="nbCount">0</b></a>
      <label class="switch" for="recall">})
rep!(t, "    <main class=\"detail\" id=\"detail\"></main>\n  </div>\n</div>",
        "    <main class=\"detail\" id=\"detail\"></main>\n  </div>\n  <main class=\"nb\" id=\"nb\" aria-label=\"问答本\"></main>\n</div>")

# link from the ask section header
rep!(t, %q{<span class="sub">Claude 能看到这道题、你当前这份代码和逐行解释</span></div>},
        %q{<span class="sub">Claude 能看到这道题、你当前这份代码和逐行解释 · <a class="nb-mini" href="#/notebook">所有问答都在问答本 →</a></span></div>})

# ---------- routing ----------
rep!(t, "function route(){\n  const id = decodeURIComponent(location.hash.replace(/^#\\/?/, ''));\n  const app = $('#app');",
        "function route(){\n  const id = decodeURIComponent(location.hash.replace(/^#\\/?/, ''));\n  const app = $('#app');\n  if (id === 'notebook') {\n    app.dataset.view = 'notebook';\n    if (!S.cur) { const last = ls.get('last', null); S.cur = byId.has(last) ? last : DATA[0].id; }\n    renderNotebook();\n    $('#nb').scrollTop = 0; window.scrollTo(0, 0);\n    return;\n  }")

# ---------- keyboard: notebook view has its own keys ----------
rep!(t, "  if (e.metaKey || e.ctrlKey || e.altKey) return;\n  const k = e.key;",
        "  if (e.metaKey || e.ctrlKey || e.altKey) return;\n  const k = e.key;\n  if ($('#app').dataset.view === 'notebook') { if (k === '/') { const q = $('#nbQ'); if (q) { q.focus(); e.preventDefault(); } } return; }")

# ---------- keep the counter fresh ----------
rep!(t, "  const items = QA[pid];\n  ls.set('qa.' + pid, items);",
        "  const items = QA[pid];\n  ls.set('qa.' + pid, items);\n  updateNbCount();")
rep!(t, "  if (pid === S.cur) { renderThread(); renderAskForm(); }\n}\nfunction saveQA(pid){",
        "  updateNbCount();\n  if (pid === S.cur) { renderThread(); renderAskForm(); }\n}\nfunction saveQA(pid){")

# db ready: load every problem's Q&A once
rep!(t, "  if (S.cur) loadQA(S.cur);\n}", "  loadAllQA();\n}")

# boot: local Q&A for the counter, downloads for export
rep!(t, "renderProgress();\nroute();\ninitStore();\ninitAsk();",
        "DATA.forEach(p => { const v = ls.get('qa.' + p.id, null); if (Array.isArray(v) && v.length) QA[p.id] = v; });\nupdateNbCount();\nrenderProgress();\nroute();\ninitStore();\ninitAsk();\ninitDownloads();")

# ---------- JS: notebook ----------
rep!(t, "/* ---------- actions ---------- */", <<~'JS' + "/* ---------- actions ---------- */")
/* ---------- 问答本 (Q&A notebook) ---------- */
const NB = {q: '', star: false, dl: null, armed: null};
async function initDownloads(){
  if (!window.claude || typeof window.claude.use !== 'function') return;
  try { NB.dl = await window.claude.use('downloads'); } catch(e) { NB.dl = null; }
  const b = $('#nbExport'); if (b) b.hidden = !NB.dl;
}
async function loadAllQA(){
  try {
    const snap = await store.col.get();
    snap.docs.forEach(d => {
      if (d.id.indexOf('qa~') !== 0) return;
      const pid = d.id.slice(3);
      if (!byId.has(pid) || (ASK.busy && ASK.pid === pid)) return;
      const data = d.data();
      QA[pid] = JSON.parse(JSON.stringify((data && data.items) || []));
      QA_db[pid] = true;
      ls.set('qa.' + pid, QA[pid]);
    });
  } catch(e) {}
  updateNbCount();
  if ($('#app').dataset.view === 'notebook') renderNbList();
  else if (S.cur && $('#thread')) loadQA(S.cur);
}
function qaPairs(){
  const out = [];
  DATA.forEach(p => {
    const items = QA[p.id] || [];
    items.forEach((m, i) => {
      if (m.role !== 'user') return;
      const a = items[i + 1] && items[i + 1].role === 'assistant' ? items[i + 1] : null;
      out.push({p: p, m: m, a: a, i: i});
    });
  });
  return out;
}
function updateNbCount(){
  let n = 0;
  for (const pid in QA) n += (QA[pid] || []).filter(m => m.role === 'user').length;
  const el = $('#nbCount'); if (el) el.textContent = n;
}
function nbFiltered(){
  const q = NB.q.toLowerCase();
  return qaPairs().filter(x => (!NB.star || x.m.star) &&
    (!q || (x.m.q + '\n' + (x.a ? x.a.content : '') + '\n' + x.p.name + '\n' + (x.m.code || '')).toLowerCase().includes(q)));
}
function renderNotebook(){
  const isMobile = window.matchMedia('(max-width:860px)').matches;
  $('#nb').innerHTML =
    '<div class="nb-wrap">' +
      '<header class="nb-head">' +
        '<div class="nb-title"><a class="icon-btn" href="#/' + (S.cur || '') + '">← 回到题目</a><h2>问答本</h2><p id="nbSum"></p></div>' +
        '<div class="nb-tools">' +
          '<input id="nbQ" type="search" placeholder="搜索问题或回答" aria-label="搜索问答" autocomplete="off">' +
          '<button type="button" class="chip" id="nbStar" aria-pressed="' + NB.star + '"></button>' +
          '<button type="button" class="btn" id="nbExport"' + (NB.dl ? '' : ' hidden') + '>导出 Markdown</button>' +
        '</div>' +
      '</header>' +
      '<div class="nb-body">' +
        '<details class="nb-tocbox" id="nbTocBox"' + (isMobile ? '' : ' open') + '><summary id="nbTocSum">目录</summary><nav class="nb-toc" id="nbToc" aria-label="问答目录"></nav></details>' +
        '<div class="nb-list" id="nbList"></div>' +
      '</div>' +
    '</div>';
  const qi = $('#nbQ'); qi.value = NB.q;
  let tmr;
  qi.addEventListener('input', () => { clearTimeout(tmr); tmr = setTimeout(() => { NB.q = qi.value.trim(); renderNbList(); }, 120); });
  $('#nbStar').onclick = () => { NB.star = !NB.star; renderNbList(); };
  $('#nbExport').onclick = exportNotebook;
  $('#nbToc').onclick = e => {
    const b = e.target.closest('button[data-go]'); if (!b) return;
    const g = document.getElementById('nb-' + b.dataset.go);
    if (g) g.scrollIntoView({behavior: 'smooth', block: 'start'});
    if (window.matchMedia('(max-width:860px)').matches) $('#nbTocBox').open = false;
  };
  $('#nbList').onclick = onNbListClick;
  renderNbList();
}
function renderNbList(){
  const list = $('#nbList'); if (!list) return;
  const all = qaPairs(), shown = nbFiltered();
  const probs = new Set(all.map(x => x.p.id)).size;
  const stars = all.filter(x => x.m.star).length;
  $('#nbSum').textContent = all.length
    ? '你问过 Claude 的 ' + all.length + ' 个问题，来自 ' + probs + ' 道题。以后的提问会自动收进来。'
    : '你在题目里问 Claude 的每个问题，都会自动收进这里。';
  const sb = $('#nbStar'); sb.setAttribute('aria-pressed', NB.star); sb.textContent = '★ 只看收藏 ' + stars;
  const ex = $('#nbExport'); if (ex) ex.disabled = !shown.length;

  const groups = [];
  shown.forEach(x => { const g = groups[groups.length - 1]; if (g && g.p === x.p) g.items.push(x); else groups.push({p: x.p, items: [x]}); });

  let toc = '';
  CATS.forEach(c => {
    const gs = groups.filter(g => g.p.cat === c.name);
    if (!gs.length) return;
    toc += '<div><h4>' + esc(c.name) + '</h4>' + gs.map(g => '<button type="button" data-go="' + g.p.id + '">' + esc(g.p.name) + '<span>' + g.items.length + '</span></button>').join('') + '</div>';
  });
  $('#nbToc').innerHTML = toc || '<p class="thread-empty" style="padding:0 8px">没有内容</p>';
  $('#nbTocSum').textContent = '目录 · ' + groups.length + ' 道题';

  if (!shown.length) {
    list.innerHTML = '<div class="nb-empty">' + (all.length
      ? (NB.star ? '还没有收藏的问答。在回答下面点「☆ 收藏」就会出现在这里。' : '没有找到相关的问答，换个关键词试试。')
      : '还没有问过 Claude。<br>打开任意一道题，在「问 Claude」里提问，问答会自动收进这里。') + '</div>';
    return;
  }
  list.innerHTML = groups.map(g =>
    '<section class="nb-group" id="nb-' + g.p.id + '">' +
      '<div class="nb-gh"><h3>' + esc(g.p.name) + '</h3><span class="pill d-' + g.p.diff + '">' + DIFF_CN[g.p.diff] + '</span><span class="cat">' + esc(g.p.cat) + '</span><a href="#/' + g.p.id + '">打开这道题 →</a></div>' +
      g.items.map(x => {
        const m = x.m;
        const ctx = [m.line ? '第 ' + m.line + ' 行 · ' + esc(m.code) : '', m.ver ? esc(m.ver) : '', m.t ? m.t.slice(0, 10) : ''].filter(Boolean).join(' · ');
        return '<article class="nb-item" data-pid="' + g.p.id + '" data-i="' + x.i + '">' +
          '<div class="nb-q">' + (ctx ? '<span class="ctx">' + ctx + '</span>' : '') + '<p>' + esc(m.q) + '</p></div>' +
          '<div class="nb-a msg-a clamp">' + (x.a && x.a.content ? md(x.a.content) : '<span class="none">（这次没有得到回答）</span>') + (x.a && x.a.note ? '<p class="note">' + esc(x.a.note) + '</p>' : '') + '</div>' +
          '<div class="nb-act"><button type="button" class="more" hidden>展开全文</button>' +
          '<button type="button" class="star" aria-pressed="' + !!m.star + '">' + (m.star ? '★ 已收藏' : '☆ 收藏') + '</button>' +
          '<button type="button" class="del">删除</button></div>' +
        '</article>';
      }).join('') +
    '</section>').join('');
  requestAnimationFrame(() => {
    list.querySelectorAll('.nb-a.clamp').forEach(a => {
      if (a.scrollHeight <= a.clientHeight + 4) a.classList.remove('clamp');
      else a.parentElement.querySelector('.more').hidden = false;
    });
  });
}
function onNbListClick(e){
  const b = e.target.closest('button'); if (!b) return;
  const card = b.closest('.nb-item'); if (!card) return;
  const pid = card.dataset.pid, i = +card.dataset.i, items = QA[pid] || [], m = items[i];
  if (!m || m.role !== 'user') return;
  if (b.classList.contains('more')) {
    const a = card.querySelector('.nb-a'), open = a.classList.toggle('clamp');
    b.textContent = open ? '展开全文' : '收起';
    return;
  }
  if (b.classList.contains('star')) {
    m.star = !m.star;
    saveQA(pid);
    if (NB.star && !m.star) { renderNbList(); return; }
    b.setAttribute('aria-pressed', m.star); b.textContent = m.star ? '★ 已收藏' : '☆ 收藏';
    const stars = qaPairs().filter(x => x.m.star).length;
    $('#nbStar').textContent = '★ 只看收藏 ' + stars;
    return;
  }
  if (b.classList.contains('del')) {
    if (ASK.busy && ASK.pid === pid) { toast('Claude 正在回答这道题，等它答完再删'); return; }
    const key = pid + ':' + i;
    if (NB.armed !== key) {
      NB.armed = key; b.classList.add('armed'); b.textContent = '再点一次删除';
      setTimeout(() => { if (NB.armed === key) { NB.armed = null; b.classList.remove('armed'); b.textContent = '删除'; } }, 3000);
      return;
    }
    NB.armed = null;
    items.splice(i, items[i + 1] && items[i + 1].role === 'assistant' ? 2 : 1);
    saveQA(pid);
    renderNbList();
    toast('已删除这条问答');
  }
}
function notebookMarkdown(list){
  const lines = ['# NeetCode 150 问答本', '', '导出于 ' + today() + '，共 ' + list.length + ' 个问题。'];
  let cur = null;
  list.forEach(x => {
    if (x.p !== cur) {
      cur = x.p;
      lines.push('', '## ' + x.p.name + '（' + x.p.cat + ' · ' + DIFF_CN[x.p.diff] + '）', '', 'LeetCode：' + x.p.lc);
    }
    const m = x.m;
    lines.push('', '### 问：' + m.q.replace(/\n+/g, ' '));
    const meta = [m.line ? '第 ' + m.line + ' 行 `' + m.code + '`' : '', m.ver || '', m.t ? m.t.slice(0, 10) : '', m.star ? '★ 收藏' : ''].filter(Boolean).join(' · ');
    if (meta) lines.push('', '> ' + meta);
    lines.push('', x.a && x.a.content ? x.a.content.trim() : '（这次没有得到回答）');
  });
  return lines.join('\n') + '\n';
}
async function exportNotebook(){
  const list = nbFiltered();
  if (!list.length || !NB.dl) return;
  try {
    await NB.dl.save({filename: 'NeetCode150-问答本-' + today() + '.md', data: notebookMarkdown(list)});
    toast('已保存问答本');
  } catch (e) {
    const code = e && e.code;
    if (code === 'declined') return;
    if (code === 'rate_limited') { toast('已经有一个保存窗口打开了'); return; }
    NB.dl = null; const b = $('#nbExport'); if (b) b.hidden = true;
    toast('这里不能保存文件');
  }
}

JS

File.write("template.html", t)
puts "patched"
