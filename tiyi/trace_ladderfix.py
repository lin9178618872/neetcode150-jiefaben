"""🎬 the recordings of the 🪜 台阶修改 cards (tiyi/ladderfix/<id>.json): every card with new code (baby / mini / mid) is run on
its first test (or the one that finishes soonest when that is long), the same way as trace_mini.py.
Writes tiyi/ladderfix_tr/<id>.json = {baby?, mini?, mid?}."""
import json, os, sys, glob
HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, 'trace_mini.py'), encoding='utf-8').read()
sys.argv = [sys.argv[0], 'mini']
ns = {'__file__': os.path.join(HERE, 'trace_mini.py'), '__name__': 'trace_mini_part'}
exec(compile(src[:src.index('done, trunc, fail, lens, other')], 'trace_mini.py', 'exec'), ns)
trace, LONG = ns['trace'], ns['LONG']
os.makedirs(os.path.join(HERE, 'ladderfix_tr'), exist_ok=True)
sys.path.insert(0, HERE)
from common import page_data
from verify_ladderfix import merged
D = {p['id']: p for p in page_data()}
n = 0
for f in sorted(glob.glob(os.path.join(HERE, 'ladderfix', '*.json'))):
    pid = os.path.basename(f)[:-5]
    fx = json.load(open(f, encoding='utf-8')); out = {}; C = merged(D[pid], fx)
    for k in ('baby', 'mini', 'mid'):
        if not (fx.get(k) or {}).get('code'): continue
        m = C[k]
        tr = trace(m)
        if tr['trunc'] or len(tr['steps']) > LONG:
            for i in range(1, len(m['tests'])):
                try: t2 = trace(m, i)
                except Exception: continue
                if not t2['trunc'] and t2['steps'] and (tr['trunc'] or len(t2['steps']) < len(tr['steps'])): tr = t2
        out[k] = tr; n += 1
        print(pid, k, len(tr['steps']), 'steps', 'cut' if tr['trunc'] else '', 'test', tr['ti'])
    json.dump(out, open(os.path.join(HERE, 'ladderfix_tr', pid + '.json'), 'w', encoding='utf-8'), ensure_ascii=False)
print('recorded', n, 'cards')
