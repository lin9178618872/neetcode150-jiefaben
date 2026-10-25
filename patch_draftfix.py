"""v164 a card's old draft (the user, on a 宝宝题 box still showing `def came_before(names, people)` — the pre-v149 baby's
function: 「你这些宝宝题跟热身小题之前没修改前的痕迹还没删啊」): the answer box keeps what was typed in this browser (ls
'<key><id>'), and the 🍼 / 🧩 cards were rewritten since, so some boxes still held a draft for the old question. Every card's
answer defines its own function / class m.fn; a saved draft that defines neither is from the card's earlier version: it is
dropped (and forgotten), and the box starts from the new question's beginning."""
t = open('template.html', encoding='utf-8').read()

def sub(a, b, n=1):
    global t
    assert t.count(a) == n, (t.count(a), a[:90])
    t = t.replace(a, b)

sub("  saved = ls.get(L.key + p.id, null);\n", r"""  saved = ls.get(L.key + p.id, null);
  if (typeof saved === 'string' && m.fn && !new RegExp('(def|class)\\s+' + String(m.fn).replace(/\W/g, '') + '\\b').test(saved)) {
    saved = null; ls.set(L.key + p.id, null);                          // v164: written for the card's old question — gone
  }
""")
open('template.html', 'w', encoding='utf-8').write(t)
print('patched template.html (old drafts of rewritten cards dropped)')
