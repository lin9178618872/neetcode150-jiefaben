"""🔗 知识点还在哪些题用到 (v79, the user asked: for this problem, which problems of the site use the knowledge points it teaches):
every 🆕 explanation ends with the other problems of all three 题单 that use the point (by 题单 in course order, 🆕 on the one
that teaches it, review-status dots), and a 知识点 row under the problem's tags (below 大厂考频) sums up the points of all its
cards — 🆕 first taught here / 📚 前面学过 / 基础写法 — chips with how many other problems use each, a chip opens the same
explanation; 哪些题也用到 is folded and remembered. Code: vivid_kpuse.js + vivid_kpuse.css; data: p.kp (no new data).
Run after patch_freq.py."""
t = open('template.html', encoding='utf-8').read()

def sub(a, b):
    global t
    assert t.count(a) == 1, (t.count(a), a[:80])
    t = t.replace(a, b)

sub("function buildSteps(s){", open('vivid_kpuse.js', encoding='utf-8').read() + "function buildSteps(s){")
sub("/* ---------- 右边的解析：荧光笔底色 ---------- */\n", open('vivid_kpuse.css', encoding='utf-8').read() + "/* ---------- 右边的解析：荧光笔底色 ---------- */\n")
sub("""      : fp ? '<p class="kp-from"><b>第一次见到是在：</b>' + kpLink(fp.id, first[1], false) + '</p>' : '') +
  '</div>';""", """      : fp ? '<p class="kp-from"><b>第一次见到是在：</b>' + kpLink(fp.id, first[1], false) + '</p>' : '') +
    kpUsersHTML(p, key) +
  '</div>';""")
sub("      fqHTML(p) +\n      tiyiHTML(p) +", "      fqHTML(p) +\n      kpuHTML(p) +\n      tiyiHTML(p) +")
sub("  if (kind === 'fq') return fqParts(btn);", "  if (kind === 'fq') return fqParts(btn);\n  if (kind === 'kpu') return kpuParts(btn);")
open('template.html', 'w', encoding='utf-8').write(t)
print('patched 🔗 知识点还在哪些题用到; template bytes', len(t.encode('utf-8')))
