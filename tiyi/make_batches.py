"""Batches for the 小学生版题意 cards: tiyi/in/batch_N.txt (what the helper reads) + batch_N.json (what verify.py checks)."""
import json, os, sys
IN_DIR = os.environ.get('TIYI_IN') or os.path.join(os.path.dirname(os.path.abspath(__file__)), 'in')   # batches of one list can go elsewhere
os.makedirs(IN_DIR, exist_ok=True)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *

NB = int(os.environ.get('TIYI_NB', 20))
LIST = {'nc': 'NeetCode 150', 'carl': '代码随想录', 'ext': '接着刷', 'zt': '大厂真题'}
DIFF = {'Easy': '简单', 'Medium': '中等', 'Hard': '困难'}
d = page_data()
rows = []
for p in d:
    q, text = statement(p)
    srcs = {}
    a = anim_example(p)
    if a:
        srcs['动画'] = {'in': a[0], 'out': a[1], 'extra': a[2]}
    for lab, i, o in official_examples(text, p['id']):
        srcs[lab] = {'in': i, 'out': o, 'extra': ''}
    sol = next((s for s in p['sols'] if s.get('tr')), None) or next((s for s in p['sols'] if s['l'] == 'py'), p['sols'][0])
    sig = [ln.strip() for ln in sol['c'].split('\n') if ln.lstrip().startswith(('def ', 'class ')) and len(ln) - len(ln.lstrip()) <= 4 and not ln.startswith('class Solution')][:10]
    rows.append({'id': p['id'], 'p': p, 'q': q, 'text': text, 'srcs': srcs, 'sig': sig})

size = -(-len(rows) // NB)
for b in range(NB):
    part = rows[b * size:(b + 1) * size]
    json.dump([{'id': r['id'], 'srcs': r['srcs'], 'text': ' '.join([r['p'].get('cn') or '', r['q'].get('cn') or '', r['p']['name'], r['text']])} for r in part],
              open(os.path.join(IN_DIR, 'batch_%d.json' % (b + 1)), 'w', encoding='utf-8'), ensure_ascii=False)
    out = []
    for r in part:
        p, q = r['p'], r['q']
        out += ['=== ID: %s' % r['id'],
                '%s · LeetCode #%s · %s（%s）· %s · 分类：%s' % (LIST[p['src']], p.get('n') or q.get('n'), p['name'], p.get('cn') or q.get('cn') or '', DIFF.get(p['diff'], p['diff']), p['cat'])]
        if r['sig']:
            out.append('代码里的函数（参数名用这里的）：' + ' ｜ '.join(r['sig']))
        if p.get('brief'):
            out.append('已有的一句话题意（可参考，可改写）：' + p['brief'])
        out.append('可以用的例子（ex.src 就写左边的名字；有「动画」就优先用它）：')
        for lab, s in r['srcs'].items():
            out.append('  %s：输入 %s → 输出 %s%s' % (lab, s['in'], s['out'], ('（另外 ' + s['extra'] + '）') if s['extra'] else ''))
        out.append('题目原文（%s）：' % ('NeetCode 网站，英文' if q.get('text_from') else '力扣中文站'))
        out.append(r['text'])
        out.append('')
    open(os.path.join(IN_DIR, 'batch_%d.txt' % (b + 1)), 'w', encoding='utf-8').write('\n'.join(out))
print('problems', len(rows), '| batches', NB, 'of', size, '| with 动画 example', sum('动画' in r['srcs'] for r in rows))
