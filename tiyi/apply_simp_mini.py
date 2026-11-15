"""v188 put the checked 拆开写法 rewrites of the 🧩 热身小题 in place: python apply_simp_mini.py tiyi/in_simp/m_N …  (only passing cards).
Old files kept in tiyi/simp_old_v187/. Writes tiyi/mini2/<id>.json (code, ex, hint, idea, why, en.hint, cx.why, b2m, m2s, evo), the 🤔
(tiyi/cwhy/<id>.json cards.mini) and the 逻辑清单 sentence (tiyi/mini_logic/redo_zs.json, read by make_bb2_logic_page.py over
card_logic). Then: trace_mini.py mini2, skipmini.py, make_bb2_logic_page.py, build."""
import json, os, shutil, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from verify_simp_mini import check, merged

OLD = os.path.join(HERE, 'simp_old_v187')

def keep(sub, pid):
    src = os.path.join(HERE, sub, pid + '.json'); dst = os.path.join(OLD, sub, pid + '.json')
    if os.path.exists(src) and not os.path.exists(dst):
        os.makedirs(os.path.dirname(dst), exist_ok=True); shutil.copy(src, dst)

def dump(path, j): json.dump(j, open(path, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

if __name__ == '__main__':
    n = 0
    lf = os.path.join(HERE, 'mini_logic', 'redo_zs.json'); os.makedirs(os.path.dirname(lf), exist_ok=True)
    logic = json.load(open(lf, encoding='utf-8')) if os.path.exists(lf) else {}
    for base in sys.argv[1:]:
        meta = json.load(open(base + '.json', encoding='utf-8'))
        outs = {o['id']: o for o in json.load(open(base + '_out.json', encoding='utf-8'))}
        for it in meta:
            o = outs.get(it['id'])
            if o is None: print('skip (none)', it['id']); continue
            errs, _ = check(it, o)
            if errs: print('skip (fails)', it['id'], errs[0]); continue
            pid = it['id']
            keep('mini2', pid)
            f = os.path.join(HERE, 'mini2', pid + '.json')
            dump(f, merged(json.load(open(f, encoding='utf-8')), o))
            if it['has_cwhy']:
                keep('cwhy', pid); f = os.path.join(HERE, 'cwhy', pid + '.json'); j = json.load(open(f, encoding='utf-8'))
                j['cards']['mini'] = o['cwhy']; dump(f, j)
            if it['has_logic']: logic[pid] = o['logic']
            n += 1
    dump(lf, logic)
    print('applied', n)
