"""Second pass on the cards whose statement was cut off (bare '<' eaten) or whose statement states a hard requirement.
tiyi/in/fix_N.txt (current card + corrected full statement) and fix_N.json (for verify.py)."""
import json, os, glob, re, sys
IN_DIR = os.environ.get('TIYI_IN') or os.path.join(os.path.dirname(os.path.abspath(__file__)), 'in')   # batches of one list can go elsewhere
os.makedirs(IN_DIR, exist_ok=True)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import HERE, ROOT, page_data, slug, statement

NB = int(os.environ.get('TIYI_NB', 6))
ids = json.load(open(os.path.join(HERE, 'fix_ids.json'), encoding='utf-8'))
old = {}
for f in glob.glob(os.path.join(IN_DIR, 'batch_*.json')):
    for it in json.load(open(f, encoding='utf-8')):
        old[it['id']] = it
by = {p['id']: p for p in page_data()}
rows = []
for pid in ids:
    p = by[pid]
    q, t_old = statement(p)
    fx = os.path.join(HERE, 'q_fix', slug(p) + '.json')
    t_new = json.load(open(fx, encoding='utf-8'))['text'] if os.path.exists(fx) and not q.get('text_from') else t_old
    t_new = re.sub(r'\n\s*\n\t• ', '\n• ', t_new)
    t_new = re.sub(r'[ \t]+\n', '\n', re.sub(r'\n{3,}', '\n\n', t_new)).strip()
    card = json.load(open(os.path.join(HERE, 'out', pid + '.json'), encoding='utf-8'))
    rows.append({'id': pid, 'p': p, 'card': card, 'text': t_new, 'srcs': old[pid]['srcs'],
                 'chk': ' '.join([p.get('cn') or '', q.get('cn') or '', p['name'], t_new])})
size = -(-len(rows) // NB)
for b in range(NB):
    part = rows[b * size:(b + 1) * size]
    json.dump([{'id': r['id'], 'srcs': r['srcs'], 'text': r['chk']} for r in part],
              open(os.path.join(IN_DIR, 'fix_%d.json' % (b + 1)), 'w', encoding='utf-8'), ensure_ascii=False)
    out = []
    for r in part:
        p = r['p']
        out += ['=== ID: %s' % r['id'], '%s（%s）· LeetCode #%s' % (p['name'], p.get('cn') or '', p.get('n') or ''),
                '现在的卡片（tiyi/out/%s.json）：' % r['id'], json.dumps(r['card'], ensure_ascii=False),
                '可以用的例子（ex.src 写左边的名字）：']
        for lab, s in r['srcs'].items():
            out.append('  %s：输入 %s → 输出 %s%s' % (lab, s['in'], s['out'], ('（另外 ' + s['extra'] + '）') if s['extra'] else ''))
        out += ['题目原文（修正后的完整版）：', r['text'], '']
    open(os.path.join(IN_DIR, 'fix_%d.txt' % (b + 1)), 'w', encoding='utf-8').write('\n'.join(out))
print('cards to recheck', len(rows), '| batches', NB, 'of', size)
