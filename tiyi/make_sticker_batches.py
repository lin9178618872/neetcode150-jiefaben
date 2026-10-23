"""Batches for the 记忆贴纸: tiyi/in/stk_N.txt (for the helper) and stk_N.json (for verify_sticker.py). Neighbours stay together."""
import json, os, sys
IN_DIR = os.environ.get('TIYI_IN') or os.path.join(os.path.dirname(os.path.abspath(__file__)), 'in')   # batches of one list can go elsewhere
os.makedirs(IN_DIR, exist_ok=True)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import HERE, page_data
NB = int(os.environ.get('TIYI_NB', 7))
LIST = {'nc': 'NeetCode 150', 'carl': '代码随想录', 'ext': '接着刷', 'zt': '大厂真题'}
rows = []
for p in page_data():
    c = json.load(open(os.path.join(HERE, 'out', p['id'] + '.json'), encoding='utf-8'))
    rows.append({'id': p['id'], 'name': p['name'], 'cn': p.get('cn') or '', 'list': LIST[p['src']], 'cat': p['cat'], 'one': c['one'], 'story': __import__('re').sub(r'^(打个比方|打比方|比方说)[：:，,]\s*', '', c['story'])})
size = -(-len(rows) // NB)
for b in range(NB):
    part = rows[b * size:(b + 1) * size]
    json.dump([{'id': r['id'], 'name': r['name'] + ' ' + r['cn']} for r in part], open(os.path.join(IN_DIR, 'stk_%d.json' % (b + 1)), 'w', encoding='utf-8'), ensure_ascii=False)
    out = []
    for r in part:
        out += ['=== ID: %s' % r['id'], '%s · %s · %s（%s）' % (r['list'], r['cat'], r['name'], r['cn']), '一句话：' + r['one'], '打个比方：' + r['story'], '']
    open(os.path.join(IN_DIR, 'stk_%d.txt' % (b + 1)), 'w', encoding='utf-8').write('\n'.join(out))
print('problems', len(rows), '| batches', NB, 'of', size)
