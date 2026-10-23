"""v145: the 🏆 answers marked `nocheck` (tiyi/verify_best.py could not compare them) checked here with run_site_code's
example runner, which knows in-place answers (read off the first argument), None == [], a node handed back (its value), a
design class named differently; plus each `gen`'s random inputs against the reference solution the same way. Prints what differs."""
import json, glob, os, random, signal, sys, copy
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(os.path.dirname(HERE), 'pyrun'))
import run_site_code as R
import harness

def items():
    out = {}
    for f in glob.glob(os.path.join(HERE, 'in_best', '*.json')):
        for it in json.load(open(f, encoding='utf-8')): out[it['id']] = it
    return out

def run_code(pid, code, fn, t):
    r = R.run_sol({'code': code, 'fn': fn, 'tests': [t], 'pid': pid})
    if r['fail']: return ('fail', r['fail'])
    x = r['tests'][0]
    return ('err', x['err']) if x.get('err') else ('ok', x.get('got'), x.get('ok'))

if __name__ == '__main__':
    its = items(); rows = []
    EX = {}
    for j in R.jobs_for(['nc', 'carl', 'ext']):          # the statement's examples with their own names (isBadVersion's bad, the node to delete …)
        if j['meta']['what'] == 'sol': EX.setdefault(j['meta']['id'], [t for t in j['job']['tests'] if not t.get('noCheck')])
    for f in sorted(glob.glob(os.path.join(HERE, 'best', '*.json'))):
        e = json.load(open(f, encoding='utf-8'))
        pid = os.path.basename(f)[:-5]
        if not e.get('nocheck'): continue
        it = its[pid]; fn = it['fn']; ex_bad = []; rnd = {'ran': 0, 'diff': None}
        for t in EX.get(pid) or it['tests']:
            if pid in R.SPECIAL: break
            r = run_code(pid, e['code'], fn, dict(t))
            if r[0] != 'ok' or r[2] is False: ex_bad.append(r)
        ns = {}
        try: exec(e.get('gen') or '', ns)
        except Exception: pass
        gen = ns.get('gen')
        if gen and pid not in R.SPECIAL and pid not in R.VALID:
            for seed in range(1, 201):
                try: t = gen(random.Random(seed))
                except Exception as x: rnd['diff'] = ('gen', str(x)[:80]); break
                t = dict(t) if 'ops' in t else {'in': t}
                t['out'] = None; t['noCheck'] = True
                a = run_code(pid, e['code'], fn, copy.deepcopy(t)); b = run_code(pid, it['ref'], fn, copy.deepcopy(t))
                rnd['ran'] += 1
                if a[0] != 'ok' or b[0] != 'ok' or not (R.close(a[1], b[1]) or R.deep_sort(a[1]) == R.deep_sort(b[1])):
                    rnd['diff'] = {'seed': seed, 'in': t.get('in') or t.get('ops'), 'best': a, 'ref': b}; break
        rows.append((pid, len(EX.get(pid) or it['tests']), ex_bad, rnd))
    ok = 0
    for pid, n, ex_bad, rnd in rows:
        if ex_bad or rnd['diff']: print('✗', pid, 'examples', n, 'bad', json.dumps(ex_bad, ensure_ascii=False, default=str)[:200], '| random', json.dumps(rnd, ensure_ascii=False, default=str)[:300])
        else: ok += 1; print('✓', pid, 'examples', n, '| random', rnd['ran'])
    print('ok %d / %d' % (ok, len(rows)))
