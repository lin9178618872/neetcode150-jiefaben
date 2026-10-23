"""v121 📋 复制答案代码 (the user: 「创一个键出来复制宝宝题跟热身小题还有大厂变形题目的代码」): every created card (🍼 宝宝题,
🧩 热身小题, 🧗 进阶小题, 🏢 大厂面试追问, 🔀 两道变形题) gets a button beside 👀 看答案和解析 that copies its reference answer's
code, imports and all. Run after patch_mid."""
t = open('template.html', encoding='utf-8').read()

def sub(a, b, n=1):
    global t
    assert t.count(a) == n, (t.count(a), a[:90])
    t = t.replace(a, b)

sub("      '<button type=\"button\" class=\"mini-b\" data-mini=\"ans\" aria-expanded=\"false\">👀 看答案和解析</button>' +\n",
    "      '<button type=\"button\" class=\"mini-b\" data-mini=\"ans\" aria-expanded=\"false\">👀 看答案和解析</button>' +\n"
    "      '<button type=\"button\" class=\"mini-b mini-copy\" title=\"把这道题的参考答案代码复制下来，可以粘贴到别的地方去跑\">📋 复制答案代码</button>' +\n")
sub("let toastTimer;\n", """let toastTimer;
if (typeof document !== 'undefined') document.addEventListener('click', e => {
  const b = e.target.closest && e.target.closest('.mini-copy');
  if (!b) return;
  const lv = miniLvOf(b), m = miniOf(curP(), b);
  if (!m || !m.code) return;
  toast(copyCodeText(m.code) ? '📋 已复制' + MINI_LV[lv].name + '的答案代码' : '复制没成功，可以点「👀 看答案和解析」手动选中复制');
});
""")
open('template.html', 'w', encoding='utf-8').write(t)
print('patched 📋 复制答案代码')
