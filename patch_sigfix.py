"""The right first line in the answer box (v80; the user ran a 🔀 变式 box as it started and got 「class Solution 里没有方法
hasNearbyDuplicate」: the box starts with 「我的解法」, whose method keeps the original's name). A variant's box now starts with
the solution with the variant's signature lines (varySign: its class, the method it calls, other parameters — from the
variant's own answer), a box left exactly as it started gets the new start, the note under it says which lines were
changed; ▶ 运行我的代码 passes the parameters the card's answer takes (pyrun/harness.py checks them once, and says what the
code defines when the function is missing) and shows the line the card needs with ✏️ 帮我改好这一行，再运行.
Code: vivid_sigfix.js + vivid_sigfix.css. Run after patch_kpuse.py."""
t = open('template.html', encoding='utf-8').read()

def sub(a, b):
    global t
    assert t.count(a) == 1, (t.count(a), a[:80])
    t = t.replace(a, b)

# the old start of a variant's box goes; vivid_sigfix.js has the new one
sub("""/** what the answer box starts with: the solution itself (a Python one), else the variant's first lines */
function varyStub(p, m){
  const s = varySol(p);
  return s && s.l === 'py' ? s.c.replace(/\\s+$/, '') + '\\n' : m.code.split('\\n').slice(0, 2).join('\\n') + '\\n        ';
}
""", "")
sub("function buildSteps(s){", open('vivid_sigfix.js', encoding='utf-8').read() + "function buildSteps(s){")
sub("/* ---------- 右边的解析：荧光笔底色 ---------- */\n", open('vivid_sigfix.css', encoding='utf-8').read() + "/* ---------- 右边的解析：荧光笔底色 ---------- */\n")
sub("  saved = ls.get(L.key + p.id, null);\n", "  saved = ls.get(L.key + p.id, null);\n  if (L.vary && saved === varyOldStub(p)) saved = null;     // never changed: the new start\n")
sub("""(L.vary ? '框里先放好了「我的解法」，在它上面改一改；' : '先自己写写看；')""", """(L.vary ? varyNote(p, m, saved == null) : '先自己写写看；')""")
# ▶ 运行我的代码: the parameters to check, and the card's level for the message
sub("""    const res = await pyRun({code: code, fn: m.fn, tests: m.tests || [], kind: MINI_LV[lv].vary ? 'leet' : 'func', pid: p.id});
    if (sec.isConnected) out.innerHTML = pyResultHTML(m, res, code);""",
    """    const res = await pyRun({code: code, fn: m.fn, tests: m.tests || [], kind: MINI_LV[lv].vary ? 'leet' : 'func', pid: p.id, params: pyWantParams(m, MINI_LV[lv].vary)});
    if (sec.isConnected) out.innerHTML = pyResultHTML(m, res, code, lv);""")
sub("""function pyResultHTML(m, res, code){""", """function pyResultHTML(m, res, code, lv){""")
sub("""  if (res.fail) return '<div class="pr-head bad">代码跑不起来</div>' + pyErrHTML(res.fail, code, '') + printed;""",
    """  if (res.fail && lv && (res.fail.type === 'Missing' || res.fail.type === 'Params')) return pySigHTML(m, lv, res.fail, code) + printed;
  if (res.fail) return '<div class="pr-head bad">代码跑不起来</div>' + pyErrHTML(res.fail, code, '') + printed;""")
# a NameError on a parameter the variant no longer gives: say so under the error
sub("(once ? pyErrHTML(r.err, code, '') : ", "(once ? pyErrHTML(r.err, code, '') + pyNameHint(m, lv, r.err) : ")
open('template.html', 'w', encoding='utf-8').write(t)
print('patched the right first line in the answer box; template bytes', len(t.encode('utf-8')))
