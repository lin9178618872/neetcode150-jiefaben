"""v88: the user asked for code and explanations 左右两边 (their screenshot: 我的解法 with each explanation under its line, a code box
under 640px wide). Code on the left, explanation on the right now down to a 360px-wide code box (手机版 and a 900px window give 420–430px) (it was 641px; the 🍼/🧩/🔀 cards'
answers 481px); only a box narrower than that (a phone held upright) keeps one under the other. Run after patch_tymove.py (last)."""
t = open('template.html', encoding='utf-8').read()

def sub(a, b):
    global t
    assert t.count(a) == 1, (t.count(a), a[:80])
    t = t.replace(a, b)

sub("""@container (max-width:640px){
  .xl-row{grid-template-columns:2.2em minmax(0,1fr);column-gap:10px;padding-right:12px}
  .xl-ex{grid-column:2;margin:3px 0 4px;padding-left:10px;border-left:2px solid var(--line)}
  .idea{padding-inline:14px}
}""", """@container (max-width:640px){.idea{padding-inline:14px}}
/* 360–640px: still left and right, the two columns half and half and a little closer */
@container (min-width:360px) and (max-width:640px){
  .xl-row{grid-template-columns:2.2em minmax(0,1fr) minmax(0,1fr);column-gap:12px;padding-right:12px}
}
@container (max-width:359px){
  .xl-row{grid-template-columns:2.2em minmax(0,1fr);column-gap:10px;padding-right:12px}
  .xl-ex{grid-column:2;margin:3px 0 4px;padding-left:10px;border-left:2px solid var(--line)}
}""")
sub("@container (min-width:481px){\n  .mini-xl .xl-row{", "@container (min-width:360px){\n  .mini-xl .xl-row{")
sub("@container (max-width:480px){.mini-xl .xl-row{grid-template-columns:2.2em minmax(0,1fr)}}",
    "@container (max-width:359px){.mini-xl .xl-row{grid-template-columns:2.2em minmax(0,1fr)}}")
open('template.html', 'w', encoding='utf-8').write(t)
print('code | explanation side by side down to 360px; template bytes', len(t.encode('utf-8')))
