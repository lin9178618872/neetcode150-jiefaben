"""v142 ⏱️ 复杂度 (the user: 「给我写上neetcode 150，算法随想录跟接着刷里面的题目跟变形题你每条解法的算法复杂度」; chose 「只补缺的」):
batches for the agents of every card of nc / carl / ext that has no 时间 AND 空间 O(…) in its 面试时这样说 (m.talk) — all 🍼 / 🧩 /
🧗 cards, the 🔀 变式, and the 🏢 / 🧭 / ⬆️ cards whose talk says only one of them or neither. ~80 cards per batch, whole problems
→ tiyi/in_cx/cx_N.txt (each card's task and full answer code) + cx_N.json [{id, cards:[lv…]}]."""
import json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from common import page_data
from make_plain_batches import LV, card, params

def talk_cx(m):
    """时间 / 空间 O(…) said in the card's talk, as the page reads them (same regex as cardMmHTML)"""
    got = {}
    for k, o in re.findall(r'(时间|空间)[^O。；]{0,10}(O\((?:[^()]|\([^()]*\))*\))', str(m.get('talk') or '')):
        got.setdefault(k, o)
    return got

def need(m):
    g = talk_cx(m)
    return not ('时间' in g and '空间' in g)

if __name__ == '__main__':
    per = int(os.environ.get('PER', 80))
    ps = [p for p in page_data() if p['src'] in ('nc', 'carl', 'ext')]
    out = os.path.join(HERE, 'in_cx'); os.makedirs(out, exist_ok=True)
    batches, cur, cn = [], [], 0
    for p in ps:
        lvs = [lv for lv, _ in LV if card(p, lv) and not card(p, lv).get('skip') and need(card(p, lv))]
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
                m = card(p, lv); name = dict(LV)[lv]; tot += 1
                txt.append('--- 卡 %s：%s「%s」\n' % (lv, name, m['title']))
                if m.get('was'): txt.append('原题 %s → 改成 %s\n' % (m['was'], m['now']))
                if m.get('q'): txt.append('面试官问：%s\n' % m['q'])
                txt.append('题目：%s\n参数：%s\n' % (m['ask'], '、'.join(params(m))))
                g = talk_cx(m)
                if g: txt.append('（这张卡的「面试时这样说」里只写了：%s，另一个没写）\n' % '、'.join(k + ' ' + o for k, o in g.items()))
                txt.append('答案代码：\n```python\n%s\n```\n' % m['code'].rstrip())
            txt.append('\n')
        open(os.path.join(out, 'cx_%d.txt' % n), 'w', encoding='utf-8').write(''.join(txt))
        json.dump([{'id': p['id'], 'cards': lvs} for p, lvs in part], open(os.path.join(out, 'cx_%d.json' % n), 'w'))
    print('cards', tot, '| problems', sum(len(b) for b in batches), '| batches', len(batches))
