"""v191 🏆 最优解 also without one-line tricks (the user: 「好，先改最优解117题和进阶小题3张」). Every tiyi/best/<id>.json whose code
uses `a if c else b`, a comprehension, a generator, `lambda` or `:=` (make_simp_batches.bad_kinds) → tiyi/in_simpb/b_N.txt (what the
agent reads) + b_N.json (the tiyi/in_best item: fn, design, params, tests, ref — for verify_simp_best.py). PER items a batch."""
import glob, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from make_simp_batches import BAD, bad_kinds, bad_lines

def items():
    ref = {}
    for f in glob.glob(os.path.join(HERE, 'in_best', '*.json')):
        for it in json.load(open(f, encoding='utf-8')): ref[it['id']] = it
    out = []
    for f in sorted(glob.glob(os.path.join(HERE, 'best', '*.json'))):
        e = json.load(open(f, encoding='utf-8'))
        if bad_kinds(e['code']): out.append((ref[e['id']], e))
    return out

if __name__ == '__main__':
    todo = items()
    per = int(os.environ.get('PER', 15))
    od = os.path.join(HERE, 'in_simpb'); os.makedirs(od, exist_ok=True)
    num = lambda code: '\n'.join('%2d | %s' % (j, l) for j, l in enumerate(code.split('\n'), 1))
    k = 0
    for k, i in enumerate(range(0, len(todo), per), 1):
        txt, meta = [], []
        for it, e in todo[i:i + per]:
            show = {x: e[x] for x in ('one', 'idea', 'why_best', 'steps', 'traps', 'why', 'lines') if x in e}
            txt.append('=== %s（🏆 最优解「%s」）\n文件：tiyi/best/%s.json（只读，不要改它）\n现在的代码（行号）：\n```\n%s\n```\n要拆的行：%s（%s）\n'
                       '%s现在的文字字段：\n%s\n\n' % (
                e['id'], e['name'], e['id'], num(e['code']), '、'.join(map(str, bad_lines(e['code']))), '；'.join(bad_kinds(e['code'])),
                ('注意：这题不能自动随机对答案（%s），改的时候格外小心，只拆写法、不改做法。\n' % e['nocheck']) if e.get('nocheck') else '',
                json.dumps(show, ensure_ascii=False, indent=1)))
            meta.append(it)
        open(os.path.join(od, 'b_%d.txt' % k), 'w', encoding='utf-8').write(''.join(txt))
        json.dump(meta, open(os.path.join(od, 'b_%d.json' % k), 'w', encoding='utf-8'), ensure_ascii=False)
    print('cards', len(todo), '| batches', k)
