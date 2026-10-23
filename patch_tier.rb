# One-off patch: adds the answer tier switch (快速 / 均衡 / 深入) to the ask-Claude panel
t = File.read("template.html", encoding: "utf-8")
def rep!(t, a, b)
  raise "not found: #{a[0, 80]}" unless t.include?(a)
  t.sub!(a) { b }
end

# CSS
rep!(t, ".ask-row{display:flex;gap:8px;align-items:flex-end}", <<~'CSS'.chomp)
.tier{display:flex;flex-wrap:wrap;align-items:center;gap:6px 10px;font-size:12.5px;color:var(--muted)}
.tier-seg{display:inline-flex;border:1px solid var(--line);border-radius:8px;overflow:hidden;background:var(--surface)}
.tier-seg button{border:0;background:transparent;padding:5px 12px;font-size:12.5px;color:var(--muted)}
.tier-seg button+button{border-left:1px solid var(--line)}
.tier-seg button:hover{color:var(--ink)}
.tier-seg button[aria-checked="true"]{background:var(--accent);color:var(--accent-ink);font-weight:600}
.tier .hint{color:var(--faint)}
.msg-a .tier-note{margin:6px 0 0;font:500 11.5px/1.4 var(--mono);color:var(--faint)}
.ask-row{display:flex;gap:8px;align-items:flex-end}
CSS

# markup: tier row above the input
rep!(t, %q{    '<div class="quick" id="askQuick"></div>' +},
        %q{    '<div class="quick" id="askQuick"></div>' +
    '<div class="tier" id="askTier"></div>' +})

# state + labels
rep!(t, "const ASK = {sample: null, state: 'pending', ctl: null, busy: false, pid: null, line: null, err: ''};",
        "const ASK = {sample: null, state: 'pending', ctl: null, busy: false, pid: null, line: null, err: ''};\n" \
        "const TIERS = [['quick', '快速', '最快、最省用量'], ['default', '均衡', '日常够用'], ['complex', '深入', '难题用，想得更久、更费用量']];\n" \
        "const TIER_CN = {quick: '快速', default: '均衡', complex: '深入'};\n" \
        "ASK.tier = TIER_CN[ls.get('tier', 'default')] ? ls.get('tier', 'default') : 'default';")

# error copy that points at the tier switch / what still works
rep!(t, "  sampling_disabled: '你的账号现在不能在页面里使用 Claude。',",
        "  sampling_disabled: '你的账号现在不能在页面里使用 Claude（比如会员到期）。解法、逐行解释、复习和问答本都不受影响。',")
rep!(t, "  rate_limited: '提问太频繁或已经到用量上限了，过一会儿再试。',",
        "  rate_limited: '提问太频繁或已经到用量上限了。可以换成「快速」档再试，或者过一会儿再问。',")

# render the switch
rep!(t, "  $('#askQuick').innerHTML = (ASK.line ? QUICK_LINE : QUICK_ALL).map(q => '<button type=\"button\">' + esc(q) + '</button>').join('');",
        "  $('#askQuick').innerHTML = (ASK.line ? QUICK_LINE : QUICK_ALL).map(q => '<button type=\"button\">' + esc(q) + '</button>').join('');\n" \
        "  const tierNow = TIERS.find(x => x[0] === ASK.tier);\n" \
        "  $('#askTier').innerHTML = '<span>回答档位</span><span class=\"tier-seg\" role=\"radiogroup\" aria-label=\"回答档位\">' +\n" \
        "    TIERS.map(x => '<button type=\"button\" role=\"radio\" data-tier=\"' + x[0] + '\" aria-checked=\"' + (x[0] === ASK.tier) + '\">' + x[1] + '</button>').join('') +\n" \
        "    '</span><span class=\"hint\">' + tierNow[2] + '</span>';")

# wire the switch
rep!(t, "  $('#askQuick').onclick = e => { const b = e.target.closest('button'); if (b) sendAsk(b.textContent); };",
        "  $('#askQuick').onclick = e => { const b = e.target.closest('button'); if (b) sendAsk(b.textContent); };\n" \
        "  $('#askTier').onclick = e => { const b = e.target.closest('button[data-tier]'); if (!b) return; ASK.tier = b.dataset.tier; ls.set('tier', ASK.tier); renderAskForm(); };")

# send with the chosen tier, remember what answered
rep!(t, "  const am = {role: 'assistant', content: '', t: ''};",
        "  const am = {role: 'assistant', content: '', t: '', tierAsked: ASK.tier};")
rep!(t, "const r = await ASK.sample(turns, {cache: false, signal: ctl.signal, onText:",
        "const r = await ASK.sample(turns, {cache: false, modelTier: am.tierAsked, signal: ctl.signal, onText:")
rep!(t, "    am.content = r.text;\n", "    am.content = r.text;\n    am.tier = r.modelTierApplied || am.tierAsked;\n")

# show which tier answered (thread + notebook + export)
rep!(t, "function renderThread(){", <<~'JS'.chomp)
function tierNote(a){
  if (!a || !a.tier || !TIER_CN[a.tier]) return '';
  const s = a.tierAsked && a.tierAsked !== a.tier && TIER_CN[a.tierAsked]
    ? '你选了「' + TIER_CN[a.tierAsked] + '」，这次由「' + TIER_CN[a.tier] + '」档回答'
    : '由「' + TIER_CN[a.tier] + '」档回答';
  return '<p class="tier-note">' + s + '</p>';
}
function renderThread(){
JS
rep!(t, "      (m.note ? '<p class=\"note\">' + esc(m.note) + '</p>' : '') + '</div>';",
        "      (m.note ? '<p class=\"note\">' + esc(m.note) + '</p>' : '') + tierNote(m) + '</div>';")
rep!(t, "(x.a && x.a.note ? '<p class=\"note\">' + esc(x.a.note) + '</p>' : '') + '</div>' +",
        "(x.a && x.a.note ? '<p class=\"note\">' + esc(x.a.note) + '</p>' : '') + tierNote(x.a) + '</div>' +")
rep!(t, "    lines.push('', x.a && x.a.content ? x.a.content.trim() : '（这次没有得到回答）');",
        "    lines.push('', x.a && x.a.content ? x.a.content.trim() : '（这次没有得到回答）');\n" \
        "    if (x.a && x.a.tier && TIER_CN[x.a.tier]) lines.push('', '*由「' + TIER_CN[x.a.tier] + '」档回答*');")

File.write("template.html", t)
puts "patched"
