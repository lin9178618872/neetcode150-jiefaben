"""Video links beside each problem and each 入门基础 chapter / section (data: videos/videos.json). Run after the vivid patches."""
t = open('template.html', encoding='utf-8').read()

def sub(a, b):
    global t
    assert t.count(a) == 1, a[:80]
    t = t.replace(a, b)

# data
sub('<script type="application/json" id="nc-pats">__PATS__</script>\n',
    '<script type="application/json" id="nc-pats">__PATS__</script>\n<script type="application/json" id="nc-videos">__VIDEOS__</script>\n')
sub("const PATS = JSON.parse(document.getElementById('nc-pats').textContent || '{}');",
    "const PATS = JSON.parse(document.getElementById('nc-pats').textContent || '{}');\n"
    "const VIDS = Object.assign({v: {}, topic: {}, prob: {}, mod: {}}, JSON.parse(document.getElementById('nc-videos').textContent || '{}'));")

# the chips
sub("function modHTML(m, i){", r"""/* ---------- 视频讲解: every link comes from videos/videos.json (代码随想录's own repo, NeetCode's data, or checked by hand) ---------- */
function vidChip(k){
  const v = VIDS.v[k];
  if (!v) return '';
  const bili = v.u.indexOf('bilibili.com') >= 0;
  return '<span class="vitem"><a class="vchip' + (v.zh ? '' : ' en') + '" href="' + esc(v.u) + '" target="_blank" rel="noopener" title="' + esc(v.t + ' · ' + v.by + (v.zh ? '' : '（英文）')) + '">' +
    '<span class="vsrc">' + (bili ? 'B站' : 'YouTube') + '</span><span class="vt">' + esc(v.t) + '</span>' +
    '<span class="vby">' + esc(v.by) + (v.zh ? '' : ' · 英文') + '</span></a>' +
    (v.n ? '<button type="button" class="vnote-btn" data-k="' + esc(k) + '" aria-expanded="false" title="看这个视频的小学生笔记">📝 笔记</button>' : '') + '</span>';
}
/** the notes of the chips in one row, folded until their 📝 button is pressed */
function vnotesHTML(keys){
  return keys.map(k => {
    const v = VIDS.v[k], n = v && v.n;
    if (!n) return '';
    return '<div class="vnote" data-k="' + esc(k) + '" hidden>' +
      '<div class="vn-h"><b>📝 ' + esc(v.t) + '</b></div>' +
      '<p class="vn-sum">' + esc(n.s) + '</p>' +
      '<ul class="vn-pts">' + n.p.map(x => '<li>' + esc(x) + '</li>').join('') + '</ul>' +
      (n.x ? '<p class="vn-ex"><span class="tag">例子</span>' + esc(n.x) + '</p>' : '') +
      (n.t ? '<p class="vn-tip"><span class="tag">提醒</span>' + esc(n.t) + '</p>' : '') +
      '<p class="vn-src">' + esc(n.from) + '（我们没法看视频本身，这份笔记只写材料里有的内容）</p></div>';
  }).join('');
}
if (typeof document !== 'undefined') document.addEventListener('click', e => {
  const b = e.target.closest && e.target.closest('.vnote-btn');
  if (!b) return;
  const box = b.closest('.vids'), note = box && box.querySelector('.vnote[data-k="' + CSS.escape(b.dataset.k) + '"]');
  if (!note) return;
  const open = note.hidden;
  box.querySelectorAll('.vnote').forEach(x => { x.hidden = true; });
  box.querySelectorAll('.vnote-btn').forEach(x => { x.setAttribute('aria-expanded', 'false'); });
  note.hidden = !open;
  b.setAttribute('aria-expanded', String(open));
});
function searchChip(q, label){
  return '<a class="vchip q" href="https://search.bilibili.com/all?keyword=' + encodeURIComponent(q) + '" target="_blank" rel="noopener" title="在 B 站搜索「' + esc(q) + '」">' +
    '<span class="vsrc">B站搜</span><span class="vt">' + esc(label) + '</span></a>';
}
function vidsHTML(p){
  const e = VIDS.prob[p.id];
  if (!e) return '';
  const own = (e.v || []).map(vidChip).join('') + (e.q ? searchChip(e.q, '搜这道题的中文讲解') : '');
  const tp = VIDS.topic[e.t];
  const mine = new Set((e.v || []).map(k => VIDS.v[k] && VIDS.v[k].u));      // do not show this problem's own video twice
  const tv = tp ? (tp.v || []).filter(k => VIDS.v[k] && !mine.has(VIDS.v[k].u)).slice(0, 3).map(vidChip).join('') + (tp.q ? searchChip(tp.q, '搜「' + tp.name + '」入门讲解') : '') : '';
  const topicKeys = tp ? (tp.v || []).filter(k => VIDS.v[k] && !mine.has(VIDS.v[k].u)).slice(0, 3) : [];
  return '<div class="vids">' +
    (own ? '<div class="vrow"><span class="vlbl">📺 这道题</span><div class="vlist">' + own + '</div></div>' : '') +
    (tv ? '<div class="vrow"><span class="vlbl">📚 ' + esc(tp.name) + '入门</span><div class="vlist">' + tv + '</div></div>' : '') +
    vnotesHTML((e.v || []).concat(topicKeys)) +
  '</div>';
}
function modVidsHTML(m){
  const e = VIDS.mod[m.id];
  return e && e.v.length ? '<div class="vids"><div class="vrow"><span class="vlbl">📺 看视频学这一章</span><div class="vlist">' + e.v.map(vidChip).join('') + '</div></div>' + vnotesHTML(e.v) + '</div>' : '';
}
function secVidsHTML(mid, si){
  const e = VIDS.mod[mid], ks = e && e.sec[String(si)];
  return ks && ks.length ? '<div class="vids sec"><div class="vrow"><span class="vlbl">📺 这一节的视频</span><div class="vlist">' + ks.map(vidChip).join('') + '</div></div>' + vnotesHTML(ks) + '</div>' : '';
}
function modHTML(m, i){""")

