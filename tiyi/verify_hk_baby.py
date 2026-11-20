"""v194 verify_hk_baby.py in_redo_baby/hkb_N.json — verify_redo_baby.py (the rewritten ① 宝宝题 and the parts made for it) PLUS the
target ★ key line (hk_common) with okey in in_redo_baby/hkb_N_okey.json. Prints 通过 X / X."""
import json, os, re, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from hk_common import target_errs, load_okey
path = sys.argv[1]; name = os.path.splitext(os.path.basename(path))[0]
items = json.load(open(path, encoding='utf-8'))
okey = load_okey(os.path.join(HERE, 'in_redo_baby', name + '_okey.json'))
r = subprocess.run([sys.executable, os.path.join(HERE, 'verify_redo_baby.py'), path], capture_output=True, text=True, cwd=HERE)
base = {}
for l in r.stdout.split('\n'):
    m = re.match(r'([✗✓]) (\S+)\s*(.*)', l)
    if m: base[m.group(2)] = (m.group(1), m.group(3))
if r.returncode and not base: print(r.stdout[-800:], r.stderr[-800:]); sys.exit(1)
ok = 0
for it in items:
    st, msg = base.get(it['id'], ('✗', '没有结果'))
    errs = [msg] if st == '✗' else []
    try: e = json.load(open(os.path.join(HERE, 'baby2', it['id'] + '.json'), encoding='utf-8'))
    except Exception as x: e = {}; errs.append(str(x))
    errs += target_errs(it, e, okey)
    if errs: print('✗', it['id'], '；'.join(errs[:8]))
    else: ok += 1; print('✓', it['id'], msg)
print('通过 %d / %d' % (ok, len(items)))
