"""20 balanced batches for the 「接着刷」 set (Hard counts more), with everything a helper needs per problem."""
import json, collections
picked = json.load(open('ext3/picked.json', encoding='utf-8'))
W = {'Easy': 1.0, 'Medium': 1.5, 'Hard': 2.3}
rows, warn = [], []
for e in picked:
    q = json.load(open('ext3/q/%s.json' % e['slug'], encoding='utf-8'))
    meta = {}
    try:
        meta = json.loads(q['meta']) if q['meta'] else {}
    except Exception:
        pass
    item = {'slug': e['slug'], 'method': meta.get('name'), 'classname': meta.get('classname')}
    if not q['py'] or not q['text'] or not (item['method'] or item['classname']):
        warn.append(e['slug'])
    rows.append((item, e, q))
NB = 20
load = [0.0] * NB
batches = [[] for _ in range(NB)]
for r in sorted(rows, key=lambda r: -W.get(r[2]['diff'], 1.5)):
    b = load.index(min(load)); batches[b].append(r); load[b] += W.get(r[2]['diff'], 1.5)
for b, rs in enumerate(batches, 1):
    json.dump([r[0] for r in rs], open('ext3/in/batch_%d.json' % b, 'w', encoding='utf-8'), ensure_ascii=False)
    out = []
    for item, e, q in rs:
        par = '；'.join('%s %s%s' % (p.get('n') or '', p['name'], '（%s）' % p['cn'] if p.get('cn') else '') for p in e['parents'][:3])
        out += ['=== SLUG: %s' % item['slug'],
                'LeetCode #%s · %s（%s）· %s' % (q['n'], q['title'], q['cn'], q['diff']),
                '标签：%s' % '、'.join(q['tags']),
                '从这些题延伸出来：%s' % par,
                ('这是「设计题」：要写 class %s，测试用 ops 模式' % item['classname']) if item['classname'] else ('要写的方法：Solution.%s' % item['method']),
                'LeetCode 给的 Python3 开头（类名、方法名、参数必须完全一样）：', q['py'].rstrip(),
                '题目给的例子输入（每行一个参数，按顺序）：', q['examples'].strip(),
                '题目（只用来读懂题；不要照抄进任何输出）：', q['text'].strip(), '']
    open('ext3/in/batch_%d.txt' % b, 'w', encoding='utf-8').write('\n'.join(out))
print('problems', len(rows), '| batch loads', [round(x, 1) for x in load], '| counts', [len(b) for b in batches])
print('missing snippet/statement/meta:', warn)
