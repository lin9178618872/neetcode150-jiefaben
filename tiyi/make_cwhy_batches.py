"""v155 🤔 代码为什么这样写 on the cards (the user: 「你把里面前三个主题的宝宝题，热身小题还有高频的变形题都写成为什么代码这样写吧」):
every 🍼 baby, 🧩 mini and ⭐ variant / ⬆️ card (m.star) of nc / carl / ext; v156 also the 🔹 中频 cards (m.midf, the user:
「把中频变形题也都加上为什么代码这样写吧」). Batches for the agents —
  tiyi/in_cwhy/<name>.txt   per card: its task and its answer code with line numbers (as the page shows it: comments out)
  tiyi/in_cwhy/<name>.json  [{id, lvs}] for tiyi/verify_cwhy.py
usage: LINES=700 make_cwhy_batches.py   (every card not yet in tiyi/cwhy/ → c_N, whole problems, about LINES code lines each)"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from common import page_data
from make_plain_batches import LV, card
from evo_common import need_lines

KINDS = {'baby': (2, 5), 'mini': (3, 6)}    # how many points a card gets; the ⭐ cards 3–7

def cards(p):
    """[(lv, name, m)] — the cards of p that get a 🤔"""
    return [(lv, nm, card(p, lv)) for lv, nm in LV if card(p, lv) and card(p, lv).get('code') and
            (lv in KINDS or (lv[0] in 'vu' and (card(p, lv).get('star') or card(p, lv).get('midf'))))]

def done(pid):
    f = os.path.join(HERE, 'cwhy', pid + '.json')
    return set((json.load(open(f, encoding='utf-8')).get('cards') or {})) if os.path.exists(f) else set()

def block(p, lv, nm, m):
    code = m['code'].rstrip('\n')
    t = '--- 卡 %s：%s「%s」（points %d–%d 条）\n' % (lv, nm, m.get('title', ''), *KINDS.get(lv, (3, 7)))
    if m.get('was'): t += '原题 %s → 改成 %s\n' % (m['was'], m['now'])
    if m.get('q'): t += '面试官问：%s\n' % m['q']
    t += '题目：%s\n答案代码（行号就是 lines 要写的）：\n%s\n\n' % (m.get('ask', ''), '\n'.join('%2d | %s' % (j + 1, l) for j, l in enumerate(code.split('\n'))))
    return t

if __name__ == '__main__':
    ps = [p for p in page_data() if p['src'] in ('nc', 'carl', 'ext')]
    todo = []
    for p in ps:
        cs = [c for c in cards(p) if c[0] not in done(p['id'])]
        if cs: todo.append((p, cs, sum(len(need_lines(c[2]['code'])) for c in cs)))
    lim = int(os.environ.get('LINES', 700)); name = os.environ.get('NAME', 'c')
    groups, cur, n = [], [], 0
    for x in todo:
        cur.append(x); n += x[2]
        if n >= lim: groups.append(cur); cur, n = [], 0
    if cur: groups.append(cur)
    out = os.path.join(HERE, 'in_cwhy'); os.makedirs(out, exist_ok=True)
    for k, g in enumerate(groups, 1):
        txt = ''
        for p, cs, _ in g:
            txt += '=== ID: %s（原题 %s. %s）\n' % (p['id'], p.get('n'), p.get('cn') or p['name']) + ''.join(block(p, *c) for c in cs)
        open(os.path.join(out, '%s_%d.txt' % (name, k)), 'w', encoding='utf-8').write(txt)
        json.dump([{'id': p['id'], 'lvs': [c[0] for c in cs]} for p, cs, _ in g], open(os.path.join(out, '%s_%d.json' % (name, k)), 'w', encoding='utf-8'), ensure_ascii=False)
    print('batches', len(groups), '| problems', len(todo), '| cards', sum(len(x[1]) for x in todo), '| lines', sum(x[2] for x in todo))
