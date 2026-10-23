"""After all batches: every problem has two 🔀 variants that pass verify_vary.py (re-run here, 8 at a time in threads), plus numbers to
look at by hand: variants without a random check (nocheck), how much of the solution each variant changed, the recordings.
python audit_vary.py"""
import glob, json, os, sys
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from common import page_data                                # noqa: E402
import verify_vary as V                                     # noqa: E402

DATA = {}
def one(pid):                                  # the running happens in vary_run.py subprocesses: threads are enough
    return pid, V.check(pid, DATA)

if __name__ == '__main__':
    data = {p['id']: p for p in page_data()}
    DATA.update(data)
    ids = sorted(data)
    missing = [pid for pid in ids if not os.path.exists(os.path.join(HERE, 'vary', pid + '.json'))]
    have = [pid for pid in ids if pid not in missing]
    with ThreadPoolExecutor(8) as ex:
        res = dict(ex.map(one, have, chunksize=4))
    bad = {pid: b for pid, b in res.items() if b}
    print('variants: %d / %d problems (missing %d) | failing the checker: %d' % (len(have), len(ids), len(missing), len(bad)))
    for pid in missing[:20]: print('  missing', pid)
    for pid, b in list(bad.items())[:30]: print('  ✗ %s: %s' % (pid, '；'.join(dict.fromkeys(b))[:220]))
    nocheck, ratios, lines, trs = [], [], [], 0
    for pid in have:
        c = json.load(open(os.path.join(HERE, 'vary_check', pid + '.json'), encoding='utf-8'))
        j = json.load(open(os.path.join(HERE, 'vary', pid + '.json'), encoding='utf-8'))
        s = V.main_solution(data[pid])
        for k, (v, x) in enumerate(zip(j['vars'], c['vars'])):
            if x.get('nocheck'): nocheck.append('%s #%d: %s' % (pid, k + 1, x['nocheck'][:60]))
            if s['l'] == 'py':
                marks, gone, eq, n0 = V.diff_lines(s['c'], v['code'])
                ratios.append((round((len(marks) + len(gone)) / max(1, n0), 2), pid, k + 1))
            lines.append(len([l for l in v['code'].split('\n') if l.strip()]))
        t = os.path.join(HERE, 'vary_tr', pid + '.json')
        if os.path.exists(t): trs += sum(1 for x in json.load(open(t, encoding='utf-8')) if x.get('tr'))
    ratios.sort()
    print('without a random check (nocheck): %d' % len(nocheck))
    for x in nocheck[:20]: print('  ', x)
    if ratios:
        print('changed lines ÷ solution lines: median %.2f; the most changed:' % ratios[len(ratios) // 2][0], ratios[-8:])
        print('the least changed:', ratios[:8])
    lines.sort()
    if lines: print('variant code lines: median %d, max %d' % (lines[len(lines) // 2], lines[-1]))
    print('recordings (vary_tr): %d variants' % trs)
