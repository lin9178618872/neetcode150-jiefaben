"""🔍 从宝宝题到热身小题 and 🔍 从热身小题到原题 on every 热身小题 card: a button beside 🎬 / 🪜 opens a table with the two answers side by
side — what stayed the same, what changed (the changed words marked), what is new, what was taken out — and a short 小学生
note for every change (code: vivid_b2m.js + vivid_b2m.css, data: p.mini.b2m from tiyi/b2m, p.mini.m2s from tiyi/m2s). Run after patch_vary.py."""
t = open('template.html', encoding='utf-8').read()

def sub(a, b):
    global t
    assert t.count(a) == 1, (t.count(a), a[:80])
    t = t.replace(a, b)

sub("function buildSteps(s){", open('vivid_b2m.js', encoding='utf-8').read() + "function buildSteps(s){")
a = """      (m.evo && evoSol(p) ? '<button type="button" class="mini-b" data-mini="evo" aria-expanded="false" title="热身小题的答案，一步一步怎么长成原题的解法">🪜 怎么变成原题</button>' : '') +"""
sub(a, """      (lv === 'mini' && m.b2m && p.baby ? '<button type="button" class="mini-b" data-mini="b2m" aria-expanded="false" title="和宝宝题的答案一行一行对着看：哪里一样、哪里改了、哪里是新加的">🔍 和宝宝题比</button>' : '') +
      (lv === 'mini' && m.m2s && evoSol(p) ? '<button type="button" class="mini-b" data-mini="m2s" aria-expanded="false" title="和原题的解法一行一行对着看：哪里一样、哪里改了、哪里是新加的">🔍 和原题比</button>' : '') +\n""" + a)
sub("    (lv === 'mini' ? evoHTML(p) : '') +", "    (lv === 'mini' ? b2mHTML(p, 'b2m') + b2mHTML(p, 'm2s') + evoHTML(p) : '') +")
sub("  if (kind === 'mini-evo') return evoParts(btn);", "  if (kind === 'mini-evo') return evoParts(btn);\n  if (kind === 'mini-b2m') return b2mParts(btn);")
sub("/* ---------- 右边的解析：荧光笔底色 ---------- */\n", open('vivid_b2m.css', encoding='utf-8').read() + "/* ---------- 右边的解析：荧光笔底色 ---------- */\n")
open('template.html', 'w', encoding='utf-8').write(t)
print('patched 宝宝题→热身小题; template bytes', len(t.encode('utf-8')))
