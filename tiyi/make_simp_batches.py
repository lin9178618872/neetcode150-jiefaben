"""v186 拆开「一行塞好几件事」的写法 (the user, with a screenshot of `return "留下" if n != val else "去掉"`: 「你帮我改这些宝宝题，
过渡题这类型复杂的题目简单点写好吗」 → chose 只改前三级 + 保留类型). The 🍼 宝宝题 (tiyi/baby2), 🍼 宝宝题 2 (tiyi/bb2) and 🌉 过渡题
(tiyi/brg) whose answer uses `a if c else b`, a list / set / dict comprehension, a generator (`any(… for …)`), `lambda` or `:=`.
python make_simp_batches.py → tiyi/in_simp/s_N.txt (what the agent reads) + s_N.json (meta for verify_simp.py); PER cards a batch."""
import ast, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from common import page_data
from make_step2_batches import block

DIRS = {'baby': 'baby2', 'bb2': 'bb2', 'brg': 'brg'}
NAMES = {'baby': '🍼 宝宝题', 'bb2': '🍼 宝宝题 2', 'brg': '🌉 过渡题'}
BAD = {ast.IfExp: '`a if 条件 else b`', ast.ListComp: '列表推导 `[… for …]`', ast.SetComp: '集合推导 `{… for …}`', ast.DictComp: '字典推导 `{k: v for …}`',
       ast.GeneratorExp: '生成器 `(… for …)`（比如 `any(… for …)`、`sum(… for …)`）', ast.Lambda: '`lambda`', ast.NamedExpr: '`:=`'}

def bad_kinds(code):
    try: tree = ast.parse(code)
    except SyntaxError: return []
    out = []
    for n in ast.walk(tree):
        for K, name in BAD.items():
            if isinstance(n, K) and name not in out: out.append(name)
    return out

def bad_lines(code):
    """1-based line numbers holding one of the BAD constructs"""
    try: tree = ast.parse(code)
    except SyntaxError: return []
    return sorted({n.lineno for n in ast.walk(tree) if isinstance(n, tuple(BAD))})

def todo():
    out = []
    for p in page_data():
        if p.get('src') == 'zt': continue
        for lv, d in DIRS.items():
            f = os.path.join(HERE, d, p['id'] + '.json')
            if not os.path.exists(f): continue
            c = json.load(open(f, encoding='utf-8'))
            if bad_kinds(c.get('code') or ''): out.append((p, lv))
    return out

if __name__ == '__main__':
    clogic = json.load(open(os.path.join(HERE, 'clogic.json'), encoding='utf-8'))
    items = todo()
    per = int(os.environ.get('PER', 9))
    od = os.path.join(HERE, 'in_simp'); os.makedirs(od, exist_ok=True)
    k = 0
    for k, i in enumerate(range(0, len(items), per), 1):
        txt, meta = [], []
        for p, lv in items[i:i + per]:
            c = json.load(open(os.path.join(HERE, DIRS[lv], p['id'] + '.json'), encoding='utf-8'))
            _, m = block(p)
            cw = (json.load(open(os.path.join(HERE, 'cwhy', p['id'] + '.json'), encoding='utf-8')).get('cards') or {}).get(lv) if os.path.exists(os.path.join(HERE, 'cwhy', p['id'] + '.json')) else None
            mini2 = os.path.join(HERE, 'mini2', p['id'] + '.json')
            b2m = json.load(open(mini2, encoding='utf-8')).get('b2m') if lv == 'baby' and os.path.exists(mini2) else None
            lg = (clogic.get(p['id']) or {}).get(lv)
            lim = 8 if lv == 'baby' else 10
            num = lambda code: '\n'.join('%2d | %s' % (j, l) for j, l in enumerate(code.split('\n'), 1))
            t = ['=== %s %s（%s）\n' % (p['id'], lv, NAMES[lv]),
                 '文件：tiyi/%s/%s.json（只读，不要改它；新内容写进输出文件）\n' % (DIRS[lv], p['id']),
                 '题目：%s\n' % c.get('ask'),
                 '要拆开的写法：%s（在第 %s 行）\n' % ('、'.join(bad_kinds(c['code'])), '、'.join(map(str, bad_lines(c['code'])))),
                 '现在的答案（行号）：\n```\n%s\n```\n' % num(c['code']),
                 '代码最多 %d 行（不算空行）。' % lim,
                 ('这张宝宝题后面的 🧩 热身小题答案（b2m 对照表的 m 行号用它，不要改它）：\n```\n%s\n```\n' % num(m['mini_code'])) if b2m else '\n',
                 '现在的字段（原样复制再改）：\n```json\n%s\n```\n\n' % json.dumps({
                     'code': c['code'], 'ex': c.get('ex'), 'hint': c.get('hint'), 'idea': c.get('idea'), 'why': c.get('why'),
                     'en_hint': (c.get('en') or {}).get('hint'), 'cx_why': (c.get('cx') or {}).get('why'),
                     'logic': lg[:2] if lg else None, 'cwhy': cw, 'b2m_rows': (b2m or {}).get('rows') if b2m else None}, ensure_ascii=False, indent=1)]
            txt.append(''.join(t))
            meta.append({'id': p['id'], 'lv': lv, 'dir': DIRS[lv], 'old_code': c['code'], 'has_cwhy': cw is not None, 'has_b2m': b2m is not None,
                         'has_logic': lg is not None, 'mini_code': m['mini_code'], 'sol': m['sol'], 'star': m['star'], 'baby_lines': m['baby_lines'],
                         'baby_code': m['baby_code']})
        open(os.path.join(od, 's_%d.txt' % k), 'w', encoding='utf-8').write(''.join(txt))
        json.dump(meta, open(os.path.join(od, 's_%d.json' % k), 'w', encoding='utf-8'), ensure_ascii=False)
    print('batches', k, '| cards', len(items), {lv: sum(1 for _, x in items if x == lv) for lv in DIRS})
