"""v187 put the checked 「新手写法」 solutions in place: python apply_nbsol.py tiyi/in_nbsol/n_K …  (only those passing verify_nbsol.check)
→ tiyi/nbsol/<id>.json {id, code, ex, tr}: tr = the 运行动画 recording of the new code on the first solution's animation example
(trace_runner.run_one, the same format as traces.json), so the tab has ▶ 运行动画 too. build.rb appends it to p["sols"] last."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE); sys.path.insert(0, ROOT)
from verify_nbsol import check, probs, job_for
import trace_runner as T

if __name__ == '__main__':
    od = os.path.join(HERE, 'nbsol'); os.makedirs(od, exist_ok=True)
    n = ntr = 0
    for base in sys.argv[1:]:
        meta = json.load(open(base + '.json', encoding='utf-8'))
        outs = {o['id']: o for o in json.load(open(base + '_out.json', encoding='utf-8'))}
        for it in meta:
            o = outs.get(it['id'])
            if o is None: print('skip (none)', it['id']); continue
            errs = check(it, o)
            if errs: print('skip (fails)', it['id'], errs[0]); continue
            j = {'id': it['id'], 'code': o['code'], 'ex': o['ex']}
            _, tr = job_for(probs()[it['id']], it['old_code'])
            if tr and tr.get('args') is not None:
                raw = lambda v: [raw(x) for x in v] if isinstance(v, list) else (v['v'] if isinstance(v, dict) and v.get('__t') == 'interval' else v)
                case = '\n'.join('%s=%s' % (k, json.dumps(raw(v))) for k, v in tr['args'].items())
                try:
                    if '"__t": "obj"' in json.dumps(tr['args']): raise ValueError('the example is a linked list / tree object')
                    r = T.run_one(it['id'], o['code'], case, tr.get('method'))
                    r0 = T.run_one(it['id'], it['old_code'], case, tr.get('method'))   # the first solution on the same input
                    # v211: a recording cut short (too many steps) has no answer: keep it when the code itself gives the same answer
                    from verify_nbsol import plain_ret
                    if json.dumps(r['ret']) == json.dumps(r0['ret']) or (r.get('trunc') and r['ret'] is None and json.dumps(plain_ret(o['code'], tr)) == json.dumps(r0['ret'])):
                        r.pop('trunc', None) if not r.get('trunc') else None
                        j['tr'] = r; ntr += 1
                    else: print('no animation (answer differs from the recorded one)', it['id'])
                except Exception as e: print('no animation', it['id'], type(e).__name__, e)
            json.dump(j, open(os.path.join(od, it['id'] + '.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
            n += 1
    print('applied', n, '| with 运行动画', ntr)
