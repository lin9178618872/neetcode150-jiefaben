"""右边的解析加荧光笔底色: every line's explanation (逐行解释, right column) sits on a highlighter colour. Run after patch_fit.py."""
t = open('template.html', encoding='utf-8').read()

def sub(a, b, n=1):
    global t
    assert t.count(a) == n, (a[:60], t.count(a))
    t = t.replace(a, b)

# a colour token for it, in light and in both dark blocks
sub("  --hl:#FFE45C;\n", "  --hl:#FFE45C;\n  --ex-hl:#FFF1A6;\n")
sub("--hl:rgba(255,222,80,.32);", "--hl:rgba(255,222,80,.32);--ex-hl:rgba(255,222,80,.17);", 2)
css = """/* ---------- 右边的解析：荧光笔底色 ---------- */
.ex-text{background-color:var(--ex-hl);color:var(--ink);border-radius:4px;padding:1px 5px;-webkit-box-decoration-break:clone;box-decoration-break:clone}
.ex-text.reading{-webkit-box-decoration-break:slice;box-decoration-break:slice}
@keyframes exIn{from{background-color:var(--accent-soft)}to{background-color:var(--ex-hl)}}
"""
sub("/* ---------- 🔊 点一下朗读 ---------- */\n", css + "/* ---------- 🔊 点一下朗读 ---------- */\n")
open('template.html', 'w', encoding='utf-8').write(t)
print('patched 解析底色; template bytes', len(t.encode('utf-8')))
