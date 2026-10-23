"""Batches for the 热身小题: card meaning, solution summary, key lines and the main code of every problem."""
import json, os, sys
IN_DIR = os.environ.get('TIYI_IN') or os.path.join(os.path.dirname(os.path.abspath(__file__)), 'in')   # batches of one list can go elsewhere
os.makedirs(IN_DIR, exist_ok=True)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import HERE, page_data
NB = int(os.environ.get('TIYI_NB', 20))
LIST = {'nc': 'NeetCode 150', 'carl': '代码随想录', 'ext': '接着刷', 'zt': '大厂真题'}
rows = []
for p in page_data():
    pys = [s for s in p['sols'] if s['l'] == 'py']
    main = next((s for s in p['sols'] if s.get('tr')), None) or (pys[0] if pys else p['sols'][0])
    card = json.load(open(os.path.join(HERE, 'out', p['id'] + '.json'), encoding='utf-8'))
    sm = json.load(open(os.path.join(HERE, 'summary', p['id'] + '.json'), encoding='utf-8'))
    rows.append({'p': p, 's': main, 'card': card, 'sum': sm})
size = -(-len(rows) // NB)
for b in range(NB):
    part = rows[b * size:(b + 1) * size]
    json.dump([{'id': r['p']['id']} for r in part], open(os.path.join(IN_DIR, 'mini_%d.json' % (b + 1)), 'w', encoding='utf-8'), ensure_ascii=False)
    out = []
    for r in part:
        p, s, sm = r['p'], r['s'], r['sum']
        out += ['=== ID: %s' % p['id'], '%s · %s（%s）' % (LIST[p['src']], p['name'], p.get('cn') or ''),
                '题意：' + r['card']['one'],
                '解题总结：' + sm['sum'], '步骤：' + ' / '.join(sm['steps']), '技巧：' + ' / '.join(sm['tricks']),
                '关键行：' + '；'.join('第 %d 行 %s' % (k['l'], k.get('why', '')) for k in (s.get('key') or [])) if s.get('key') else '关键行：（无）',
                '主解法代码（%s）：' % ('Python' if s['l'] == 'py' else 'Java')]
        out += ['%3d | %s' % (i + 1, ln) for i, ln in enumerate(s['c'].split('\n')) if ln.strip()]
        out.append('')
    open(os.path.join(IN_DIR, 'mini_%d.txt' % (b + 1)), 'w', encoding='utf-8').write('\n'.join(out))
print('problems', len(rows), '| batches', NB, 'of', size)
