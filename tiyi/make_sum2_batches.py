"""Batches for the 📝 总结 (how one card becomes the next): per problem the 🍼 and 🧩 cards (question + numbered answer) and, for
each 🔀/🏢 card, the question change (was / now) and its answer with every changed line marked against 「我的解法」.
Writes <TIYI_IN>/sum2_N.txt and sum2_N.json (ids, for verify_sum2.py); problems already written (tiyi/sum2/<id>.json) are left out.
usage: TIYI_IN=tiyi/in_sum2 TIYI_NB=50 python make_sum2_batches.py"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import HERE, page_data
IN_DIR = os.environ.get('TIYI_IN') or os.path.join(HERE, 'in_sum2')
os.makedirs(IN_DIR, exist_ok=True)
NB = int(os.environ.get('TIYI_NB', 50))
LIST = {'nc': 'NeetCode 150', 'carl': '代码随想录', 'ext': '接着刷', 'zt': '大厂真题'}
VNAME = ['🔀 变形题 1', '🔀 变形题 2', '🏢 大厂面试追问']

def numbered(code):
    return '\n'.join('%3d  %s' % (i + 1, ln) for i, ln in enumerate((code or '').split('\n')) if ln.strip())

def marked(m):
    out, marks = [], m.get('marks') or {}
    for i, ln in enumerate((m.get('code') or '').split('\n')):
        if not ln.strip(): continue
        mk = marks.get(str(i + 1))
        tag = '[新加]' if mk and mk.get('t') == 'new' else '[改了]' if mk else '      '
        out.append('%3d %s %s' % (i + 1, tag, ln) + ('      ← 原来是：%s' % mk['was'].strip() if mk and mk.get('was') else ''))
    if m.get('gone'): out.append('  「我的解法」里拿掉的行：' + ' ｜ '.join(g.strip() for g in m['gone']))
    return '\n'.join(out)

rows = [p for p in page_data() if (p.get('baby') or p.get('vary')) and not os.path.exists(os.path.join(HERE, 'sum2', p['id'] + '.json'))]
size = -(-len(rows) // NB) if rows else 1
for b in range(NB):
    part = rows[b * size:(b + 1) * size]
    if not part: continue
    json.dump([p['id'] for p in part], open(os.path.join(IN_DIR, 'sum2_%d.json' % (b + 1)), 'w', encoding='utf-8'))
    out = []
    for p in part:
        out += ['=== ID: %s' % p['id'], '原题：%s · %s（%s）' % (LIST[p['src']], p['name'], p.get('cn') or '')]
        if p.get('baby') and p.get('mini'):
            bb, mm = p['baby'], p['mini']
            out += ['', '--- b2m：🍼 宝宝题 → 🧩 热身小题', '🍼 宝宝题「%s」：%s' % (bb['title'], bb['ask']), '🍼 答案：', numbered(bb.get('code')),
                    '🧩 热身小题「%s」：%s' % (mm['title'], mm['ask']), '🧩 答案：', numbered(mm.get('code'))]
            if mm.get('b2m'):
                out.append('（页面上已有的逐行对比说明，供参考）：' + ' ／ '.join(r['why'] for r in mm['b2m'].get('rows', []) if r.get('why')))
        for k, v in enumerate(p.get('vary') or []):
            out += ['', '--- vary[%d]：原题 → %s「%s」' % (k, VNAME[k] if k < 3 else '变形题', v['title'])]
            if v.get('q'): out.append('面试官追问：' + v['q'])
            out += ['原题是：%s ；这道改成：%s' % (v.get('was', ''), v.get('now', '')), '题目：' + v['ask'],
                    '答案（[改了] / [新加] 是和「我的解法」比改过的行）：', marked(v)]
        out.append('')
    open(os.path.join(IN_DIR, 'sum2_%d.txt' % (b + 1)), 'w', encoding='utf-8').write('\n'.join(out))
print('problems', len(rows), '| batches', -(-len(rows) // size) if rows else 0, 'of', size)