# problem page: under the row of links
sub("""        (p.slug ? '<a href="https://leetcode.cn/problems/' + esc(p.slug) + '/" target="_blank" rel="noopener">力扣中文 ↗</a>' : '') + '</span>' +
      '</div>' +
      (p.rec ?""",
    """        (p.slug ? '<a href="https://leetcode.cn/problems/' + esc(p.slug) + '/" target="_blank" rel="noopener">力扣中文 ↗</a>' : '') + '</span>' +
      '</div>' +
      vidsHTML(p) +
      (p.rec ?""")

# 入门基础: under the chapter title, and under each section title
sub("""    (m.why ? '<p class="bs-why">' + fmtEx(m.why) + '</p>' : '') +
    (m.sections || []).map((s, si) =>
      '<div class="bs-sec"><h4>' + esc(s.h) + '</h4>' + mdText(s.body)""",
    """    (m.why ? '<p class="bs-why">' + fmtEx(m.why) + '</p>' : '') +
    modVidsHTML(m) +
    (m.sections || []).map((s, si) =>
      '<div class="bs-sec"><h4>' + esc(s.h) + '</h4>' + secVidsHTML(m.id, si) + mdText(s.body)""")

# colours: the two sites' own colours, as tokens
sub("  --hl:#FFE45C;\n", "  --hl:#FFE45C;\n  --bili:#D6406E;\n  --yt:#CC2B2B;\n")
css = """/* ---------- 视频讲解 ---------- */
.vids{display:grid;gap:6px;margin-top:10px}
.vids.sec{margin-top:0}
.vrow{display:flex;flex-wrap:wrap;align-items:flex-start;gap:6px 10px}
.vlbl{flex:none;min-width:92px;font:600 12px/26px var(--sans);color:var(--muted)}
.vlist{display:flex;flex-wrap:wrap;gap:6px;flex:1 1 260px;min-width:0}
.vchip{display:inline-flex;align-items:center;gap:6px;max-width:100%;height:26px;padding:0 10px 0 3px;border:1px solid var(--line);border-radius:99px;background:var(--surface);color:var(--ink);text-decoration:none;font-size:12.5px}
.vchip:hover{border-color:var(--accent);background:var(--accent-soft)}
.vsrc{flex:none;font:700 10.5px/1 var(--sans);letter-spacing:.02em;padding:4px 7px;border-radius:99px;color:#fff;background:var(--bili)}
.vchip.en .vsrc{background:var(--yt)}
.vchip.q .vsrc{background:var(--muted)}
.vchip.q{border-style:dashed}
.vt{min-width:0;overflow:hidden;white-space:nowrap;text-overflow:ellipsis;max-width:24em}
.vby{flex:none;color:var(--faint);font-size:11.5px}
@media (max-width:640px){.vt{max-width:13em}.vby{display:none}}
.vitem{display:inline-flex;align-items:center;gap:3px;max-width:100%;min-width:0}
.vnote-btn{flex:none;height:24px;padding:0 8px;border:1px solid var(--line);border-radius:99px;background:var(--surface-2);color:var(--muted);font:600 11.5px/1 var(--sans);cursor:pointer}
.vnote-btn:hover,.vnote-btn[aria-expanded="true"]{border-color:var(--accent);color:var(--accent);background:var(--accent-soft)}
.vnote{display:grid;gap:6px;padding:10px 14px;border:1px solid var(--line);border-left:3px solid var(--accent);border-radius:4px 10px 10px 4px;background:var(--surface-2);font-size:13.5px;line-height:1.7}
.vnote[hidden]{display:none}
.vn-h b{font:600 13px/1.4 var(--sans);color:var(--ink)}
.vn-sum{margin:0;font-weight:600;color:var(--ink)}
.vn-pts{margin:0;padding-left:1.3em;display:grid;gap:2px}
.vn-ex,.vn-tip{margin:0;color:var(--muted)}
.vn-ex .tag,.vn-tip .tag{margin-right:6px;font:600 11px/1 var(--sans);color:var(--accent);background:var(--accent-soft);border-radius:4px;padding:3px 6px;vertical-align:1px}
.vn-src{margin:0;font-size:11.5px;color:var(--faint)}
"""
sub("/* ---------- 生动版动画 ---------- */\n", css + "/* ---------- 生动版动画 ---------- */\n")
open('template.html', 'w', encoding='utf-8').write(t)
print('patched videos; template bytes', len(t.encode('utf-8')))
