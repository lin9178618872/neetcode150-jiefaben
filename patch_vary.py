"""🔀 一题多变 after the solutions and their summary: two variants, each drawn by the 热身小题's card (code: vivid_vary.js +
vivid_vary.css, data: p.vary from tiyi/vary + tiyi/vary_tr). Run after patch_baby.py (before patch_mobile.py)."""
t = open('template.html', encoding='utf-8').read()

def sub(a, b, n=1):
    global t
    assert t.count(a) == n, (t.count(a), a[:80])
    t = t.replace(a, b)

sub("function buildSteps(s){", open('vivid_vary.js', encoding='utf-8').read() + "function buildSteps(s){")
# an example can be keyword arguments (a variant calls the solution's method) or a list of operations (a design problem)
sub("function miniCall(m, t){ return m.fn + '(' + (t.in || []).map(pyRepr).join(', ') + ')'; }",
    """function miniCall(m, t){
  if (t.ops) return t.ops.map((o, k) => o + '(' + ((t.args || [])[k] || []).map(pyRepr).join(', ') + ')').join(', ');
  if (t.in && !Array.isArray(t.in)) return m.fn + '(' + Object.keys(t.in).map(k => k + '=' + pyRepr(t.in[k])).join(', ') + ')';
  return m.fn + '(' + (t.in || []).map(pyRepr).join(', ') + ')';
}""")
# the card for a variant: the changed condition on top; the answer box starts with the solution itself
sub(r"""  const stub = 'def ' + m.fn + '(' + (m.args || []).join(', ') + '):\n    ';""",
    r"""  const stub = L.vary ? varyStub(p, m) : miniHead(m).typed + '\n    ';
  if (!L.vary) saved = miniTypedPad(m, saved);""")
sub("""'</h3><span class="mini-sub">' + (p.baby ? L.sub : '会了它，原题就解决一大半') + '</span>' + sayBtn('mini', '朗读' + L.name) + '</div>' +""",
    """'</h3><span class="mini-sub">' + (p.baby || L.vary ? L.sub : '会了它，原题就解决一大半') + '</span>' + sayBtn('mini', '朗读' + L.name) + '</div>' +
    (L.vary ? varyChgHTML(m) : '') +""")
sub("""'<textarea class="mini-pad" id="' + L.pad + '" rows="4\"""", """'<textarea class="mini-pad" id="' + L.pad + '" rows="' + (L.vary ? Math.min(16, stub.split('\\n').length + 1) : 4) + '\"""")
sub("""      '<span class="mini-note">先自己写写看；写的东西只存在这个浏览器里</span></div>' +""",
    """      '<span class="mini-note">' + (L.vary ? '框里先放好了「我的解法」，在它上面改一改；' : '先自己写写看；') + '写的东西只存在这个浏览器里</span></div>' +""")
# 🔊 a variant's card: first the changed condition, then the new problem
sub("""  return [{el: box.querySelector('[data-k="ask"]'), text: MINI_LV[miniLvOf(box)].name + '：' + m.title + '。' + m.ask + (t ? ' 例子：' + miniCall(m, t) + ' 交出 ' + pyRepr(t.out) : '')}];""",
    """  const L = MINI_LV[miniLvOf(box)], ask = {el: box.querySelector('[data-k="ask"]'), text: (m.was ? '' : L.name + '：' + m.title + '。') + m.ask + (t ? ' 例子：' + miniCall(m, t) + ' 交出 ' + pyRepr(t.out) : '')};
  const q = m.q ? [{el: box.querySelector('[data-k="q"]'), text: L.name + '：' + m.title + '。面试官追问：' + m.q}] : [];
  return m.was ? q.concat([{el: box.querySelector('[data-k="chg"]'), text: (m.q ? '' : L.name + '：' + m.title + '。') + '原题是：' + m.was + '；现在改成：' + m.now + '。'}, ask]) : [ask];""")
# every answer box keeps what is written in it, and Tab writes four spaces in each
sub("    if (e.target.id !== 'miniPad' && e.target.id !== 'babyPad') return;", "    if (!e.target.classList || !e.target.classList.contains('mini-pad')) return;")
sub("    if ((e.target.id !== 'miniPad' && e.target.id !== 'babyPad') || e.key !== 'Tab' || e.shiftKey) return;",
    "    if (!e.target.classList || !e.target.classList.contains('mini-pad') || e.key !== 'Tab' || e.shiftKey) return;")
# 👀 a variant's answer: the changed lines in orange (with what they were), the new ones in green, the lines taken out under it
sub("""      return '<div class="xl-row" data-mline="' + (i + 1) + '"><span class="xl-n">' + (i + 1) + '</span><pre class="xl-code"><code>' + hlLine(ln, 'py') + '</code></pre>' +""",
    """      const mk = m.marks && m.marks[i + 1];
      return '<div class="xl-row' + (mk ? ' v' + mk.t : '') + '" data-mline="' + (i + 1) + '"' + (mk ? ' title="' + (mk.t === 'new' ? '新加的一行' : '改过的一行，原来是：' + esc(mk.was)) + '"' : '') + '><span class="xl-n">' + (i + 1) + '</span><pre class="xl-code"><code>' + hlLine(ln, 'py') + '</code>' +
        (mk && mk.was ? '<span class="xl-was">原来是 <code>' + hlLine(mk.was, 'py') + '</code></span>' : '') + '</pre>' +""")
