"""v100: the user's code comments are taken out in build.rb (a comment line becomes an empty line, so line numbers stay);
several empty lines in a row then show as one small gap, in 我的解法 and in the cards' answers. Run last."""
t = open('template.html', encoding='utf-8').read()

def sub(a, b):
    global t
    assert t.count(a) == 1, (t.count(a), a[:80])
    t = t.replace(a, b)

sub(".xl-gap{height:10px}", ".xl-gap{height:10px}.xl-gap+.xl-gap{display:none}")
a = "      const ex = m.ex[i] || '';\n      const mk = m.marks && m.marks[i + 1];\n"
sub(a, "      if (!ln.trim() && !m.ex[i]) return '<div class=\"xl-gap\"></div>';   // an empty line (or a comment taken out)\n" + a)
open('template.html', 'w', encoding='utf-8').write(t)
print('patched no-comment gaps')
