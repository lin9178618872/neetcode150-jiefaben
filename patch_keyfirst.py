"""v104: ⭐ 先看关键的几行 above the 🍼 card (vivid_keyfirst.js), from the solution's ★ lines. Run after patch_sum2.py (last)."""
t = open('template.html', encoding='utf-8').read()

def sub(a, b):
    global t
    assert t.count(a) == 1, (t.count(a), a[:80])
    t = t.replace(a, b)

sub("/* ---------- 同一招还出现在哪些题 ---------- */", open('vivid_keyfirst.js', encoding='utf-8').read() + open('vivid_kfanim.js', encoding='utf-8').read() + open('vivid_kfformula.js', encoding='utf-8').read() + "/* ---------- 同一招还出现在哪些题 ---------- */")
sub("    '</div>' +\n    miniHTML(p, 'baby') +", "    '</div>' +\n    keyFirstHTML(p) +\n    miniHTML(p, 'baby') +")
sub("  if (kind === 's2sum') return s2sumParts(btn);", "  if (kind === 's2sum') return s2sumParts(btn);\n  if (kind === 'keyf') return keyFirstParts(btn);")
# 🎬 in this box plays the ★ solution's line (not whichever tab is open below)
sub("lvOpen(+b.dataset.line, b, b.closest('.mini') ? lvCard(miniOf(curP(), b)) : null);",
    "lvOpen(+b.dataset.line, b, b.closest('.mini') ? lvCard(miniOf(curP(), b)) : b.closest('.keyfirst') ? keySol(curP()) : null);")
