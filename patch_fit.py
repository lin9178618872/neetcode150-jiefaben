"""画面放得下: every animation window is sized for its biggest step and shrinks the picture when it would need scrolling
(code: vivid_fit.js; used by vivid_render.js, vivid_play.js, vivid_line.js, vivid_tyanim.js). Run last."""
t = open('template.html', encoding='utf-8').read()
a = "function buildSteps(s){"
assert t.count(a) == 1
t = t.replace(a, open('vivid_fit.js', encoding='utf-8').read() + a)
open('template.html', 'w', encoding='utf-8').write(t)
print('patched 画面放得下; template bytes', len(t.encode('utf-8')))
