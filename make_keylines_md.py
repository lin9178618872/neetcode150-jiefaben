"""每题关键行.md — every problem's key lines, grouped by category, with the study method on top."""
import json, re

h = open('neetcode150.html', encoding='utf-8').read()
data = json.loads(re.search(r'<script type="application/json" id="nc-data">(.*?)</script>', h, re.S).group(1).replace('<\\/', '</'))


pats = json.loads(re.search(r'<script type="application/json" id="nc-pats">(.*?)</script>', h, re.S).group(1).replace('<\\/', '</'))
occ = {}
for q in data:
    qs = next((x for x in q['sols'] if x.get('key')), None)
    if qs:
        ql = qs['c'].split('\n')
        for k in qs['key']:
            if k.get('p'):
                occ.setdefault(k['p'], []).append((q, k, ql[k['l'] - 1].strip()))


def code_span(x):
    x = x.strip()
    return '``' + x + '``' if '`' in x else '`' + x + '`'


HOW = """## 怎么学关键行（每题 5 分钟）

1. **先懂**：读每一行后面的「为什么」，再用自己的话说一遍：这一行在做什么？删掉它，答案会错在哪？
2. **记口诀**：每题标题后面那句话就是口诀。下次先想起这句话，再把它翻译回代码。
3. **看它跑**：在网页里点「▶ 运行动画」，停在 ★ 行，看执行前后哪个变量变了。
4. **默写**：在网页里点「✎ 默写关键行」（或按 D），★ 行会被挖空，凭记忆敲出来再检查。
5. **隔天再写**：打分后，忘了就明天再默写，模糊隔 3 天，掌握隔一周；最后去 LeetCode 从空白开始整题写一遍。
6. **同一招一起比**：同一个分类的 ★ 行往往是同一个模板（比如二分的 `l = mid + 1` / `r = mid - 1`，滑动窗口的「不满足就收缩左边」）。每个 ★ 行下面写了「同一招还用在哪些题」，文末还有「按套路归类」，把同一招的所有写法放在一起看。
"""

out = ['# 每题关键行', '',
       'NeetCode 150（你自己的最新 Python 解法）+ 代码随想录里你还没做的 111 题 + 「接着刷」扩展题（后两类是参考解法）。',
       '★ 最关键 = 记住它就能推出其余代码的那一行；其余 ★ 是配套的关键行。行号对应网页里的行号。', '', HOW]
for src, title in (('nc', 'NeetCode 150'), ('carl', '代码随想录（你还没做的 111 题）'), ('ext', '接着刷（「做完这题，接着刷」里你还没做过的题）')):
    out += ['', '## ' + title]
    cat = None
    for p in (x for x in data if x.get('src') == src):
        s = next((x for x in p['sols'] if x.get('key')), None)
        if not s:
            continue
        if p['cat'] != cat:
            cat = p['cat']
            out += ['', '### ' + cat]
        lines = s['c'].split('\n')
        name = p['name'] + (('（' + p['cn'] + '）') if p.get('cn') else '')
        out += ['', '**%s. %s** — %s' % (p.get('n', '?'), name, s.get('keysum', ''))]
        for i, k in enumerate(s['key']):
            tag = '★ 最关键' if i == 0 else '★'
            out.append('- %s · 第 %d 行 %s — %s' % (tag, k['l'], code_span(lines[k['l'] - 1]), k['why']))
            if k.get('p') in pats:
                others = []
                for q, _, _ in occ[k['p']]:
                    if q['id'] != p['id'] and q['id'] not in [o['id'] for o in others]:
                        others.append(q)
                if others:
                    out.append('  - ↻ 同一招「%s」还用在：%s' % (pats[k['p']]['name'], '、'.join('%s %s' % (q.get('n', '?'), q['name']) for q in others)))

out += ['', '## 按套路归类：同一招出现在哪些题', '', '「为什么类似」写的是这些行共同在做的事；每一行后面是它在那道题里具体干什么。']
for pid, pt in pats.items():
    rows = occ.get(pid, [])
    out += ['', '### %s' % pt['name'], '', '**为什么类似：** %s' % pt['desc'], '']
    for q, k, code in rows:
        out.append('- %s. %s · 第 %d 行 %s — 在那题：%s' % (q.get('n', '?'), q['name'], k['l'], code_span(code), k['why']))
open('每题关键行.md', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
print('problems:', sum(1 for x in data if any(s.get('key') for s in x['sols'])), 'lines:', len(out))