css = (".keyfirst{display:grid;gap:10px;padding:12px 16px 14px;border:1px solid var(--key-line);border-radius:14px;background:var(--key-soft)}"
  ".keyfirst>summary.kf-h{display:flex;flex-wrap:wrap;align-items:baseline;gap:6px 12px;cursor:pointer;list-style:none}"
  ".keyfirst>summary::-webkit-details-marker{display:none}"
  ".keyfirst>summary::before{content:'▸';color:var(--key);font-size:12px;margin-right:-4px}.keyfirst[open]>summary::before{content:'▾'}"
  ".kf-h .tag{font:600 12px/1 var(--sans);letter-spacing:.04em;color:var(--key-ink);background:var(--key);border-radius:4px;padding:5px 8px;white-space:nowrap}"
  ".kf-sub{font-size:13px;color:var(--muted)}"
  ".kf-body{display:grid;gap:10px;margin-top:8px}"
  ".kf-sum{margin:0;font-size:14.5px;line-height:1.75;color:var(--ink);font-weight:600}"
  ".kf-list{display:grid;gap:10px;margin:0;padding:0;list-style:none}"
  ".kf-it{display:grid;gap:6px;padding:10px 12px;border-radius:10px;background:var(--surface);border:1px solid var(--code-line)}"
  ".kf-code{display:flex;flex-wrap:wrap;align-items:center;gap:6px 10px;min-width:0}"
  ".kf-code pre{flex:1 1 260px;min-width:0;margin:0;padding:6px 10px;border-radius:6px;background:var(--code-bg);font:600 13.5px/1.6 var(--mono);white-space:pre-wrap;overflow-wrap:anywhere}"
  ".kf-n{font:500 12px/1 var(--mono);color:var(--faint)}"
  ".kf-code .lv-btn{opacity:.9}"
  ".kf-p{margin:0;font-size:14px;line-height:1.75;color:var(--ink)}.kf-l{color:var(--key);font-weight:700}"
  ".kf-p code,.kf-sum code{font:500 12.5px/1.4 var(--mono);background:var(--code-line);padding:1px 4px;border-radius:4px;overflow-wrap:anywhere}"
  ".kf-t.reading{background-image:linear-gradient(color-mix(in srgb,var(--hl) 60%,transparent),color-mix(in srgb,var(--hl) 60%,transparent));background-repeat:no-repeat;background-size:0% 100%;-webkit-box-decoration-break:slice;box-decoration-break:slice;animation:readSweep var(--rd,4s) linear var(--rdl,0ms) forwards}"
  ".kf-use{display:grid;gap:4px;padding:8px 10px;border-radius:8px;background:var(--surface-2);border-left:3px solid var(--accent)}.kf-l.u{color:var(--accent)}"
  ".kf-ex{display:grid;gap:4px;margin:2px 0 4px;min-width:0}.kf-ex pre{margin:0;padding:6px 10px;border-radius:6px;background:var(--code-bg);border:1px solid var(--code-line);font:13px/1.6 var(--mono);overflow-x:auto}"
  ".kf-ex .kf-exk{justify-self:start}.kf-exk{display:inline-block;margin-right:6px;padding:1px 6px;border-radius:4px;background:var(--accent-soft);color:var(--accent);font:600 11.5px/1.6 var(--sans);vertical-align:1px}"
  ".kf-out{display:flex;flex-wrap:wrap;align-items:baseline;gap:6px;font-size:12.5px;color:var(--muted)}.kf-out code{font:500 12.5px/1.5 var(--mono);color:var(--got);background:var(--code-line);padding:1px 6px;border-radius:4px;overflow-wrap:anywhere}"
  ".kf-steps{margin:2px 0 4px;font-size:13px}.kf-steps>summary{cursor:pointer;color:var(--accent);font-weight:600;width:max-content;max-width:100%}"
  ".kf-tr,.kf-ws{display:grid;gap:3px;margin:6px 0 0;padding:6px 8px 6px 28px;border-radius:6px;background:var(--surface);border:1px solid var(--code-line)}"
  ".kf-tr li{display:flex;flex-wrap:wrap;align-items:baseline;gap:4px 8px;line-height:1.6}.kf-tr li::marker{color:var(--faint);font-size:11px}"
  ".kf-ln{font:500 11px/1 var(--mono);color:var(--faint);min-width:1.4em}"
  ".kf-c{font:500 12.5px/1.5 var(--mono);white-space:pre-wrap;overflow-wrap:anywhere}"
  ".kf-again{font-size:11px;color:var(--faint)}"
  ".kf-to{display:flex;flex-wrap:wrap;gap:4px 6px;margin-left:auto}.kf-to::before{content:'→';color:var(--faint)}"
  ".kf-v{font:500 12px/1.5 var(--mono);background:var(--accent-soft);color:var(--ink);padding:0 5px;border-radius:4px;overflow-wrap:anywhere}"
  ".kf-pr code{font:500 12px/1.5 var(--mono);color:var(--got);background:var(--code-line);padding:0 5px;border-radius:4px}"
  ".kf-none{color:var(--faint);font-size:12px}.kf-cut{margin:4px 0 0;font-size:12px;color:var(--faint)}"
  ".kf-ws li{font-size:13.5px;line-height:1.7;color:var(--ink)}.kf-ws code{font:500 12px/1.4 var(--mono);background:var(--code-line);padding:1px 4px;border-radius:4px}"
  ".kfa-open,.kfw-play{justify-self:start;width:max-content;margin:2px 0;padding:3px 10px;border:1px solid var(--accent);border-radius:99px;background:var(--surface);color:var(--accent);font:600 12.5px/1.4 var(--sans);cursor:pointer}"
  ".kfa-open:hover,.kfw-play:hover{background:var(--accent-soft)}.kfw-play{display:block;margin-top:6px}"
  ".kfa{display:grid;gap:8px;padding:10px;border:1px solid var(--accent);border-radius:10px;background:var(--surface)}"
  ".kfa-bar{display:flex;flex-wrap:wrap;align-items:center;gap:6px}.kfa-bar button{padding:3px 10px;border:1px solid var(--line);border-radius:6px;background:var(--surface-2);color:var(--ink);font:600 12.5px/1.4 var(--sans);cursor:pointer}"
  ".kfa-bar .kfa-play{background:var(--accent);border-color:var(--accent);color:var(--accent-ink)}.kfa-bar button:disabled{opacity:.4;cursor:default}"
  ".kfa-pos{font:500 12px/1 var(--mono);color:var(--muted)}.kfa-rate{margin-left:auto;font-size:12px;color:var(--muted)}"
  ".kfa-main{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:10px}@container (max-width:560px){.kfa-main{grid-template-columns:1fr}}"
  ".keyfirst{container-type:inline-size}"
  ".kfa-code{margin:0;padding:6px 0;border-radius:6px;background:var(--code-bg);border:1px solid var(--code-line);font:13px/1.7 var(--mono);overflow-x:auto}"
  ".kfa-l{display:block;padding:0 10px 0 0;border-left:3px solid transparent;white-space:pre;transition:background .25s}.kfa-l i{display:inline-block;width:2.2em;padding-right:8px;text-align:right;color:var(--faint);font-style:normal}"
  ".kfa-l.done{background:color-mix(in srgb,var(--got) 10%,transparent)}.kfa-l.on{background:var(--accent-soft);border-left-color:var(--accent);font-weight:600}"
  ".kfa-side{display:grid;gap:8px;align-content:start;min-width:0}"
  ".kfa-vars{display:grid;gap:6px}.kfa-var{display:flex;flex-wrap:wrap;align-items:center;gap:6px;padding:4px 6px;border-radius:6px;transition:background .3s}.kfa-var.hot{background:color-mix(in srgb,var(--hl) 35%,transparent)}"
  ".kfa-n{font:700 12.5px/1.4 var(--mono);color:var(--accent);min-width:3em}"
  ".kfa-arr{display:inline-flex;flex-wrap:wrap;gap:3px}.kfa-grid{display:inline-grid;gap:3px}.kfa-row{display:flex;gap:3px}"
  ".kfa-cell{position:relative;display:inline-grid;place-items:center;min-width:2em;padding:3px 6px 10px;border:1px solid var(--line);border-radius:5px;background:var(--surface);font:500 12.5px/1.2 var(--mono);color:var(--ink);transition:background .3s,transform .3s}"
  ".kfa-grid .kfa-cell{padding:3px 6px}.kfa-cell i{position:absolute;bottom:1px;left:0;right:0;text-align:center;font:400 9px/1 var(--mono);color:var(--faint);font-style:normal}"
  ".kfa-cell.hot{background:var(--hl);border-color:var(--key-line);transform:scale(1.08)}"
  ".kfa-kv{display:inline-flex;flex-direction:column;align-items:center;gap:1px}.kfa-kv b{font:500 10.5px/1 var(--mono);color:var(--muted)}.kfa-dict .kfa-cell{padding-bottom:3px}"
  ".kfa-txt{font:500 12.5px/1.4 var(--mono);color:var(--ink);overflow-wrap:anywhere}.kfa-txt.hot{background:var(--hl);border-radius:4px;padding:0 4px}"
  ".kfa-empty{font-size:12px;color:var(--faint)}"
  ".kfa-out{display:flex;flex-wrap:wrap;gap:6px;align-items:baseline;font-size:12px;color:var(--muted)}.kfa-out code{font:500 12.5px/1.5 var(--mono);color:var(--got);white-space:pre-wrap}"
  ".kfa-cap{margin:0;font-size:13.5px;line-height:1.7;color:var(--ink)}.kfa-cap code{font:500 12px/1.4 var(--mono);background:var(--code-line);padding:1px 4px;border-radius:4px;overflow-wrap:anywhere}"
  ".kf-ws.kfw-on li{opacity:.25;transition:opacity .4s,background .4s}.kf-ws.kfw-on li.seen{opacity:1}.kf-ws.kfw-on li.now{opacity:1;background:color-mix(in srgb,var(--hl) 45%,transparent);border-radius:4px}"
  ".kf-sim{margin-top:2px}"
  ".kf-more{border-top:1px dashed var(--code-line);padding-top:6px}.kf-more>summary{cursor:pointer;display:flex;flex-wrap:wrap;align-items:baseline;gap:2px 10px;color:var(--accent);font:600 13.5px/1.5 var(--sans);list-style:none}"
  ".kf-more>summary::-webkit-details-marker{display:none}.kf-more>summary::before{content:'▸';margin-right:-4px}.kf-more[open]>summary::before{content:'▾'}"
  ".kf-more-sub{font:400 12px/1.5 var(--sans);color:var(--faint)}.kf-more[open]>summary .kf-more-sub{display:none}@media (max-width:640px){.kf-more-sub{display:none}}.kf-more>.kf-use{margin-top:6px}"
  ".kf-fx{display:flex;flex-wrap:wrap;align-items:baseline;gap:4px 8px}.kf-fx code{font:700 14px/1.6 var(--mono);color:var(--ink);background:var(--surface-2);border:1px dashed var(--key-line);padding:2px 10px;border-radius:6px;overflow-wrap:anywhere}"
  ".kf-leg{font:500 12px/1.5 var(--mono);color:var(--muted)}"
  ".kf-from{margin:0;font-size:12px;color:var(--faint)}"
  "@media (max-width:640px){.keyfirst{padding:10px 12px 12px}}")
