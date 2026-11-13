"""宝宝题 2 逻辑清单 (NeetCode 150): one page listing every 🍼 宝宝题 2 card, the logic it uses (bb2_logic_how.HOW), grouped by topic,
filterable by logic type → docs/bb2_logic.html (published as its own artifact)"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from common import page_data
from bb2_logic_how import HOW

CAT = {'Arrays & Hashing': '数组与哈希', 'Two Pointers': '双指针', 'Sliding Window': '滑动窗口', 'Stack': '栈', 'Binary Search': '二分查找',
       'Linked List': '链表', 'Trees': '树', 'Heap / Priority Queue': '堆', 'Backtracking': '回溯', 'Tries': '字典树', 'Graphs': '图',
       'Advanced Graphs': '高级图论', '1-D Dynamic Programming': '一维动态规划', '2-D Dynamic Programming': '二维动态规划', 'Greedy': '贪心',
       'Intervals': '区间', 'Math & Geometry': '数学与几何', 'Bit Manipulation': '位运算'}
rows = []
for p in page_data():
    if p['src'] != 'nc': continue
    b = json.load(open(os.path.join(HERE, 'bb2', p['id'] + '.json'), encoding='utf-8'))
    tag, how = HOW[int(p['n'])]
    rows.append({'n': p['n'], 'cn': p.get('cn') or p['name'], 'en': p['name'], 'cat': p['cat'], 'zh': CAT.get(p['cat'], p['cat']),
                 'title': b['title'], 'one': (b.get('plain') or {}).get('one', ''), 'how': how, 'tag': tag})
assert len(rows) == 150, len(rows)
tpl = open(os.path.join(HERE, 'bb2_logic_tpl.html'), encoding='utf-8').read()
out = os.path.join(os.path.dirname(HERE), 'docs', 'bb2_logic.html'); os.makedirs(os.path.dirname(out), exist_ok=True)
open(out, 'w', encoding='utf-8').write(tpl.replace('/*DATA*/[]', json.dumps(rows, ensure_ascii=False)))
print('wrote', out, len(rows))
