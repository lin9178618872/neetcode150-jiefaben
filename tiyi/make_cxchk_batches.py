"""v143 ⏱️ 复杂度核对 (the user: 「帮我在云端核对那3485张复杂度」): the cards whose 时间 / 空间 the page reads off their 面试时这样说
(m.talk says both) — batches for agents that work out each answer code's own complexity, say whether the talk got it right, and
write the same t / s / def / why as tiyi/cx (so these cards get a 「为什么」 too). ~80 cards per batch, whole problems →
tiyi/in_cxchk/chk_N.txt (task, the talk's claim, the talk itself, full answer code) + chk_N.json [{id, cards:[lv…]}].
Self-contained: the agents (in a cloud session) need nothing but these files, README_cxchk.md and verify_cxchk.py."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from common import page_data
from make_plain_batches import LV, card, params
from make_cx_batches import talk_cx, need

if __name__ == '__main__':
    per = int(os.environ.get('PER', 80))
    ps = [p for p in page_data() if p['src'] in ('nc', 'carl', 'ext')]
    out = os.path.join(HERE, 'in_cxchk'); os.makedirs(out, exist_ok=True)
    batches, cur, cn = [], [], 0
    for p in ps:
        lvs = [lv for lv, _ in LV if card(p, lv) and card(p, lv).get('code') and not need(card(p, lv))]
        if not lvs: continue
        cur.append((p, lvs)); cn += len(lvs)
        if cn >= per: batches.append(cur); cur, cn = [], 0
    if cur: batches.append(cur)
    tot = 0
    for n, part in enumerate(batches, 1):
        txt = []
        for p, lvs in part:
            txt.append('=== ID: %s\n原题：%s. %s（%s）\n' % (p['id'], p.get('n'), p.get('name'), p.get('cn')))
            for lv in lvs:
                m = card(p, lv); tot += 1; g = talk_cx(m)
                txt.append('--- 卡 %s：%s「%s」\n' % (lv, dict(LV)[lv], m['title']))
                if m.get('was'): txt.append('原题 %s → 改成 %s\n' % (m['was'], m['now']))
                if m.get('q'): txt.append('面试官问：%s\n' % m['q'])
                txt.append('题目：%s\n参数：%s\n' % (m['ask'], '、'.join(params(m))))
                txt.append('「面试时这样说」写的复杂度：时间 %s · 空间 %s\n' % (g['时间'], g['空间']))
                txt.append('「面试时这样说」原文：%s\n' % str(m.get('talk') or '').strip())
                txt.append('答案代码：\n```python\n%s\n```\n' % m['code'].rstrip())
            txt.append('\n')
        open(os.path.join(out, 'chk_%d.txt' % n), 'w', encoding='utf-8').write(''.join(txt))
        json.dump([{'id': p['id'], 'cards': lvs} for p, lvs in part], open(os.path.join(out, 'chk_%d.json' % n), 'w'))
    print('cards', tot, '| problems', sum(len(b) for b in batches), '| batches', len(batches))
