"""v194 after the 困难题 key-line wave: put the agents' okey lines into tiyi/okey.json ({id: {lv: {l: card lines, o: [target ★ line]}}})
for every rewritten ① (in_redo_baby/hkb_N_okey.json) and ② (in_hk/hk?_N_okey.json), and report the plan's final state."""
import glob, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
J = lambda f: json.load(open(f, encoding='utf-8'))
plan = J(os.path.join(HERE, 'hk_plan.json')); okey = J(os.path.join(HERE, 'okey.json'))
got = {'baby': {}, 'bb2': {}}
for f in glob.glob(os.path.join(HERE, 'in_redo_baby', 'hkb_*_okey.json')): got['baby'].update(J(f))
for f in sorted(glob.glob(os.path.join(HERE, 'in_hk', 'hk*_okey.json'))): got['bb2'].update(J(f))   # hkd (re-targeted) last
n, miss = 0, []
for pid, v in plan.items():
    for lv, flag in (('baby', 'rb'), ('bb2', 'rb2')):
        if not v[flag]: continue
        ls = got[lv].get(pid)
        if not ls: miss.append((pid, lv)); continue
        okey.setdefault(pid, {})[lv] = {'l': sorted(ls), 'o': [v[lv][0]]}; n += 1
json.dump(okey, open(os.path.join(HERE, 'okey.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print('okey written', n, '| missing', miss)
