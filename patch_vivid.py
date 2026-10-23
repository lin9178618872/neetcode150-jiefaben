"""Swap in the 生动版 animation: new value pictures + motion (vivid_values.js), new renderAnim / bpPaint (vivid_render.js), CSS (vivid_anim.css)."""
import re
t = open('template.html', encoding='utf-8').read()
vals = open('vivid_values.js', encoding='utf-8').read()
parts = open('vivid_render.js', encoding='utf-8').read().split('//@@')
render = {p.split('\n', 1)[0].strip(): p.split('\n', 1)[1].rstrip() + '\n' for p in parts if p.strip()}
css = open('vivid_anim.css', encoding='utf-8').read()

def cut(src, start, end, new):
    i = src.index(start); j = src.index(end, i)
    assert src.count(start) == 1, start
    return src[:i] + new + src[j:]

# 1. value rendering .. up to renderAnim
t = cut(t, '/* value rendering */\n', 'function renderAnim(){', vals + '\n')
# 2. renderAnim itself
t = cut(t, 'function renderAnim(){', '\n/* ---------- 播放讲解 ---------- */', render['renderAnim'].rstrip('\n') + '\n')
# 3. bpPaint
t = cut(t, 'function bpPaint(){', 'function hlLine2(code){', render['bpPaint'])
# 4. animGo: the sliding ▶ in the code margin
a = """      followRow(row);
    }
  }
  renderAnim();"""
b = """      followRow(row);
    }
  }
  moveCursor(st.l > 0 ? document.querySelector('#codeBody .xl-row[data-line="' + st.l + '"]') : null, animDur(ANIM.rate) * 0.8);
  renderAnim();"""
assert t.count(a) == 1; t = t.replace(a, b)
# 4b. a new animation starts with a short step card again
a = """  ANIM.on = true; ANIM.tr = tr; ANIM.i = 0; ANIM.playing = true; ANIM.order = [];"""
b = """  ANIM.on = true; ANIM.tr = tr; ANIM.i = 0; ANIM.playing = false; ANIM.order = []; ANIM.cardH = 0;   // opens on step 1 and waits for 播放
  ANIM.card = ls.get('animCard', false) === true;   // the 即将执行 card is folded away unless asked for: the code on the left already follows"""
assert t.count(a) == 1; t = t.replace(a, b)
# 5. stopAnim: take the ▶ and the ✅/❌ away again
a = """  clearPlayMark();
  setScoped();
  animLayout(false);"""
b = """  clearPlayMark();
  moveCursor(null);
  markFlow($('#codeBody'), null, null);
  stopMotion($('#anim'));
  ANIM.shown = null;
  setScoped();
  animLayout(false);"""
assert t.count(a) == 1; t = t.replace(a, b)
# 6. basics: stop clears badges; copying a snippet must not copy a ✅ badge
a = """    box.querySelectorAll('.bl.on').forEach(el => el.classList.remove('on'));"""
b = """    box.querySelectorAll('.bl.on').forEach(el => el.classList.remove('on'));
    box.querySelectorAll('.br-badge').forEach(el => el.remove());"""
assert t.count(a) == 1; t = t.replace(a, b)
a = """  BP.key = null;
}"""
b = """  BP.key = null; BP.shown = null;
}"""
assert t.count(a) == 1; t = t.replace(a, b)
a = """      const pre = box && box.querySelector('pre');"""
b = """      const pre = box && box.querySelector('pre');
      if (pre) pre.querySelectorAll('.br-badge').forEach(el => el.remove());"""
assert t.count(a) == 1; t = t.replace(a, b)
# 7. CSS, right after the old animation styles
a = ".anim-empty{font-size:12.5px;color:var(--faint)}\n"
assert t.count(a) == 1; t = t.replace(a, a + css)
open('template.html', 'w', encoding='utf-8').write(t)
print('patched; template bytes', len(t.encode('utf-8')))
