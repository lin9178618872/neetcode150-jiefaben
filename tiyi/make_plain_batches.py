"""v125 📖 大白话题意 (the user: 「我看不懂里面题目的意思…给我造个解析专门简单解析一下题目什么意思的，只解析 neetcode 150 的全部题目」,
then chose every small card): batches for the agents, 5 NeetCode 150 problems each → tiyi/in_plain/plain_N.txt / .json.
Each block lists the problem's cards in page order with the card's task, its parameters and its first two examples."""
import json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from common import page_data
from verify_vary import pyrepr
LV = [('baby', '🍼 宝宝题'), ('mini', '🧩 热身小题'), ('mid', '🧗 进阶小题'), ('v2', '🏢 大厂面试追问'), ('v3', '🏢 大厂面试追问 2'),
      ('v5', '🏢 大厂面试追问 3'), ('v0', '🔀 变式 1'), ('v1', '🔀 变式 2'), ('v4', '🔀 变式 3'),
      ('v6', '🧭 方向练习 1'), ('v7', '🧭 方向练习 2'), ('v8', '🧭 方向练习 3'), ('v9', '🧭 方向练习 4'), ('v10', '🧭 方向练习 5'),
      ('u0', '⬆️ 升级追问 1'), ('u1', '⬆️ 升级追问 2')]   # v136: the 🏢 cards grown from a ⭐ card (p.up)   # v129: the 🧭 cards (NeetCode 150)
NEW = {'v6', 'v7', 'v8', 'v9', 'v10'}   # v131: one 接着刷 problem has five

def card(p, lv):
    if lv[0] == 'u': return (p.get('up') or [])[int(lv[1:])] if len(p.get('up') or []) > int(lv[1:]) else None
    return (p.get('vary') or [None] * 6)[int(lv[1:])] if lv[0] == 'v' and len(p.get('vary') or []) > int(lv[1:]) else p.get(lv) if lv[0] != 'v' else None

def params(m):
    t = (m.get('tests') or [{}])[0]
    if 'ops' in t: return ['（设计题：一串操作）']
    if isinstance(t.get('in'), dict): return list(t['in'])
    mm = re.search(r'def\s+%s\s*\(([^)]*)\)' % re.escape(str(m.get('fn'))), m.get('code') or '')
    if not mm: return []
    parts, depth, cur = [], 0, ''
    for ch in mm.group(1):           # split on the commas outside brackets: dict[str, int] is one annotation
        depth += ch in '[(' ; depth -= ch in '])'
        if ch == ',' and depth == 0: parts.append(cur); cur = ''
        else: cur += ch
    parts.append(cur)
    return [a.split(':')[0].split('=')[0].strip() for a in parts if a.strip() and a.strip() != 'self']

def call(m, t):
    if 'ops' in t:
        a = t.get('args') or []
        return ', '.join('%s(%s)' % (o, ', '.join(pyrepr(x) for x in (a[k] if k < len(a) else []))) for k, o in enumerate(t['ops']))
    if isinstance(t.get('in'), dict): return '%s(%s)' % (m['fn'], ', '.join('%s=%s' % (k, pyrepr(x)) for k, x in t['in'].items()))
    return '%s(%s)' % (m['fn'], ', '.join(pyrepr(x) for x in (t.get('in') or [])))

if __name__ == '__main__':
    # default: the NeetCode 150 (plain_N, 5 per batch); `make_plain_batches.py carl ext` → 代码随想录 + 接着刷 (plainx_N, 6 per batch)
    # `make_plain_batches.py new` → v129: only the new 🧭 方向练习 cards of the NeetCode 150 (plainn_N, ~40 cards per batch), to add to tiyi/plain/<id>.json
    new = sys.argv[1:2] in (['new'], ['up'])          # v130: `new carl` → the 🧭 cards of 代码随想录 (plainn_carl_N); v136: `up nc carl ext` → the ⬆️ cards (plainu_N)
    upm = sys.argv[1:2] == ['up']
    if upm: NEW = {'u0', 'u1'}
    srcs = (sys.argv[2:] or ['nc']) if new else sys.argv[1:] or ['nc']
    nc = [p for p in page_data() if p['src'] in srcs and (not new or (p.get('up') if upm else len(p.get('vary') or []) > 6))]
    pre, per = ('plainu', 24) if upm else ('plainn' + ('' if srcs == ['nc'] else '_' + '_'.join(srcs)), 16) if new else ('plain', 5) if srcs == ['nc'] else ('plainx', 6)
    out = os.path.join(HERE, 'in_plain'); os.makedirs(out, exist_ok=True); os.makedirs(os.path.join(HERE, 'plain_cards'), exist_ok=True)
    n = 0
    for b in range(0, len(nc), per):
        part = nc[b:b + per]; n += 1; txt = []
        for p in part:
            ti = p.get('ti') or {}
            txt.append('=== ID: %s\n原题：%s. %s（%s）\n原题一句话：%s\n' % (p['id'], p.get('n'), p.get('name'), p.get('cn'), ti.get('one', '')))
            for lv, name in LV:
                m = card(p, lv)
                if not m or (new and lv not in NEW): continue
                txt.append('--- 卡 %s：%s「%s」\n' % (lv, name, m['title']))
                if m.get('was'): txt.append('原题 %s → 改成 %s\n' % (m['was'], m['now']))
                if m.get('q'): txt.append('面试官问：%s\n' % m['q'])
                txt.append('题目：%s\n参数：%s\n' % (m['ask'], '、'.join(params(m))))
                for k, t in enumerate((m.get('tests') or [])[:2]):
                    txt.append('例子 %d：%s → %s\n' % (k, call(m, t), pyrepr(t.get('out'))))
            txt.append('\n')
        open(os.path.join(out, '%s_%d.txt' % (pre, n)), 'w', encoding='utf-8').write(''.join(txt))
        json.dump([{'id': p['id']} for p in part], open(os.path.join(out, '%s_%d.json' % (pre, n)), 'w'))
        for p in part:   # each card's answer code and examples, for the agents to run
            cs = {lv: {k: card(p, lv).get(k) for k in ('fn', 'code', 'tests')} for lv, _ in LV if card(p, lv)}
            json.dump(cs, open(os.path.join(HERE, 'plain_cards', p['id'] + '.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('problems', len(nc), '| batches', n)
