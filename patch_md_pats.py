import re
src = open('make_keylines_md.py', encoding='utf-8').read()
# 1) load the trick names
src = src.replace(
    "def code_span(x):",
    "pats = json.loads(re.search(r'<script type=\"application/json\" id=\"nc-pats\">(.*?)</script>', h, re.S).group(1).replace('<\\\\/', '</'))\n"
    "occ = {}\n"
    "for q in data:\n"
    "    qs = next((x for x in q['sols'] if x.get('key')), None)\n"
    "    if qs:\n"
    "        ql = qs['c'].split('\\n')\n"
    "        for k in qs['key']:\n"
    "            if k.get('p'):\n"
    "                occ.setdefault(k['p'], []).append((q, k, ql[k['l'] - 1].strip()))\n\n\n"
    "def code_span(x):", 1)
# 2) each key line: which trick, and which other problems use it
src = src.replace(
    "            out.append('- %s · 第 %d 行 %s — %s' % (tag, k['l'], code_span(lines[k['l'] - 1]), k['why']))",
    "            out.append('- %s · 第 %d 行 %s — %s' % (tag, k['l'], code_span(lines[k['l'] - 1]), k['why']))\n"
    "            if k.get('p') in pats:\n"
    "                others = []\n"
    "                for q, _, _ in occ[k['p']]:\n"
    "                    if q['id'] != p['id'] and q['id'] not in [o['id'] for o in others]:\n"
    "                        others.append(q)\n"
    "                if others:\n"
    "                    out.append('  - ↻ 同一招「%s」还用在：%s' % (pats[k['p']]['name'], '、'.join('%s %s' % (q.get('n', '?'), q['name']) for q in others)))", 1)
# 3) a section grouped by trick, with why they count as similar
src = src.replace(
    "open('每题关键行.md', 'w', encoding='utf-8')",
    "out += ['', '## 按套路归类：同一招出现在哪些题', '', '「为什么类似」写的是这些行共同在做的事；每一行后面是它在那道题里具体干什么。']\n"
    "for pid, pt in pats.items():\n"
    "    rows = occ.get(pid, [])\n"
    "    out += ['', '### %s' % pt['name'], '', '**为什么类似：** %s' % pt['desc'], '']\n"
    "    for q, k, code in rows:\n"
    "        out.append('- %s. %s · 第 %d 行 %s — 在那题：%s' % (q.get('n', '?'), q['name'], k['l'], code_span(code), k['why']))\n"
    "open('每题关键行.md', 'w', encoding='utf-8')", 1)
src = src.replace("6. **同类一起比**", "6. **同一招一起比**").replace(
    "下面按分类排好了，一类一类地过。", "每个 ★ 行下面写了「同一招还用在哪些题」，文末还有「按套路归类」，把同一招的所有写法放在一起看。")
open('make_keylines_md.py', 'w', encoding='utf-8').write(src)
print('ok')
