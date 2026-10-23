# One-off patch: each 入门基础 module lists the problems from your two lists that belong to it
t = File.read("template.html", encoding: "utf-8")
def rep!(t, a, b)
  raise "not found: #{a[0, 90]}" unless t.include?(a)
  t.sub!(a) { b }
end

CSS = <<~'CSS'
.mod-probs{border:1px solid var(--line);border-radius:10px;background:var(--surface);padding:10px 12px}
.mod-probs summary{cursor:pointer;font-size:13.5px;font-weight:600}
.mod-probs summary span{font-weight:400;color:var(--muted)}
.mp-group{margin-top:9px;display:grid;gap:5px}
.mp-group>.lbl{font:600 11px/1 var(--sans);letter-spacing:.06em;color:var(--faint)}
.mp-list{display:flex;flex-wrap:wrap;gap:5px}
.mp{display:inline-flex;align-items:center;gap:6px;border:1px solid var(--line);border-radius:99px;padding:3px 10px;font-size:12.5px;color:var(--ink);text-decoration:none;background:var(--surface-2)}
.mp:hover{border-color:var(--accent);color:var(--accent)}
.mp b{font:600 11px/1 var(--mono);color:var(--faint)}
.mp:hover b{color:var(--accent)}
.mp .cn{color:var(--faint)}
.bs-toc button em{font-style:normal;font:500 10.5px/1.4 var(--mono);color:var(--faint);margin-left:auto;flex:none}
CSS
rep!(t, "/* ---------- 入门基础 ---------- */\n.bs{display:none;", CSS + "/* ---------- 入门基础 ---------- */\n.bs{display:none;")

# module -> the problems in your lists
rep!(t, "function modById(id){ return BASICS.find(m => m.id === id); }", <<~'JS'.chomp)
function modById(id){ return BASICS.find(m => m.id === id); }
const MOD_PROBS = {};
DATA.forEach(p => (PRE_BY_CAT[p.cat] || []).forEach(id => { (MOD_PROBS[id] = MOD_PROBS[id] || []).push(p); }));
function modProbsHTML(id){
  const ps = MOD_PROBS[id] || [];
  if (!ps.length) return '';
  const order = {forgot: 0, fuzzy: 1, new: 2, got: 3};
  const sorted = ps.slice().sort((a, b) => order[statusOf(a.id)] - order[statusOf(b.id)] || (+a.n || 0) - (+b.n || 0));
  const nc = sorted.filter(p => p.src === 'nc'), carl = sorted.filter(p => p.src === 'carl');
  const done = ps.filter(p => statusOf(p.id) === 'got').length;
  const chip = p => '<a class="mp" href="#/' + p.id + '"><span class="dot s-' + statusOf(p.id) + '" title="' + ST_CN[statusOf(p.id)] + '"></span>' +
    (p.n ? '<b>' + esc(p.n) + '</b>' : '') + esc(p.name) + (p.cn ? ' <span class="cn">' + esc(p.cn) + '</span>' : '') + '</a>';
  const group = (label, list) => list.length
    ? '<div class="mp-group"><span class="lbl">' + label + ' · ' + list.length + ' 题</span><div class="mp-list">' + list.map(chip).join('') + '</div></div>'
    : '';
  return '<details class="mod-probs"><summary>你题单里属于这一块的题 <span>共 ' + ps.length + ' 题，已掌握 ' + done + '</span></summary>' +
    group('NeetCode 150', nc) + group('代码随想录', carl) + '</details>';
}
JS

# show it in each module, and put the count in the table of contents
rep!(t, "    probChips(m.problems) +\n  '</section>';",
        "    probChips(m.problems) +\n    modProbsHTML(m.id) +\n  '</section>';")
rep!(t, "          BASICS.map((m, i) => '<button type=\"button\" data-go=\"' + m.id + '\"><i>' + (i + 1) + '</i>' + esc(m.title) + '</button>').join('') +",
        "          BASICS.map((m, i) => {\n" \
        "            const n = (MOD_PROBS[m.id] || []).length;\n" \
        "            return '<button type=\"button\" data-go=\"' + m.id + '\"><i>' + (i + 1) + '</i>' + esc(m.title) + (n ? '<em>' + n + ' 题</em>' : '') + '</button>';\n" \
        "          }).join('') +")

File.write("template.html", t)
puts "patched"
