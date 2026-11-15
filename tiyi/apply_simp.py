"""v186 put the checked 拆开写法 rewrites in place: python apply_simp.py tiyi/in_simp/s_N …  (only cards that pass verify_simp.check).
Old files are kept in tiyi/simp_old_v185/<dir>/<id>.json (cwhy, mini2 too). Writes the card (tiyi/baby2|bb2|brg/<id>.json), its 🤔
(tiyi/cwhy/<id>.json cards[lv]), the 🔍 table (tiyi/mini2/<id>.json b2m.rows) and the 逻辑清单 sentence (baby_logic|bb2_logic|brg_logic/
redo_zs.json, loaded last by make_bb2_logic_page.py). Then run trace_mini.py baby2 / bb2 / brg and make_bb2_logic_page.py."""
import json, os, shutil, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from verify_simp import check, merged

OLD = os.path.join(HERE, 'simp_old_v185')
LOGIC = {'baby': 'baby_logic', 'bb2': 'bb2_logic', 'brg': 'brg_logic'}

def keep(sub, pid):
    src = os.path.join(HERE, sub, pid + '.json'); dst = os.path.join(OLD, sub, pid + '.json')
    if os.path.exists(src) and not os.path.exists(dst):
        os.makedirs(os.path.dirname(dst), exist_ok=True); shutil.copy(src, dst)

def dump(path, j): json.dump(j, open(path, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

if __name__ == '__main__':
    n = 0
    for base in sys.argv[1:]:
        meta = json.load(open(base + '.json', encoding='utf-8'))
        outs = {(o['id'], o['lv']): o for o in json.load(open(base + '_out.json', encoding='utf-8'))}
        for it in meta:
            o = outs.get((it['id'], it['lv']))
            if o is None: print('skip (none)', it['id'], it['lv']); continue
            errs, _ = check(it, o)
            if errs: print('skip (fails)', it['id'], it['lv'], errs[0]); continue
            pid, d = it['id'], it['dir']
            keep(d, pid)
            card = os.path.join(HERE, d, pid + '.json')
            dump(card, merged(json.load(open(card, encoding='utf-8')), o))
            if it['has_cwhy']:
                keep('cwhy', pid); f = os.path.join(HERE, 'cwhy', pid + '.json'); j = json.load(open(f, encoding='utf-8'))
                j['cards'][it['lv']] = o['cwhy']; dump(f, j)
            if it['has_b2m']:
                keep('mini2', pid); f = os.path.join(HERE, 'mini2', pid + '.json'); j = json.load(open(f, encoding='utf-8'))
                j['b2m']['rows'] = o['b2m_rows']; dump(f, j)
            if it['has_logic']:
                f = os.path.join(HERE, LOGIC[it['lv']], 'redo_zs.json')
                j = json.load(open(f, encoding='utf-8')) if os.path.exists(f) else {}
                j[pid] = o['logic']; dump(f, j)
            n += 1
    print('applied', n)
