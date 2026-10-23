"""Batches for the 热身小题 answer explanations: everything about the mini problem, and its answer code with line numbers.
Writes tiyi/in/miniex_N.json (ids + code, for verify_miniex.py) and tiyi/in/miniex_N.txt (for the writer)."""
import json, os, sys
IN_DIR = os.environ.get('TIYI_IN') or os.path.join(os.path.dirname(os.path.abspath(__file__)), 'in')   # batches of one list can go elsewhere
os.makedirs(IN_DIR, exist_ok=True)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import HERE, page_data
NB = int(os.environ.get('TIYI_NB', 20))
LIST = {'nc': 'NeetCode 150', 'carl': '代码随想录', 'ext': '接着刷', 'zt': '大厂真题'}
SEEDS = {'two-integer-sum', 'count-number-of-islands'}      # already written: the examples in README_miniex.md
def pyrepr(v):
    """the way the page shows a value (like Python): True / False / None, "text", [..], {"k": v}"""
    if v is None: return 'None'
    if v is True: return 'True'
    if v is False: return 'False'
    if isinstance(v, str): return json.dumps(v, ensure_ascii=False)
    if isinstance(v, list): return '[' + ', '.join(pyrepr(x) for x in v) + ']'
    if isinstance(v, dict): return '{' + ', '.join(json.dumps(k, ensure_ascii=False) + ': ' + pyrepr(x) for k, x in v.items()) + '}'
    return str(v)
def call(m, t):
    return '%s(%s)' % (m['fn'], ', '.join(pyrepr(a) for a in t['in']))
rows = []
for p in page_data():
    if p['id'] in SEEDS: continue
    m = json.load(open(os.path.join(HERE, 'mini', p['id'] + '.json'), encoding='utf-8'))
    card = json.load(open(os.path.join(HERE, 'out', p['id'] + '.json'), encoding='utf-8'))
    rows.append({'p': p, 'm': m, 'card': card})
size = -(-len(rows) // NB)
for b in range(NB):
    part = rows[b * size:(b + 1) * size]
    json.dump([{'id': r['p']['id'], 'code': r['m']['code']} for r in part], open(os.path.join(IN_DIR, 'miniex_%d.json' % (b + 1)), 'w', encoding='utf-8'), ensure_ascii=False)
    out = []
    for r in part:
        p, m = r['p'], r['m']
        t = m['tests'][0]
        lines = m['code'].split('\n')
        out += ['=== ID: %s' % p['id'], '原题：%s · %s（%s）' % (LIST[p['src']], p['name'], p.get('cn') or ''),
                '原题题意：' + r['card']['one'],
                '热身小题：' + m['title'], '小题题目：' + m['ask'],
                '例子（第 1 组测试，页面上就这样显示）：%s → %s' % (call(m, t), pyrepr(t['out'])),
                '提示：' + m['hint'], '怎么用到原题：' + m['bridge'],
                '参考答案代码（%d 行，ex 要正好 %d 句）：' % (len(lines), len(lines))]
        out += ['%3d | %s' % (i + 1, ln) for i, ln in enumerate(lines)]
        out.append('')
    open(os.path.join(IN_DIR, 'miniex_%d.txt' % (b + 1)), 'w', encoding='utf-8').write('\n'.join(out))
print('mini answers', len(rows), '| batches', NB, 'of', size)
