# One-off patch: under each key line, the other problems that use the same trick (and why they count as similar)
t = File.read("template.html", encoding: "utf-8")
def rep!(t, a, b)
  raise "not found: #{a[0, 90]}" unless t.include?(a)
  t.sub!(a) { b }
end

rep!(t, %q{<script type="application/json" id="nc-basics-traces">__BTRACES__</script>},
        %q{<script type="application/json" id="nc-basics-traces">__BTRACES__</script>} + "\n" +
        %q{<script type="application/json" id="nc-pats">__PATS__</script>})
rep!(t, "const DATA = JSON.parse(document.getElementById('nc-data').textContent);\n",
        "const DATA = JSON.parse(document.getElementById('nc-data').textContent);\n" \
        "const PATS = JSON.parse(document.getElementById('nc-pats').textContent || '{}');\n")

CSS = <<'CSS'
.ksim{margin:2px 0 0 12px;padding:6px 10px 8px;border-left:2px dashed var(--key-line);font-size:12.5px;line-height:1.55;color:var(--muted)}
.ksim>summary{display:flex;flex-wrap:wrap;align-items:baseline;gap:2px 10px;cursor:pointer;list-style:none;width:auto}
.ksim>summary::-webkit-details-marker{display:none}
.ksim>summary::before{content:'▸';color:var(--key);font-size:11px;margin-right:-4px}
.ksim[open]>summary::before{content:'▾'}
.ksim-tag{font:600 12.5px/1.5 var(--sans);color:var(--key)}
.ksim-cnt{font-size:12px;color:var(--faint)}
.ksim-why{margin:6px 0 6px;color:var(--ink)}
.ksim-why b{color:var(--key);font-weight:600}
.ksim-list{list-style:none;margin:0;padding:0;display:grid;gap:7px}
.ksim-list li{display:grid;gap:1px}
.ksim-go{display:flex;flex-wrap:wrap;align-items:baseline;gap:1px 10px;color:var(--ink);text-decoration:none;border-radius:6px;padding:3px 6px;margin:0 -6px;background:var(--surface)}
.ksim-go:hover{box-shadow:0 0 0 1px var(--key-line)}
.ksim-q{font:600 12px/1.5 var(--sans);color:var(--accent)}
.ksim-go code{font:500 12px/1.5 var(--mono);white-space:pre-wrap;overflow-wrap:anywhere;min-width:0}
.ksim-role{color:var(--muted)}
.ksim-role b{font-weight:600;color:var(--faint)}
.ksim-more{margin-top:6px;border:1px solid var(--key-line);background:var(--surface);color:var(--key);font:600 11.5px/1 var(--sans);border-radius:6px;padding:5px 9px;cursor:pointer}
CSS
rep!(t, ".kb{display:inline-block;", CSS + ".kb{display:inline-block;")

