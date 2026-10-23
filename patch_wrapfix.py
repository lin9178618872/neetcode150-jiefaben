"""v84: 「🌳 root 这棵树变了：[1,2,5,3,4,null,6,…]」 under the run animation was one unbreakable word (JSON without spaces), so a
tree changing in place (zt-flatten-binary-tree-to-linked-list) pushed the 播放讲解 window 117 px wider than its 400 px and a
scroll bar appeared for two steps (the window jumped 15 px). With a space after each comma the list wraps.
Run after patch_lazy.py (last)."""
t = open('template.html', encoding='utf-8').read()

def sub(a, b):
    global t
    assert t.count(a) == 1, (t.count(a), a[:80])
    t = t.replace(a, b)

sub("' 这棵树变了：' + I(JSON.stringify(newV.v))", "' 这棵树变了：' + I(JSON.stringify(newV.v).replace(/,/g, ', '))")
open('template.html', 'w', encoding='utf-8').write(t)
print('patched the tree-change sentence (wraps); template bytes', len(t.encode('utf-8')))
