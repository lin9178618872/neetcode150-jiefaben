"""逻辑清单 for the ⭐ 高频变形题 cards (m.star on p.vary / p.up) of NeetCode 150, 代码随想录, 接着刷 — the 18 logic types of the 原题逻辑清单.
→ in_sv/<name>.txt (per card: title, what changed, task, ANSWER CODE) + in_sv/<name>.json {id: {lv: code}};
answers star_logic/<name>.json {id: {lv: [type, how]}} checked by verify_sv.py"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from common import page_data
from make_plain_batches import LV, card
def stars(p):
    return [(lv, nm, card(p, lv)) for lv, nm in LV if lv[0] in 'vu' and card(p, lv) and card(p, lv).get('code') and card(p, lv).get('star')]
if __name__ == '__main__':
    todo = [(p, stars(p)) for p in page_data() if p['src'] in ('nc', 'carl', 'ext')]
    todo = [x for x in todo if x[1]]
    groups, cur, n = [], [], 0
    for x in todo:
        cur.append(x); n += len(x[1])
        if n >= 70: groups.append(cur); cur, n = [], 0
    if cur: groups.append(cur)
    for k, g in enumerate(groups):
        name = 'sv_%d' % (k + 1); txt, meta = [], {}
        for p, cs in g:
            meta[p['id']] = {}
            txt.append('=== %s\n原题：%s %s（%s）' % (p['id'], p.get('n'), p.get('cn') or p['name'], p['cat']))
            for lv, nm, m in cs:
                meta[p['id']][lv] = m['code']
                head = '--- 卡 %s：%s「%s」' % (lv, nm, m.get('title', ''))
                if m.get('was'): head += '  原题 %s → 改成 %s' % (m['was'], m['now'])
                txt.append(head + '\n题目：%s\n答案代码：\n%s' % ((m.get('ask') or '')[:220], m['code'].rstrip()))
            txt.append('')
        open(os.path.join(HERE, 'in_sv', name + '.txt'), 'w', encoding='utf-8').write('\n'.join(txt))
        json.dump(meta, open(os.path.join(HERE, 'in_sv', name + '.json'), 'w', encoding='utf-8'), ensure_ascii=False)
    print('batches', len(groups), 'cards', sum(sum(len(cs) for _, cs in g) for g in groups))
