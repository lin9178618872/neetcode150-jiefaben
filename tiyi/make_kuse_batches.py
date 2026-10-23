"""Batches for ⭐ 关键行的用法: per problem its ★ solution (numbered, ★ on the key lines) and each key line with what the page
already says about it (line explanation, why it is key, the 招式 it belongs to). Writes <TIYI_IN>/kuse_N.txt and kuse_N.json.
Problems already written (tiyi/kuse/<id>.json) are left out.  usage: TIYI_IN=tiyi/in_kuse TIYI_NB=40 python make_kuse_batches.py"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import HERE, ROOT, page_data
IN_DIR = os.environ.get('TIYI_IN') or os.path.join(HERE, 'in_kuse')
os.makedirs(IN_DIR, exist_ok=True)
NB = int(os.environ.get('TIYI_NB', 40))
LIST = {'nc': 'NeetCode 150', 'carl': '代码随想录', 'ext': '接着刷', 'zt': '大厂真题'}
PATS = json.load(open(os.path.join(ROOT, 'keypat', 'patterns.json'), encoding='utf-8'))

def key_sol(p): return next((s for s in p.get('sols', []) if s.get('key')), None)

rows = [p for p in page_data() if key_sol(p) and not os.path.exists(os.path.join(HERE, 'kuse', p['id'] + '.json'))]
size = -(-len(rows) // NB) if rows else 1
n_lines = 0
for b in range(NB):
    part = rows[b * size:(b + 1) * size]
    if not part: continue
    json.dump([p['id'] for p in part], open(os.path.join(IN_DIR, 'kuse_%d.json' % (b + 1)), 'w', encoding='utf-8'))
    out = []
    for p in part:
        s = key_sol(p); lines = s['c'].split('\n'); keys = {k['l'] for k in s['key']}; ex = s.get('ex') or []
        out += ['=== ID: %s' % p['id'], '题目：%s · %s（%s）' % (LIST[p['src']], p['name'], p.get('cn') or ''), '解法（★ 是关键行）：']
        out += ['%3d %s %s' % (i + 1, '★' if i + 1 in keys else ' ', ln) for i, ln in enumerate(lines) if ln.strip()]
        if s.get('keysum'): out.append('这题关键行的口诀：' + s['keysum'])
        for j, k in enumerate(s['key']):
            n_lines += 1
            pat = PATS.get(k.get('p') or '')
            out += ['', '★ 关键行 %d：%s' % (j + 1, (lines[k['l'] - 1] if k['l'] <= len(lines) else '').strip()),
                    '  这一行在做什么：' + (ex[k['l'] - 1] if k['l'] <= len(ex) and ex[k['l'] - 1] else '（无）'),
                    '  为什么它最关键：' + (k.get('why') or '（无）')]
            if pat: out.append('  它属于的招式：%s——%s' % (pat['name'], pat['desc']))
        out.append('')
    open(os.path.join(IN_DIR, 'kuse_%d.txt' % (b + 1)), 'w', encoding='utf-8').write('\n'.join(out))
print('problems', len(rows), '| key lines', n_lines, '| batches', -(-len(rows) // size) if rows else 0, 'of', size)