sub(".mini-evo[hidden]{display:none}", ".mini-evo[hidden]{display:none}" + css)
# 🔗 同一招 inside ⭐: 再看 N 道 re-draws the list from the ★ solution, not the open tab
sub("  const p = curP(), s = solsFor(p)[S.sol], n = +key.slice(key.lastIndexOf(':') + 1);\n  const i = (s.key || []).findIndex(x => x.l === n); if (i < 0 || !box) return;\n  SIM_OPEN.set(key, true);\n  box.outerHTML = simHTML(p, s.key[i], i);",
    "  const kf = !!(box && box.closest('.keyfirst')), p = curP(), s = kf ? keySol(p) : solsFor(p)[S.sol], n = +key.slice(key.lastIndexOf(':') + 1);\n  const i = (s.key || []).findIndex(x => x.l === n); if (i < 0 || !box) return;\n  SIM_OPEN.set(key, true);\n  box.outerHTML = kf ? kfSimHTML(p, s.key[i], i) : simHTML(p, s.key[i], i);")
# 📱 the phone's jump chips get 关键 (the ⭐ block), after 题意
sub("const MOB_SECS = [['题意', '#detail .title-block'], ['宝宝',", "const MOB_SECS = [['题意', '#detail .title-block'], ['关键', '#detail .keyfirst'], ['宝宝',")
# the usage text (s.kx) is packed with the solution's other details, like its line explanations
sub("const NCZ_P = ['vary', 'mini', 'ti', 'baby', 'sum', 'exo'], NCZ_S = ['ex', 'tr', 'sk', 'idea'];",
    "const NCZ_P = ['vary', 'mini', 'ti', 'baby', 'sum', 'exo'], NCZ_S = ['ex', 'tr', 'sk', 'idea', 'kx'];")
open('template.html', 'w', encoding='utf-8').write(t)
print('patched ⭐ 先看关键的几行')
