"""v136 ⬆️ 升级追问 (the user: 「把 neetcode 150，代码随想录，接着刷这三个标签里面的高频变形题目没有变成大厂变形题目的，麻烦加上变形题目，
那些普通变形题目的保留着」; chose all three lists): every ⭐ 面试最可能考的变形 card (build.rb m["star"]) that is a 🔀 变式 or a
🧭 方向练习 — not already a 🏢 大厂面试追问 — gets one harder 🏢 card that follows on from it. Writes tiyi/in_up/up_N.txt and
up_N.json ([{id}]), about PER cards per batch; problems that already have tiyi/up/<id>.json are left out.
`TIYI_ONLY` = a JSON list of ids to limit to."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import HERE, page_data
from verify_vary import main_solution
OUT = os.path.join(HERE, 'in_up'); os.makedirs(OUT, exist_ok=True)
PER = int(os.environ.get('TIYI_PER', 10))
FQ_LV = ['没有记录', '以前考过', '偶尔考', '常考', '高频', '超高频']

def lv_name(k):
    return {0: '🔀 变式 1', 1: '🔀 变式 2', 2: '🏢 大厂面试追问', 3: '🏢 大厂面试追问 2', 4: '🔀 变式 3', 5: '🏢 大厂面试追问 3'}.get(k, '🧭 方向练习 %d' % (k - 5))

def parents(p):
    """the ⭐ cards that are not 🏢 ones, in page order: [(k, card)]"""
    return [(k, v) for k, v in enumerate(p.get('vary') or []) if v and v.get('star') and k not in (2, 3, 5)]

def block(p, by):
    s = main_solution(p); ti = p.get('ti') or {}; ex = s.get('ex') or []
    ps = parents(p)
    out = ['=== ID: %s（要写 %d 张：%s）' % (p['id'], len(ps), '、'.join('从 v%d 升级' % k for k, _ in ps)),
           '题目：%s. %s（%s）· %s' % (p.get('n'), p['name'], p.get('cn') or '', p['diff'])]
    if ti.get('one'): out.append('题意：' + ti['one'])
    out += ['', '## 原题解法（「我的解法」，新题在它上面改；每行后面是它的解析）']
    out += ['  %2d| %s' % (i + 1, l) + (('    ← ' + ex[i]) if i < len(ex) and ex[i] else '') for i, l in enumerate(s['c'].split('\n'))]
    for k, v in ps:
        st = v['star']; q = by.get(st['id']) or {}
        out += ['', '## ✍️ 要从这张卡升级：v%d %s「%s」' % (k, lv_name(k), v['title']),
                '它为什么是 ⭐：和「%s」很像，那道题在大厂%s（最近半年 %s 家考过）' % (st['t'], FQ_LV[st['lv']], st.get('n') or 0),
                '原题 %s → 改成 %s' % (v.get('was'), v.get('now')), '题目：' + v.get('ask', ''), '它的答案代码：']
        out += ['      ' + l for l in (v.get('code') or '').split('\n')]
        if v.get('sim'): out.append('网站上和它相似的题：' + '；'.join('%s（%s）' % ((by.get(x['id']) or {}).get('name', x['id']), x.get('why', '')) for x in v['sim']))
    out += ['', '## 这道题已经有的卡（新题都不要和它们一样）']
    out += ['- %s「%s」：原题 %s → 改成 %s' % (lv_name(k), v['title'], v.get('was'), v.get('now')) for k, v in enumerate(p.get('vary') or []) if v]
    return '\n'.join(out) + '\n'

if __name__ == '__main__':
    D = page_data(); by = {p['id']: p for p in D}
    only = set(json.load(open(os.environ['TIYI_ONLY']))) if os.environ.get('TIYI_ONLY') else None
    rows = [p for p in D if p['src'] in ('nc', 'carl', 'ext') and parents(p) and (only is None or p['id'] in only)
            and not os.path.exists(os.path.join(HERE, 'up', p['id'] + '.json'))]
    batches, cur, n = [], [], 0
    for p in rows:
        k = len(parents(p))
        if cur and n + k > PER: batches.append(cur); cur, n = [], 0
        cur.append(p); n += k
    if cur: batches.append(cur)
    pre = os.environ.get('TIYI_PRE') or 'up_'
    for b, part in enumerate(batches, 1):
        json.dump([{'id': p['id']} for p in part], open(os.path.join(OUT, pre + '%d.json' % b), 'w', encoding='utf-8'))
        open(os.path.join(OUT, pre + '%d.txt' % b), 'w', encoding='utf-8').write('\n'.join(block(p, by) for p in part))
    print('problems', sum(len(x) for x in batches), '| cards', sum(len(parents(p)) for x in batches for p in x), '| batches', len(batches))