HELPERS = <<'JS'
/* ---------- 同一招还出现在哪些题 ---------- */
let PAT_OCC = null, PENDING_KEY = null;
const SIM_OPEN = new Map(), SIM_ALL = new Set();
function patOcc(){
  if (PAT_OCC) return PAT_OCC;
  PAT_OCC = {};
  DATA.forEach((q, qi) => {
    const s = keySol(q); if (!s) return;
    const lines = s.c.split('\n');
    s.key.forEach((k, rank) => {
      if (k.p) (PAT_OCC[k.p] = PAT_OCC[k.p] || []).push({q: q, qi: qi, l: k.l, rank: rank, code: (lines[k.l - 1] || '').trim(), why: k.why || ''});
    });
  });
  return PAT_OCC;
}
function simHTML(p, k, i){
  const pat = k.p && PATS[k.p]; if (!pat) return '';
  const seen = new Set(), occ = [];
  (patOcc()[k.p] || []).filter(o => o.q !== p)
    .sort((a, b) => ((a.q.src === p.src ? 0 : 1) - (b.q.src === p.src ? 0 : 1)) || (a.rank - b.rank) || (a.qi - b.qi))
    .forEach(o => { if (!seen.has(o.q.id)) { seen.add(o.q.id); occ.push(o); } });
  if (!occ.length) return '';
  const key = p.id + ':' + k.l, open = SIM_OPEN.has(key) ? SIM_OPEN.get(key) : i === 0, all = SIM_ALL.has(key);
  const row = o => '<li><a class="ksim-go" href="#/' + esc(o.q.id) + '" data-id="' + esc(o.q.id) + '" data-l="' + o.l + '">' +
      '<span class="ksim-q">' + (o.q.n ? o.q.n + '. ' : '') + esc(o.q.name) + '</span><code>' + hlLine(o.code, 'py') + '</code></a>' +
      '<span class="ksim-role"><b>在那题：</b>' + fmtEx(o.why) + '</span></li>';
  return '<details class="ksim" data-k="' + esc(key) + '"' + (open ? ' open' : '') + '>' +
    '<summary><span class="ksim-tag">↻ 同一招：' + esc(pat.name) + '</span><span class="ksim-cnt">还用在 ' + occ.length + ' 道题</span></summary>' +
    '<p class="ksim-why"><b>为什么类似：</b>' + esc(pat.desc) + '</p>' +
    '<ul class="ksim-list">' + (all ? occ : occ.slice(0, 4)).map(row).join('') + '</ul>' +
    (occ.length > 4 ? '<button type="button" class="ksim-more" data-k="' + esc(key) + '">' + (all ? '收起' : '再看 ' + (occ.length - 4) + ' 道') + '</button>' : '') +
  '</details>';
}
function toggleSimAll(btn){
  const key = btn.dataset.k, box = btn.closest('.ksim');
  if (SIM_ALL.has(key)) SIM_ALL.delete(key); else SIM_ALL.add(key);
  const p = curP(), s = solsFor(p)[S.sol], n = +key.slice(key.lastIndexOf(':') + 1);
  const i = (s.key || []).findIndex(x => x.l === n); if (i < 0 || !box) return;
  SIM_OPEN.set(key, true);
  box.outerHTML = simHTML(p, s.key[i], i);
  wireSim();
}
function wireSim(){
  document.querySelectorAll('#codeBody details.ksim').forEach(d => { d.ontoggle = () => SIM_OPEN.set(d.dataset.k, d.open); });
}
JS
rep!(t, "function goKeyLine(n){", HELPERS + "function goKeyLine(n){")

# each key line in the card gets its 同一招 block
rep!(t, "          '<p class=\"keyc-why\">' + fmtEx(k.why) + '</p></li>';",
        "          '<p class=\"keyc-why\">' + fmtEx(k.why) + '</p>' + simHTML(p, k, i) + '</li>';")

# clicks: jump to the other problem (and flash its line), or show all
rep!(t, "    const kg = e.target.closest('.keyc-go'); if (kg) { goKeyLine(+kg.dataset.line); return; }\n",
        "    const kg = e.target.closest('.keyc-go'); if (kg) { goKeyLine(+kg.dataset.line); return; }\n" \
        "    const sg = e.target.closest('.ksim-go'); if (sg) { PENDING_KEY = {id: sg.dataset.id, l: +sg.dataset.l}; return; }\n" \
        "    const sm = e.target.closest('.ksim-more'); if (sm) { toggleSimAll(sm); return; }\n")
rep!(t, "  const kc = $('#keyCat'); if (kc) kc.ontoggle = () => ls.set('keyCat', kc.open);\n",
        "  const kc = $('#keyCat'); if (kc) kc.ontoggle = () => ls.set('keyCat', kc.open);\n" \
        "  wireSim();\n" \
        "  if (PENDING_KEY && PENDING_KEY.id === S.cur) { const n = PENDING_KEY.l; PENDING_KEY = null; setTimeout(() => goKeyLine(n), 120); }\n")

File.write("template.html", t)
puts "patched: #{t.bytesize} bytes"
