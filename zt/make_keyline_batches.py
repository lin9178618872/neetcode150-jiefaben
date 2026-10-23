"""Key-line batches for one 🏢 大厂真题 batch (the 接着刷 key-line step, A7): python3.12 zt/make_keyline_batches.py <batch> <agents>
→ zt/kl_in/kl_<batch>_<k>.json ([{id, code}], what verify_keylines_ext.py checks) and .txt (title, category, 题意, 整体思路,
numbered code). From zt/newset.json; problems that already have keylines/<id>.json are left out."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
B, NA = int(sys.argv[1]), int(sys.argv[2])
batch = {x['slug']: x['batch'] for x in json.load(open(os.path.join(HERE, 'picked.json'), encoding='utf-8'))}
probs = [p for p in json.load(open(os.path.join(HERE, 'newset.json'), encoding='utf-8'))
         if batch.get(p['slug']) == B and not os.path.exists(os.path.join(HERE, '..', 'keylines', p['id'] + '.json'))]
groups = [probs[k::NA] for k in range(NA)]
for k, ps in enumerate(groups, 1):
    if not ps:
        continue
    json.dump([{'id': p['id'], 'code': p['sols'][0]['c']} for p in ps], open(os.path.join(HERE, 'kl_in', 'kl_%d_%d.json' % (B, k)), 'w', encoding='utf-8'), ensure_ascii=False)
    out = []
    for p in ps:
        s = p['sols'][0]
        out += ['=== ID: %s' % p['id'], 'LeetCode #%s · %s（%s）· %s · 分类：%s' % (p['n'], p['name'], p['cn'], p['diff'], p['cat']),
                '题意：%s' % p['brief'], '整体思路：%s' % s['idea'], '代码：'] + \
               ['%3d| %s' % (i + 1, l) for i, l in enumerate(s['c'].split('\n'))] + ['']
    open(os.path.join(HERE, 'kl_in', 'kl_%d_%d.txt' % (B, k)), 'w', encoding='utf-8').write('\n'.join(out))
print('batch', B, '| to do', len(probs), '| per agent', [len(g) for g in groups])
