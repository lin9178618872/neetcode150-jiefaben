"""Batches for the 题意动画 scripts: tiyi/in/anim_N.txt (card + statement, for the helper) and anim_N.json (for verify_anim.py)."""
import json, os, re, sys
IN_DIR = os.environ.get('TIYI_IN') or os.path.join(os.path.dirname(os.path.abspath(__file__)), 'in')   # batches of one list can go elsewhere
os.makedirs(IN_DIR, exist_ok=True)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import HERE, page_data, slug, statement

NB = int(os.environ.get('TIYI_NB', 20))
LIST = {'nc': 'NeetCode 150', 'carl': '代码随想录', 'ext': '接着刷', 'zt': '大厂真题'}
rows = []
for p in page_data():
    q, t_old = statement(p)
    fx = os.path.join(HERE, 'q_fix', slug(p) + '.json')
    text = json.load(open(fx, encoding='utf-8'))['text'] if os.path.exists(fx) and not q.get('text_from') else t_old
    text = re.sub(r'[ \t]+\n', '\n', re.sub(r'\n{3,}', '\n\n', re.sub(r'\n\s*\n\t• ', '\n• ', text))).strip()
    card = json.load(open(os.path.join(HERE, 'out', p['id'] + '.json'), encoding='utf-8'))
    rows.append({'p': p, 'card': card, 'text': text})
size = -(-len(rows) // NB)
for b in range(NB):
    part = rows[b * size:(b + 1) * size]
    json.dump([{'id': r['p']['id'], 'ex_in': r['card']['ex']['in'], 'ex_out': r['card']['ex']['out'],
                'text': ' '.join([r['p'].get('cn') or '', r['p']['name'], r['text']])} for r in part],
              open(os.path.join(IN_DIR, 'anim_%d.json' % (b + 1)), 'w', encoding='utf-8'), ensure_ascii=False)
    out = []
    for r in part:
        p = r['p']
        out += ['=== ID: %s' % p['id'], '%s · %s（%s）' % (LIST[p['src']], p['name'], p.get('cn') or ''),
                '题意卡（照着它的例子 ex 演）：', json.dumps(r['card'], ensure_ascii=False), '题目原文：', r['text'], '']
    open(os.path.join(IN_DIR, 'anim_%d.txt' % (b + 1)), 'w', encoding='utf-8').write('\n'.join(out))
print('problems', len(rows), '| batches', NB, 'of', size)
