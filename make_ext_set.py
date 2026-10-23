"""ext3/sol/*.json (+ picked.json, q/*.json) -> ext3/newset.json, the page data for the 「接着刷」 list.
Only problems whose solution passes verify_ext.py are included."""
import json, os, io, re, contextlib
from build_skeleton import skeleton
import verify_ext

CAT = {'Arrays & Hashing': '数组与哈希', 'Two Pointers': '双指针', 'Sliding Window': '滑动窗口', 'Stack': '栈',
       'Binary Search': '二分查找', 'Linked List': '链表', 'Trees': '二叉树', 'Tries': '字典树', 'Heap / Priority Queue': '堆',
       'Backtracking': '回溯', 'Graphs': '图', 'Advanced Graphs': '图（进阶）', '1-D Dynamic Programming': '动态规划',
       '2-D Dynamic Programming': '动态规划（二维）', 'Greedy': '贪心', 'Intervals': '区间', 'Math & Geometry': '数学与几何',
       'Bit Manipulation': '位运算',
       '数组': '数组与哈希', '哈希表': '数组与哈希', '字符串': '字符串', '双指针法': '双指针', '栈与队列': '栈', '单调栈': '栈',
       '链表': '链表', '二叉树': '二叉树', '回溯算法': '回溯', '贪心算法': '贪心', '动态规划': '动态规划', '图论': '图',
       '二分查找': '二分查找', '位运算': '位运算', '其他': '其他'}
ORDER = ['数组与哈希', '字符串', '双指针', '滑动窗口', '栈', '二分查找', '链表', '二叉树', '字典树', '堆', '回溯', '图', '图（进阶）',
         '动态规划', '动态规划（二维）', '贪心', '区间', '数学与几何', '位运算', '其他']

order_ids = [p['id'] for p in json.load(open('data_sorted.json', encoding='utf-8'))] + \
            [p['id'] for p in json.load(open('newprobs.json', encoding='utf-8'))]
items = {it['slug']: it for f in os.listdir('ext3/in') if f.endswith('.json')
         for it in json.load(open('ext3/in/' + f, encoding='utf-8'))}
out, skipped = [], []
for e in json.load(open('ext3/picked.json', encoding='utf-8')):
    s = e['slug']
    if not os.path.exists('ext3/sol/%s.json' % s):
        skipped.append(s + '（没做完）'); continue
    with contextlib.redirect_stdout(io.StringIO()):
        errs = verify_ext.check_one(items[s])
    if errs:
        skipped.append(s + '（没通过：%s）' % errs[0][:60]); continue
    sj = json.load(open('ext3/sol/%s.json' % s, encoding='utf-8'))
    q = json.load(open('ext3/q/%s.json' % s, encoding='utf-8'))
    code = sj['code'].rstrip('\n')
    sol = {'l': 'py', 'c': code, 'd': '', 'd2': '', 'n': 1, 'ms': None, 'mine': False,
           'ex': [(sj['lines'].get(str(i + 1)) or '').strip() for i in range(len(code.split('\n')))],
           'idea': sj['idea'].strip(), 'cx': sj['cx'].strip()}
    try:
        sk = skeleton(code)
        if sk:
            sol['sk'] = sk
    except Exception:
        pass
    par = e['parents']
    cat = CAT.get(par[0]['cat'], '其他')
    out.append({'id': 'ext-' + s, 'slug': s, 'src': 'ext', 'name': q['title'], 'cn': q['cn'], 'n': q['n'],
                'lc': 'https://leetcode.com/problems/%s/' % s, 'diff': q['diff'], 'cat': cat, 'topics': q['tags'][:4],
                'rec': '', 'brief': re.sub(r'^题意\s*[：:]\s*', '', sj['brief'].strip()),
                'from': [{'id': x['id'], 'n': x.get('n'), 'name': x['name']} for x in par[:4]],
                'sols': [sol], 'ext': [],
                '_o': (ORDER.index(cat) if cat in ORDER else 99, order_ids.index(par[0]['id']), par[0]['pos'])})
out.sort(key=lambda p: p['_o'])
for p in out:
    del p['_o']
json.dump(out, open('ext3/newset.json', 'w', encoding='utf-8'), ensure_ascii=False)
print('接着刷：%d 题进入题单；跳过 %d 题' % (len(out), len(skipped)))
for s in skipped[:15]:
    print('  ', s)
