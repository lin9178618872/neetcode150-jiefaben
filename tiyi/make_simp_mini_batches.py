"""v188 拆开写法 on the 🧩 热身小题 too (the user: 「麻烦你把neetcode 150，代码随想录跟接着刷的热身小题都改成拆了的简单属于新手看的代码吧」),
like make_simp_batches.py (v186, 宝宝题 / 宝宝题 2 / 过渡题). A warm-up (tiyi/mini2/<id>.json) also carries the 🔍 宝宝题 ↔ 热身小题 table
(b2m: its m = the warm-up's lines), the 🔍 热身小题 ↔ 原题 table (m2s: m = the warm-up's lines, s = the first solution's) and the 🪜 steps
to the original (evo: lines of the original only). python make_simp_mini_batches.py → tiyi/in_simp/m_N.txt + m_N.json"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from common import page_data
from evo_common import main_sol
from make_simp_batches import bad_kinds, bad_lines

def todo():
    out = []
    for p in page_data():
        if p.get('src') not in ('nc', 'carl', 'ext'): continue
        f = os.path.join(HERE, 'mini2', p['id'] + '.json')
        if os.path.exists(f) and bad_kinds(json.load(open(f, encoding='utf-8')).get('code') or ''): out.append(p)
    return out

if __name__ == '__main__':
    clogic = json.load(open(os.path.join(HERE, 'clogic.json'), encoding='utf-8'))
    ps = todo(); per = int(os.environ.get('PER', 7))
    od = os.path.join(HERE, 'in_simp'); os.makedirs(od, exist_ok=True)
    num = lambda code: '\n'.join('%2d | %s' % (j, l) for j, l in enumerate(code.split('\n'), 1))
    k = 0
    for k, i in enumerate(range(0, len(ps), per), 1):
        txt, meta = [], []
        for p in ps[i:i + per]:
            c = json.load(open(os.path.join(HERE, 'mini2', p['id'] + '.json'), encoding='utf-8'))
            baby = json.load(open(os.path.join(HERE, 'baby2', p['id'] + '.json'), encoding='utf-8'))['code']
            sol = main_sol(p)['c'].rstrip('\n')
            cf = os.path.join(HERE, 'cwhy', p['id'] + '.json')
            cw = (json.load(open(cf, encoding='utf-8')).get('cards') or {}).get('mini') if os.path.exists(cf) else None
            lg = (clogic.get(p['id']) or {}).get('mini')
            txt.append(''.join([
                '=== %s mini（🧩 热身小题）\n' % p['id'],
                '题目：%s\n' % c.get('ask'),
                '要拆开的写法：%s（在第 %s 行）\n' % ('、'.join(bad_kinds(c['code'])), '、'.join(map(str, bad_lines(c['code'])))),
                '现在的答案（行号）：\n```\n%s\n```\n' % num(c['code']),
                '代码最多 %d 行（不算空行；最好不比原题解法长）。\n' % 14,
                '🍼 宝宝题的答案（b2m 的 b 行号用它，不要改它）：\n```\n%s\n```\n' % num(baby),
                '原题解法（m2s 的 s 行号、evo 的行号都用它，不要改它；它里面的写法不用拆）：\n```\n%s\n```\n' % num(sol),
                '现在的字段（原样复制再改）：\n```json\n%s\n```\n\n' % json.dumps({
                    'code': c['code'], 'ex': c.get('ex'), 'hint': c.get('hint'), 'idea': c.get('idea'), 'why': c.get('why'),
                    'en_hint': (c.get('en') or {}).get('hint'), 'cx_why': (c.get('cx') or {}).get('why'),
                    'logic': lg[:2] if lg else None, 'cwhy': cw, 'b2m_rows': (c.get('b2m') or {}).get('rows'),
                    'm2s_rows': (c.get('m2s') or {}).get('rows'), 'evo': c.get('evo')}, ensure_ascii=False, indent=1)]))
            meta.append({'id': p['id'], 'lv': 'mini', 'dir': 'mini2', 'old_code': c['code'], 'has_cwhy': cw is not None, 'has_logic': lg is not None})
        open(os.path.join(od, 'm_%d.txt' % k), 'w', encoding='utf-8').write(''.join(txt))
        json.dump(meta, open(os.path.join(od, 'm_%d.json' % k), 'w', encoding='utf-8'), ensure_ascii=False)
    print('batches', k, '| warm-ups', len(ps), {s: sum(1 for p in ps if p['src'] == s) for s in ('nc', 'carl', 'ext')})
