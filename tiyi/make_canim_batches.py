"""v162 🎬 题目动画 on the cards (the user: 「你把前三个主题的宝宝题，热身小题，原题跟高频率变形题的题目全部加上动画」; the 原题 already had
theirs, tiyi/anim): every 🍼 baby, 🧩 mini and ⭐ card (m.star) of nc / carl / ext gets a 题意动画 — the card's own example acted out,
in the same format as the problem's (README_anim.md); v163 also the 🔹 中频 cards (m.midf, the user: 「把中频变形题也都加上题目动画吧」). Batches for the agents —
  tiyi/in_canim/<name>.txt   per card: its task, its 📖 大白话 and the example to act out (input → output)
  tiyi/in_canim/<name>.json  [{id, lv, ex_in, ex_out, text}] for tiyi/verify_canim.py
usage: PER=50 make_canim_batches.py   (every card not yet in tiyi/canim/ → a_N, whole problems)"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from common import page_data
from make_plain_batches import LV, card

def cards(p):
    """[(lv, name, m)] — the cards of p that get a 🎬"""
    return [(lv, nm, card(p, lv)) for lv, nm in LV if card(p, lv) and card(p, lv).get('code') and
            (lv in ('baby', 'mini') or (lv[0] in 'vu' and (card(p, lv).get('star') or card(p, lv).get('midf'))))]

def done(pid):
    f = os.path.join(HERE, 'canim', pid + '.json')
    return set((json.load(open(f, encoding='utf-8')).get('cards') or {})) if os.path.exists(f) else set()

def example(m):
    """the example the card's 📖 walks through (plain.k): (input text, output text) — Python-ish, the way the card shows them"""
    tests = m.get('tests') or [{}]
    t = tests[min(len(tests) - 1, ((m.get('plain') or {}).get('k') or 0))]
    J = lambda v: json.dumps(v, ensure_ascii=False)
    if 'ops' in t:
        ex_in = '操作 %s，参数 %s' % (J(t.get('ops')), J(t.get('args')))
        return ex_in, J(t.get('out', t.get('outs')))
    ins = t.get('in')
    if isinstance(ins, dict): ex_in = ', '.join('%s = %s' % (k, J(v)) for k, v in ins.items())
    else: ex_in = ', '.join(J(v) for v in (ins if isinstance(ins, list) else [ins]))
    flat = json.dumps(ins)
    if flat.count(',') > 60: ex_in = ex_in[:400] + ' …'          # a long input: only the part told need be shown
    return ex_in, J(t.get('out'))

def block(p, lv, nm, m):
    pl = m.get('plain') or {}
    ex_in, ex_out = example(m)
    t = '--- 卡 %s：%s「%s」\n' % (lv, nm, m.get('title', ''))
    if m.get('was'): t += '原题 %s → 改成 %s\n' % (m['was'], m['now'])
    t += '题目：%s\n' % m.get('ask', '')
    for k, lab in (('one', '一句话'), ('story', '打个比方'), ('want', '交出')):
        if pl.get(k): t += '%s：%s\n' % (lab, pl[k])
    if pl.get('give'): t += '给你：%s\n' % '；'.join(pl['give'])
    if pl.get('watch'): t += '别弄错：%s\n' % '；'.join(pl['watch'])
    t += '要演的例子（ex）：输入 %s → 输出 %s\n' % (ex_in, ex_out)
    if pl.get('walk'): t += '用这个例子走一遍（照着它演）：%s\n' % pl['walk'].replace('\n', ' ')
    return t + '\n', {'id': p['id'], 'lv': lv, 'ex_in': ex_in, 'ex_out': ex_out,
                      'text': ' '.join(str(x) for x in [m.get('title'), m.get('ask'), m.get('was'), m.get('now'), m.get('q'), json.dumps(pl, ensure_ascii=False), p.get('name'), p.get('cn')] if x)}

if __name__ == '__main__':
    ps = [p for p in page_data() if p['src'] in ('nc', 'carl', 'ext')]
    todo = [(p, [c for c in cards(p) if c[0] not in done(p['id'])]) for p in ps]
    todo = [x for x in todo if x[1]]
    per, name = int(os.environ.get('PER', 50)), os.environ.get('NAME', 'a')
    groups, cur, n = [], [], 0
    for x in todo:
        cur.append(x); n += len(x[1])
        if n >= per: groups.append(cur); cur, n = [], 0
    if cur: groups.append(cur)
    out = os.path.join(HERE, 'in_canim'); os.makedirs(out, exist_ok=True)
    for k, g in enumerate(groups, 1):
        txt, rows = '', []
        for p, cs in g:
            txt += '=== ID: %s（原题 %s. %s）\n' % (p['id'], p.get('n'), p.get('cn') or p['name'])
            for c in cs:
                s, r = block(p, *c); txt += s; rows.append(r)
        open(os.path.join(out, '%s_%d.txt' % (name, k)), 'w', encoding='utf-8').write(txt)
        json.dump(rows, open(os.path.join(out, '%s_%d.json' % (name, k)), 'w', encoding='utf-8'), ensure_ascii=False)
    print('batches', len(groups), '| problems', len(todo), '| cards', sum(len(x[1]) for x in todo))
