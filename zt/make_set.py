"""zt/sol/*.json (+ picked.json, q/*.json) → zt/newset.json, the page data of the 🏢 大厂真题 list (like make_ext_set.py).
Only problems whose solution passes zt/verify_sol.py are in; categories in the 接着刷 order, most asked first inside each."""
import json, os, io, re, sys, contextlib
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT); sys.path.insert(0, HERE)
os.chdir(ROOT)
from build_skeleton import skeleton
from verify_sol import check, CATS

items = {it['slug']: it for f in os.listdir('zt/in') if f.startswith('sol_') and f.endswith('.json')
         for it in json.load(open('zt/in/' + f, encoding='utf-8'))}
picked = json.load(open('zt/picked.json', encoding='utf-8'))
out, skipped = [], []
for rank, e in enumerate(picked):
    s = e['slug']
    if not os.path.exists('zt/sol/%s.json' % s):
        continue                                               # not done yet (a later batch)
    with contextlib.redirect_stdout(io.StringIO()):
        errs = check(items[s]) if s in items else ['不在任何批次里']
    if errs:
        skipped.append(s + '（没通过：%s）' % errs[0][:60]); continue
    sj = json.load(open('zt/sol/%s.json' % s, encoding='utf-8'))
    q = json.load(open('zt/q/%s.json' % s, encoding='utf-8'))
    code = sj['code'].rstrip('\n')
    sol = {'l': 'py', 'c': code, 'd': '', 'd2': '', 'n': 1, 'ms': None, 'mine': False,
           'ex': [(sj['lines'].get(str(i + 1)) or '').strip() for i in range(len(code.split('\n')))],
           'idea': sj['idea'].strip(), 'cx': sj['cx'].strip()}
    try:
        sk = skeleton(code)
        if sk:
            sol['sk'] = sk
    except Exception:
        pass
    out.append({'id': 'zt-' + s, 'slug': s, 'src': 'zt', 'name': q['title'], 'cn': q['cn'], 'n': q['n'],
                'lc': 'https://leetcode.com/problems/%s/' % s, 'diff': q['diff'], 'cat': sj['cat'], 'topics': q['tags'][:4],
                'rec': '', 'brief': re.sub(r'^题意\s*[：:]\s*', '', sj['brief'].strip()), 'sols': [sol], 'ext': [],
                '_o': (CATS.index(sj['cat']), rank)})
out.sort(key=lambda p: p['_o'])
for p in out:
    del p['_o']
json.dump(out, open('zt/newset.json', 'w', encoding='utf-8'), ensure_ascii=False)
print('大厂真题：%d 题进入题单；没通过 %d 题' % (len(out), len(skipped)))
for s in skipped[:15]:
    print('  ', s)
