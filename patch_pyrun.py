"""▶ 运行我的代码 (the user asked for a Python compiler to try their own answers): a button on every 🍼/🧩/🔀/🏢 card runs the
answer box on all of the card's tests in real Python (Pyodide in a worker) and says, test by test, right or wrong, where an
error is and what it means. Code: vivid_pyrun.js (+ PY_HARNESS = pyrun/harness.py), CSS: vivid_pyrun.css. Python's own files
are published next to the page (py/, see pyrun/README.md). Run after patch_steadybar.py."""
import json
t = open('template.html', encoding='utf-8').read()

def sub(a, b):
    global t
    assert t.count(a) == 1, (t.count(a), a[:80])
    t = t.replace(a, b)

harness = open('pyrun/harness.py', encoding='utf-8').read()
sub("function buildSteps(s){", "const PY_HARNESS = " + json.dumps(harness, ensure_ascii=False).replace('</', '<\\/') + ";\n" +
    open('vivid_pyrun.js', encoding='utf-8').read() + "function buildSteps(s){")
sub("""btnGroup('做题', '<button type="button" class="mini-b" data-mini="hint\"""",
    """btnGroup('做题', '<button type="button" class="mini-run-b" title="用真的 Python 跑你写的代码，看这道题的每个例子对不对（Ctrl + Enter 也行）">▶ 运行我的代码</button><button type="button" class="mini-b" data-mini="hint\"""")
sub("""    '<p class="mini-hint" hidden>💡 '""", """    '<div class="mini-run-out" hidden aria-live="polite"></div>' +
    '<p class="mini-hint" hidden>💡 '""")
sub("/* ---------- 右边的解析：荧光笔底色 ---------- */\n", open('vivid_pyrun.css', encoding='utf-8').read() + "/* ---------- 右边的解析：荧光笔底色 ---------- */\n")
open('template.html', 'w', encoding='utf-8').write(t)
print('patched ▶ 运行我的代码; template bytes', len(t.encode('utf-8')))
