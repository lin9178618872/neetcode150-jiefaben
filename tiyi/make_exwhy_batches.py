"""Batches for the 🤔 例子讲解: every card's examples (first two tests) with the card's question and its reference answer code.
Writes <TIYI_IN>/exwhy_N.txt (for the writer) and exwhy_N.json (ids, for verify_exwhy.py). Problems already written
(tiyi/exwhy/<id>.json) and the unreleased 大厂真题 batches (not in zt/release.json) are left out.
usage: TIYI_IN=tiyi/in_exwhy TIYI_NB=55 python make_exwhy_batches.py   (ZT_ALSO=4 TIYI_IN=tiyi/in_exwhy4 TIYI_NB=22: 大厂真题 batch 4 before its release)"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import HERE, ROOT, page_data
from exwhy_common import CARD_NAME, pyrepr, call, cards, examples
IN_DIR = os.environ.get('TIYI_IN') or os.path.join(HERE, 'in_exwhy')
os.makedirs(IN_DIR, exist_ok=True)
NB = int(os.environ.get('TIYI_NB', 55))
LIST = {'nc': 'NeetCode 150', 'carl': '代码随想录', 'ext': '接着刷', 'zt': '大厂真题'}
rel = json.load(open(os.path.join(ROOT, 'zt', 'release.json')))['batches'] + [int(x) for x in os.environ.get('ZT_ALSO', '').split(',') if x]   # ZT_ALSO=4: a batch about to be released
skip = set()
for b in range(1, 10):
    f = os.path.join(ROOT, 'zt', 'ids_%d.json' % b)
    if os.path.exists(f) and b not in rel: skip |= set(json.load(open(f)))
rows = [p for p in page_data() if p['id'] not in skip and cards(p) and not os.path.exists(os.path.join(HERE, 'exwhy', p['id'] + '.json'))]
size = -(-len(rows) // NB)
n_ex = 0
for b in range(NB):
    part = rows[b * size:(b + 1) * size]
    if not part: continue
    json.dump([p['id'] for p in part], open(os.path.join(IN_DIR, 'exwhy_%d.json' % (b + 1)), 'w', encoding='utf-8'))
    out = []
    for p in part:
        out += ['=== ID: %s' % p['id'], '原题：%s · %s（%s）' % (LIST[p['src']], p['name'], p.get('cn') or '')]
        for lv, m in cards(p):
            out += ['', '--- %s「%s」  （写进 JSON 的 %s）' % (CARD_NAME[lv], m['title'], lv if lv in ('baby', 'mini') else 'vary[%s]' % lv[1:])]
            if m.get('q'): out.append('面试官追问：' + m['q'])
            if m.get('was'): out.append('原题是：%s ；这道改成：%s' % (m['was'], m['now']))
            out.append('题目：' + m['ask'])
            for i, t in enumerate(examples(m)):
                out.append('例子 %d：%s  →  %s' % (i + 1, call(m, t), pyrepr(t['out'])))
                n_ex += 1
            out += ['参考答案代码（只给你核对答案用）：', m.get('code') or '（无）']
        out.append('')
    open(os.path.join(IN_DIR, 'exwhy_%d.txt' % (b + 1)), 'w', encoding='utf-8').write('\n'.join(out))
print('problems', len(rows), '| examples', n_ex, '| batches', -(-len(rows) // size) if rows else 0, 'of', size, '| left out (unreleased zt)', len(skip))
