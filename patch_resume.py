"""v99: 📍 接着上次 — the user asked the page to remember where they closed it and open there again. vivid_resume.js saves
{hash, scroll} in this browser; the boot opens it again when the address has no #place of its own. Run after
patch_varyorder.py (last)."""
t = open('template.html', encoding='utf-8').read()

def sub(a, b):
    global t
    assert t.count(a) == 1, (t.count(a), a[:80])
    t = t.replace(a, b)

sub("/* ---------- boot ---------- */\n", open('vivid_resume.js', encoding='utf-8').read() + "/* ---------- boot ---------- */\n")
sub("mobInit();\nroute();\n", "mobInit();\nconst RESUME_AT = resumeBoot();\nroute();\nresumeAfter(RESUME_AT);\n")
open('template.html', 'w', encoding='utf-8').write(t)
print('patched 📍 接着上次; template bytes', len(t.encode('utf-8')))