sub("""    '<div class="mini-xl" aria-label="参考答案，每一行右边是它的解析">'""", """    varyLegend(m) + '<div class="mini-xl" aria-label="参考答案，每一行右边是它的解析">'""")
sub("""say(i + 1, '朗读第 ' + (i + 1) + ' 行的解析') : '') + '</div></div>';
    }).join('') + '</div>';""", """say(i + 1, '朗读第 ' + (i + 1) + ' 行的解析') : '') + '</div></div>';
    }).join('') + '</div>' + varyGone(m);""")
# 🎬 the variant's stage: changed / new lines keep their colour; a design problem's recording says which operation starts
sub("""'<div class="ma-ln" data-l="' + (j + 1) + '"'""", """'<div class="ma-ln' + (m.marks && m.marks[j + 1] ? ' v' + m.marks[j + 1].t : '') + '" data-l="' + (j + 1) + '"'""")
sub("""  } else if (k === 0) {
    head = '一开始：例子的数据放进了这些名字';""", """  } else if (st.op) {                                       // a design problem moves on to its next operation
    head = k ? '上一个操作做完了' : '准备开始';
    notes = ['<span class="flow info">▶ 接着做操作 <code>' + esc(st.op) + '</code></span>'];
  } else if (k === 0) {
    head = '一开始：例子的数据放进了这些名字';""")
sub("(end ? '✅ 代码全部跑完了' : '▶ 马上要跑 · 第 ' + st.l + ' 行')", "(end ? '✅ 代码全部跑完了' : st.op ? '▶ 开始做操作 ' + esc(st.op) : '▶ 马上要跑 · 第 ' + st.l + ' 行')")
# 🎬 a stage whose code is too long to stand beside the picture shows only two lines of it (maLongCheck)
sub("""  host.innerHTML = maStageHTML(miniOf(p, MA.lv), tr);
  MA.i = 0; MA.cheered = false; MA.zoom = 1;""", """  host.innerHTML = maStageHTML(miniOf(p, MA.lv), tr);
  maLongCheck(host.querySelector('#maBox'));
  MA.i = 0; MA.cheered = false; MA.zoom = 1;""")
sub("MA.rz = setTimeout(() => { if (document.getElementById('maBox')) maFit(); }, 200);",
    "MA.rz = setTimeout(() => { const b = document.getElementById('maBox'); if (b) { maLongCheck(b); maFit(); } }, 200);")
sub("    now: end ? 0 : st.l, was: was, end: end,", "    now: end ? 0 : st.l, was: was, end: end, op: !end && st.op ? st.op : '',")
sub("""box.querySelector('#maCur').innerHTML = row('was', '✓ 刚跑完', pic.was, '还没开始') + row('now', '▶ 马上要跑', pic.now, '全部跑完了');""",
    """box.querySelector('#maCur').innerHTML = row('was', '✓ 刚跑完', pic.was, '还没开始') + (pic.op ? '<div class="ma-cl now"><span class="k">▶ 马上要做</span><code>' + esc(pic.op) + '</code></div>' : row('now', '▶ 马上要跑', pic.now, '全部跑完了'));""")
# … the notes beside the picture on a wide stage: the picture may then be as tall as the room under the two code lines
sub("""  const room = () => side
    ? fitRoom(box)""", """  const wideLong = box.classList.contains('long') && getComputedStyle(vl.parentElement).gridTemplateColumns.trim().split(/\\s+/).length > 1;
  const room = () => wideLong
    ? fitRoom(box) - (vl.getBoundingClientRect().top - box.getBoundingClientRect().top) - fin.getBoundingClientRect().height - 10 - 14 - 16
    : side
    ? fitRoom(box)""")
# measure each box at its own column's width (beside each other, the notes and the picture each have part of the row)
sub("const wv = vl.parentElement.getBoundingClientRect().width - 0.02, wn = nl.parentElement.getBoundingClientRect().width - 0.02;",
    "const wv = vl.getBoundingClientRect().width - 0.02, wn = nl.getBoundingClientRect().width - 0.02;")
# 🏢 the follow-up card: how to answer it in an interview, under the comparison with the solution
sub("""      '<p class="mini-bridge"><span>' + L.bridge + '</span>' + fmtEx(m.bridge) + '</p></div>' +""",
    """      '<p class="mini-bridge"><span>' + L.bridge + '</span>' + fmtEx(m.bridge) + '</p>' + (L.vary ? varyTalkHTML(m) : '') + '</div>' +""")
# the place on the page: after the solutions and their summary
sub("sumHTML(p) +\nnextHTML(p) +", "sumHTML(p) +\nvaryHTML(p) +\nnextHTML(p) +")
sub("/* ---------- 右边的解析：荧光笔底色 ---------- */\n", open('vivid_vary.css', encoding='utf-8').read() + "/* ---------- 右边的解析：荧光笔底色 ---------- */\n")
open('template.html', 'w', encoding='utf-8').write(t)
print('patched 一题多变; template bytes', len(t.encode('utf-8')))
