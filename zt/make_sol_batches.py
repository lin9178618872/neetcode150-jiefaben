"""Reference-solution batches for one 🏢 大厂真题 batch: python3.12 zt/make_sol_batches.py <batch 1-4> <agents>
→ zt/in/sol_<batch>_<k>.json ([{slug, method, classname}], what zt/verify_sol.py checks) and .txt (what the agent reads:
title, tags, which companies asked it, the method / design class, LeetCode's Python header, the example inputs, the
statement — 「只用来读懂题」). Balanced by difficulty (Easy 1, Medium 1.5, Hard 2.3). Problems that already pass are left out."""
import json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from verify_sol import check, CATS

B, NA = int(sys.argv[1]), int(sys.argv[2])
picked = [x for x in json.load(open(os.path.join(HERE, 'picked.json'), encoding='utf-8')) if x['batch'] == B]
CN = {'Google': '谷歌', 'Amazon': '亚马逊', 'Microsoft': '微软', 'Apple': '苹果', 'Netflix': '奈飞', 'Bloomberg': '彭博', 'Uber': '优步',
      'LinkedIn': '领英', 'Nvidia': '英伟达', 'Oracle': '甲骨文', 'Airbnb': '爱彼迎'}
W = {'Easy': 1.0, 'Medium': 1.5, 'Hard': 2.3}
rows = []
for e in picked:
    q = json.load(open(os.path.join(HERE, 'q', e['slug'] + '.json'), encoding='utf-8'))
    meta = json.loads(q['meta']) if q['meta'] else {}
    item = {'slug': e['slug'], 'method': meta.get('name'), 'classname': meta.get('classname')}
    if not item['method'] and not item['classname']:                 # e.g. flatten-nested-list-iterator: the class is only in the snippet
        cls = [c for c in re.findall(r'(?m)^class\s+(\w+)', q['py']) if c != 'Solution']
        item['classname'] = cls[0] if cls else None
    if not check(item):
        continue                                                      # done already
    rows.append((item, e, q, meta))
load, batches = [0.0] * NA, [[] for _ in range(NA)]
for r in sorted(rows, key=lambda r: -W.get(r[2]['diff'], 1.5)):
    b = load.index(min(load)); batches[b].append(r); load[b] += W.get(r[2]['diff'], 1.5)
for k, rs in enumerate(batches, 1):
    json.dump([r[0] for r in rs], open(os.path.join(HERE, 'in', 'sol_%d_%d.json' % (B, k)), 'w', encoding='utf-8'), ensure_ascii=False)
    out = []
    for item, e, q, meta in rs:
        special = '（LeetCode 对这题用特殊判题：答案可能不止一个、是随机的、或者要原地修改，测试用 cmp / check / expect_args 写）' if meta.get('manual') else ''
        out += ['=== SLUG: %s' % item['slug'],
                'LeetCode #%s · %s（%s）· %s' % (q['n'], q['title'], q['cn'], q['diff']),
                '标签：%s' % '、'.join(q['tags']),
                '近两年考过的大厂：%s' % '、'.join(CN.get(c, c) for c in e['cos']),
                ('这是「设计题」：要写 class %s，测试用 ops 模式' % item['classname']) if item['classname'] else ('要写的方法：Solution.%s' % item['method']) + special,
                'LeetCode 给的 Python3 开头（类名、方法名、参数必须完全一样）：', q['py'].rstrip(),
                '题目给的例子输入（每行一个参数，按顺序）：', q['examples'].strip(),
                '题目（只用来读懂题；不要照抄进任何输出）：', q['text'].strip(), '']
    open(os.path.join(HERE, 'in', 'sol_%d_%d.txt' % (B, k)), 'w', encoding='utf-8').write('\n'.join(out))
print('batch', B, '| to do', len(rows), 'of', len(picked), '| loads', [round(x, 1) for x in load], '| counts', [len(b) for b in batches])
