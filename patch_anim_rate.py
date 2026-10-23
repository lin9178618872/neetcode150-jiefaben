src = open('template.html', encoding='utf-8').read()
subs = [
    ("const ANIM = {on: false, i: 0, playing: false, timer: null, rate: Number(ls.get('animRate', 1)) || 1, tr: null, order: []};",
     "// animations default to 0.5×; the storage keys end in 2 so a speed saved under the old 1× default doesn't override it\n"
     "const ANIM = {on: false, i: 0, playing: false, timer: null, rate: Number(ls.get('animRate2', 0.5)) || 0.5, tr: null, order: []};"),
    ("$('#anRate').onchange = e => { ANIM.rate = Number(e.target.value) || 1; ls.set('animRate', ANIM.rate); };",
     "$('#anRate').onchange = e => { ANIM.rate = Number(e.target.value) || 0.5; ls.set('animRate2', ANIM.rate); };"),
    ("BP.rate = Number(e.target.value) || 1; ls.set('bsRate', BP.rate);",
     "BP.rate = Number(e.target.value) || 0.5; ls.set('bsRate2', BP.rate);"),
    ("const BP = {key: null, i: 0, playing: false, timer: null, rate: Number(ls.get('bsRate', 1)) || 1};",
     "const BP = {key: null, i: 0, playing: false, timer: null, rate: Number(ls.get('bsRate2', 0.5)) || 0.5};"),
]
for a, b in subs:
    assert src.count(a) == 1, a
    src = src.replace(a, b)
open('template.html', 'w', encoding='utf-8').write(src)
print('patched', len(subs))
