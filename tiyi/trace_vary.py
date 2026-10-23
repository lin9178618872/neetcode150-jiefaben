"""For each 🔀 一题多变 variant: record how its code runs on one of its tests (for the page's 🎬 答案动画, the same recording
format as the solution's 运行动画 — trace_runner.run_one / run_class), and which of its lines are new or changed compared with
the problem's own solution (verify_vary.diff_lines). The first test (the 例子 on the card) unless its recording is cut short
(trace_runner.MAX_STEPS); then the other test with the most steps.
Writes tiyi/vary_tr/<id>.json = [{tr, marks, gone}, {…}] (one per variant); `python trace_vary.py vary3` writes
tiyi/vary3_tr/<id>.json = {tr, marks, gone} for the 🏢 大厂面试追问 (tiyi/vary3)."""
import glob, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(HERE))
import trace_runner as T                                    # noqa: E402
from common import page_data                                # noqa: E402
from verify_vary import diff_lines, main_solution           # noqa: E402
import vary_run                                              # noqa: E402,F401  (N-ary trees in the inputs)

# the cases below are exact JSON: read them as JSON (trace_runner's own reader turns true/null into Python words even inside strings)
_parse_value, _parse_case = T.parse_value, T.parse_case
def parse_value(raw):
    try: return json.loads(raw)
    except Exception: return _parse_value(raw)
def parse_case(case):
    if case.lstrip().startswith('{'):
        try: return json.loads(case)
        except Exception: pass
    return _parse_case(case)
T.parse_value, T.parse_case = parse_value, parse_case

def trace(pid, v, ti):
    t = v['tests'][ti]
    if 'ops' in t:
        ops, args = list(t['ops']), list(t.get('args') or [])
        if ops and ops[0] != v['fn']: ops, args = [v['fn']] + ops, [[]] + args      # run_class takes the first operation for the constructor
        tr = T.run_class(pid, v['code'], json.dumps(ops, ensure_ascii=False) + '\n' + json.dumps(args, ensure_ascii=False))
    else:
        tr = T.run_one(pid, v['code'], json.dumps(t['in'], ensure_ascii=False), method_hint=v['fn'])
    tr['ti'] = ti
    return tr

# problems whose recording draws several trees at once (each pointer variable as its whole subtree), too tall for the window:
# only the tree argument stays a tree, every other tree value becomes 「节点 5」 (same as zt/trace.py LABEL_NODES)
LABEL_NODES = {'zt-flatten-binary-tree-to-linked-list', 'zt-recover-binary-search-tree'}   # recover: Morris threads loop back up
# (problem, variant #) whose example test draws a tree too tall for the window even then: record this other test instead
# (macov: flattenInorder threads right pointers back up, so test 0 grows 6 levels deep)
USE_TEST = {}   # e.g. {('zt-some-problem', 1): 4}
def as_nodes(x):
    if isinstance(x, dict):
        if x.get('__t') == 'tree': return {"__t": "node", "v": x['v'][0] if x['v'] else None}
        return {k: as_nodes(y) for k, y in x.items()}
    if isinstance(x, list): return [as_nodes(y) for y in x]
    return x
def too_deep(x):
    return isinstance(x, dict) and x.get('__t') == 'tree' and len(x['v']) > 31
def label_nodes(tr):
    keep = next(iter(tr.get('args') or {}), None)
    for st in tr['steps']:
        # the tree itself too, while a pointer threads back up into it (a loop: it would be drawn 6+ levels deep)
        if st.get('d'): st['d'] = {k: (x if k == keep and not too_deep(x) else as_nodes(x)) for k, x in st['d'].items()}
    return tr

# problems whose recording holds a 26×26 letter table (mostly ∞): drawn as a grid it is far too tall for the window, so each
# such table is shown as a dict of its finite entries off the diagonal, keyed 「a→b」 (macov: 1010 px > 690)
SPARSE_26 = {'zt-minimum-cost-to-convert-string-i'}
def is_26(x):
    return isinstance(x, list) and len(x) == 26 and all(isinstance(r, list) and len(r) == 26 for r in x)
def sparse_26(tr):
    A = 'abcdefghijklmnopqrstuvwxyz'
    for st in tr['steps']:
        if st.get('d'): st['d'] = {k: ({"__t": "dict", "v": {A[i] + '→' + A[j]: c for i, r in enumerate(x) for j, c in enumerate(r)
                                                                 if i != j and c != 'inf'}} if is_26(x) else x) for k, x in st['d'].items()}
    return tr

def best_trace(pid, v):
    """the card's example (the first test) whenever it can be recorded whole; else the other test with the most steps"""
    tr, err = None, None
    try: tr = trace(pid, v, 0)
    except Exception as e: err = '%s: %s' % (type(e).__name__, str(e)[:120])
    if tr is None or tr['trunc'] or not tr['steps']:
        for k in range(1, len(v['tests'])):
            try: t2 = trace(pid, v, k)
            except Exception: continue
            if not t2['trunc'] and t2['steps'] and (tr is None or tr['trunc'] or not tr['steps'] or len(t2['steps']) > len(tr['steps'])): tr = t2
    return tr, err

if __name__ == '__main__':
    data = {p['id']: p for p in page_data()}
    args = sys.argv[1:]
    v3 = args[:1] == ['vary3']                         # `trace_vary.py vary3`: the 🏢 follow-ups (tiyi/vary3 → tiyi/vary3_tr)
    src, dst = ('vary3', 'vary3_tr') if v3 else ('vary', 'vary_tr')
    only = set(args[1:] if v3 else args)
    os.makedirs(os.path.join(HERE, dst), exist_ok=True)
    done, other, trunc, fail, lens = 0, 0, 0, [], []
    for f in sorted(glob.glob(os.path.join(HERE, src, '*.json'))):
        pid = os.path.basename(f)[:-5]
        if only and pid not in only: continue
        j = json.load(open(f, encoding='utf-8'))
        s = main_solution(data[pid])
        out = []
        for k, v in enumerate([j['var']] if v3 else j['vars']):
            marks, gone, _, _ = diff_lines(s['c'], v['code']) if s['l'] == 'py' else ({}, [], 0, 0)
            if (pid, k) in USE_TEST and not v3: tr, err = trace(pid, v, USE_TEST[(pid, k)]), None
            else: tr, err = best_trace(pid, v)
            if tr and pid in LABEL_NODES: label_nodes(tr)
            if tr and pid in SPARSE_26: sparse_26(tr)
            if tr is None or not tr['steps']:
                fail.append('%s #%d: %s' % (pid, k + 1, err or 'no steps')); tr = None
            else:
                done += 1; other += tr['ti'] > 0; trunc += tr['trunc']; lens.append(len(tr['steps']))
            out.append({'tr': tr, 'marks': {str(n): m for n, m in marks.items()}, 'gone': gone})
        json.dump(out[0] if v3 else out, open(os.path.join(HERE, dst, pid + '.json'), 'w', encoding='utf-8'), ensure_ascii=False)
    lens.sort()
    print('recorded %d | another test %d | cut short %d | failed %d | steps: median %d, max %d' % (done, other, trunc, len(fail), lens[len(lens) // 2] if lens else 0, lens[-1] if lens else 0))
    for x in fail[:20]: print('  ', x)
