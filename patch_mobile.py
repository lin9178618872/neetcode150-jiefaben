"""📱 手机版: the same page laid out for a phone (code: vivid_mobile.js + vivid_mobile.css). Run last (after patch_evo.py)."""
t = open('template.html', encoding='utf-8').read()

def sub(a, b, n=1):
    global t
    assert t.count(a) == n, (t.count(a), a[:80])
    t = t.replace(a, b)

# 手机版 uses the one-column layout on any screen (before the module goes in: isNarrow() itself asks the screen)
sub("window.matchMedia('(max-width:860px)').matches", "isNarrow()", 5)
sub("function buildSteps(s){", open('vivid_mobile.js', encoding='utf-8').read() + "function buildSteps(s){")
# the bars follow the page
sub("}\nwindow.addEventListener('hashchange', route);", "  mobBars();\n}\nwindow.addEventListener('hashchange', route);")
sub("renderListSw();\nrenderProgress();\nroute();", "renderListSw();\nrenderProgress();\nmobInit();\nroute();")
# 运行动画 opens over the whole screen on a phone, with the line about to run and its explanation shown
sub("  ANIM.card = ls.get('animCard', false) === true;", "  ANIM.card = MOB.on || ls.get('animCard', false) === true;")
sub("""  const before = !el.hidden && ANIM.shown === tr && Math.abs(ANIM.i - ANIM.lastI) === 1 ? flipSnap(el) : null;   // only one step apart: slide
  el.hidden = false;""", """  const before = !el.hidden && ANIM.shown === tr && Math.abs(ANIM.i - ANIM.lastI) === 1 ? flipSnap(el) : null;   // only one step apart: slide
  el.hidden = false;
  el.classList.toggle('asheet', !!MOB.on);
  document.documentElement.classList.toggle('asheet-open', !!MOB.on);""")
sub("""  const el = $('#anim'); if (el) { el.hidden = true; el.innerHTML = ''; }
  const b = $('#animBtn'); if (b) b.textContent = '▶ 运行动画';""", """  const el = $('#anim'); if (el) { el.hidden = true; el.innerHTML = ''; el.classList.remove('asheet'); }
  document.documentElement.classList.remove('asheet-open');
  const b = $('#animBtn'); if (b) b.textContent = '▶ 运行动画';""")
sub("""  stopMotion(el);
  el.hidden = false;
  animLayout(true);
  const mine = PF.key === PLAY.steps""", """  stopMotion(el);
  el.hidden = false;
  el.classList.remove('asheet');
  animLayout(true);
  const mine = PF.key === PLAY.steps""")
sub("/* ---------- 右边的解析：荧光笔底色 ---------- */\n", open('vivid_mobile.css', encoding='utf-8').read() + "/* ---------- 右边的解析：荧光笔底色 ---------- */\n")
open('template.html', 'w', encoding='utf-8').write(t)
print('patched 手机版; template bytes', len(t.encode('utf-8')))
