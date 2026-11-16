"""v191 write the checked 🏆 最优解 rewrites back: python apply_simp_best.py tiyi/in_simpb/b_1 … (each batch must pass
verify_simp_best first). Backups tiyi/simp_old_v190/best__<id>.json (kept from the first apply)."""
import json, os, shutil, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from verify_simp_best import check, BAK
os.makedirs(BAK, exist_ok=True)
n = 0
for base in sys.argv[1:]:
    meta = json.load(open(base + '.json', encoding='utf-8'))
    out = json.load(open(base + '_out.json', encoding='utf-8'))
    for it in meta:
        errs, _ = check(it, out[it['id']])
        if errs: print('✗ skip', it['id'], errs[:2]); continue
        f = os.path.join(HERE, 'best', it['id'] + '.json'); b = os.path.join(BAK, 'best__' + it['id'] + '.json')
        if not os.path.exists(b): shutil.copy(f, b)
        e = json.load(open(b, encoding='utf-8')); e.update(out[it['id']])
        json.dump(e, open(f, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        n += 1
print('applied', n)
