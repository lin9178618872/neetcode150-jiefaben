"""Batches for the 解题总结: the main solution of every problem (the one with the recorded run) with its line explanations,
整体思路, 复杂度 and key lines. tiyi/in/sum_N.txt (for the helper) and sum_N.json (for verify_summary.py)."""
import json, os, sys
IN_DIR = os.environ.get('TIYI_IN') or os.path.join(os.path.dirname(os.path.abspath(__file__)), 'in')   # batches of one list can go elsewhere
os.makedirs(IN_DIR, exist_ok=True)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import HERE, page_data
NB = int(os.environ.get('TIYI_NB', 16))
LIST = {'nc': 'NeetCode 150', 'carl': '代码随想录', 'ext': '接着刷', 'zt': '大厂真题'}
rows = []
for p in page_data():
    pys = [s for s in p['sols'] if s['l'] == 'py']
    main = next((s for s in p['sols'] if s.get('tr')), None) or (pys[0] if pys else p['sols'][0])
    card = json.load(open(os.path.join(HERE, 'out', p['id'] + '.json'), encoding='utf-8'))
    rows.append({'p': p, 's': main, 'card': card})
size = -(-len(rows) // NB)
for b in range(NB):
    part = rows[b * size:(b + 1) * size]
    json.dump([{'id': r['p']['id'], 'name': r['p']['name'] + ' ' + (r['p'].get('cn') or ''), 'cx': r['s'].get('cx') or '', 'code': r['s']['c']} for r in part],   # verify_summary.py needs the code
              open(os.path.join(IN_DIR, 'sum_%d.json' % (b + 1)), 'w', encoding='utf-8'), ensure_ascii=False)
    out = []
    for r in part:
        p, s = r['p'], r['s']
        lines = s['c'].split('\n'); ex = s.get('ex') or []
        out += ['=== ID: %s' % p['id'], '%s · %s（%s）' % (LIST[p['src']], p['name'], p.get('cn') or ''),
                '题意：' + r['card']['one'],
                '整体思路：' + (s.get('idea') or '（无）'),
                '复杂度（页面上标的）：' + (s.get('cx') or '（无）'),
                '这题的关键：' + (s.get('keysum') or '（无）') + ''.join('\n  ★ 第 %d 行：%s' % (k['l'], k.get('why', '')) for k in (s.get('key') or [])),
                '代码（行号 | 代码 | 这一行的解析）：']
        for i, ln in enumerate(lines):
            if ln.strip():
                out.append('%3d | %s%s' % (i + 1, ln, ('    ← ' + ex[i]) if i < len(ex) and ex[i] else ''))
        out.append('')
    open(os.path.join(IN_DIR, 'sum_%d.txt' % (b + 1)), 'w', encoding='utf-8').write('\n'.join(out))
print('problems', len(rows), '| batches', NB, 'of', size)
