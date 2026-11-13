"""v174 🧩 热身小题 hidden by default on every problem (the user: 「帮我默认隐藏热身小题，等我需要再自己展开」). The 隐藏/显示 button
(patch_hide, since v96 shown by default and remembered in ls 'hideMini2') now starts hidden whatever was stored; 「显示 🧩 热身小题」
or the ladder's ④ opens it for the problem in front of you, and the next problem starts hidden again."""
t = open('template.html', encoding='utf-8').read()

def sub(a, b, n=1):
    global t
    assert t.count(a) == n, (t.count(a), a[:90])
    t = t.replace(a, b)

sub("const HIDE = {mini: ls.get('hideMini2', false) === true, vary:",
    "const HIDE = {mini: true, vary:")          # v174: always starts hidden (the stored choice no longer opens it)
# a new problem starts with the 热身小题 hidden again
sub("if (id !== S.cur) { histPush(id); stopPlay();",
    "if (id !== S.cur) { HIDE.mini = true; hideApply(); histPush(id); stopPlay();")
open('template.html', 'w', encoding='utf-8').write(t)
print('patch_minihide: 🧩 热身小题 hidden by default on every problem')
