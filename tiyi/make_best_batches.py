"""v143 🏆 最优解 (the user: 「给 neetcode 150，代码随想录跟接着刷全部题目增加一个按钮，按钮是最优解的解法，至少新手都能看懂的解决方案」):
batches for the agents, self-contained so a cloud session can run them (it has no built page):
  tiyi/in_best/best_N.txt   each problem's statement, its examples, the reference solution (a Python solution of the site that
                            ran right on the statement's examples — tiyi/run_site_code.json) with its complexity, and the method
                            the answer must keep (same class / method / parameter names: the reference is the brute force it is
                            checked against on random inputs)
  tiyi/in_best/best_N.json  [{id, fn, design, params, tests, ref}] for tiyi/verify_best.py
usage: make_best_batches.py [ids…]        (no ids: every nc / carl / ext problem not yet in tiyi/best/; PER problems per batch)
       PILOT=1 make_best_batches.py ids…  → tiyi/in_best/pilot.txt / .json"""
import json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from common import page_data, statement, official_examples
import run_site_code as R

def ref_index(res, pid):
    """the Python solution to check against: one that matched the statement's examples, else one that ran"""
    rows = [r for r in res if r['what'] == 'sol' and r['id'] == pid and not r['fail'] and not any(t.get('err') for t in r['tests'])]
    good = [r for r in rows if r['tests'] and all(t.get('ok') for t in r['tests'])]
    return (good or rows or [{'sol': 0}])[0]['sol']

def block(p, res):
    pys = [s for s in p['sols'] if s.get('l') == 'py']
    ref = pys[ref_index(res, p['id'])]
    job = JOBS[(p['id'], pys.index(ref))]
    fn, design = job['job']['fn'], bool(job['job']['tests'] and 'ops' in job['job']['tests'][0])
    if design:      # the class the example drives (LRUCache, not the Node helper defined first); NeetCode's own name when it differs
        op0, names = job['job']['tests'][0]['ops'][0], set(job['job']['tests'][0]['ops'][1:])
        cls = re.findall(r'(?m)^class\s+(\w+)', ref_code := next(s for s in pys if s is ref)['c'])
        fn = op0 if op0 in cls else next((c for c in reversed(cls) if all(re.search(r'def\s+%s\s*\(' % re.escape(m), ref_code) for m in names)), fn)
    # the examples, with the reference's own parameter names (as run_site_code.run_sol maps them)
    import harness
    ns = harness.namespace()
    for k in ('NestedInteger', 'Iterator', 'Master'): ns.setdefault(k, type(k, (), {}))
    params = []
    try:
        exec(compile(ref['c'], '<ref>', 'exec'), ns)
        if not design and isinstance(ns.get('Solution'), type): params = harness.m_params(ns['Solution'], fn)
    except Exception: pass
    row = next((r for r in res if r['what'] == 'sol' and r['id'] == p['id'] and r['sol'] == pys.index(ref)), {'tests': []})
    tests = []
    for t, g in zip(job['job']['tests'], row['tests']):
        if t.get('noCheck') or g.get('special') or g.get('err'): continue
        if 'ops' in t: tests.append({'ops': t['ops'], 'args': t['args'], 'out': t['out']}); continue
        given = [k for k in t['in'] if k != 'pos' or 'pos' in params]
        if set(params) <= set(t['in']): kw = {k: t['in'][k] for k in params}
        elif len(given) == len(params): kw = {params[i]: t['in'][given[i]] for i in range(len(params))}
        else: continue
        x = {'in': kw, 'out': t['out']}
        if g.get('loose'): x['anyOrder'] = True
        if g.get('ok'): tests.append(x)
    _, text = statement(p)
    txt = ['=== ID: %s\n题目：%s. %s（%s）  %s\n' % (p['id'], p.get('n'), p['name'], p.get('cn', ''), p.get('lc', '')),
           '--- 题目原文\n%s\n' % text.strip(),
           '--- 要用的写法：%s\n' % ('设计题：class %s（类名、方法名、参数名和参考解法一样）' % fn if design else
                                 'class Solution 里的方法 %s(%s)（方法名和参数名要和参考解法一模一样）' % (fn, ', '.join(params))),
           '--- 例子（verify_best.py 会拿这些检查）\n%s\n' % json.dumps(tests, ensure_ascii=False),
           '--- 参考解法（网站上已有的，跑过例子是对的；%s）\n```python\n%s\n```\n\n' % (ref.get('cx') or '复杂度没写', ref['c'].strip('\n'))]
    others = [s for s in pys if s is not ref]
    if others: txt.insert(-1, '--- 网站上这题另外的 %d 份 Python 解法的复杂度：%s\n' % (len(others), '；'.join(s.get('cx') or '没写' for s in others)))
    return ''.join(txt), {'id': p['id'], 'fn': fn, 'design': design, 'params': params, 'tests': tests, 'ref': ref['c']}

if __name__ == '__main__':
    res = json.load(open(os.path.join(HERE, 'run_site_code.json'), encoding='utf-8'))
    JOBS = {(j['meta']['id'], j['meta']['sol']): j for j in R.jobs_for(['nc', 'carl', 'ext']) if j['meta']['what'] == 'sol'}
    ids = sys.argv[1:]
    ps = [p for p in page_data() if p['src'] in ('nc', 'carl', 'ext') and (not ids or p['id'] in ids)]
    if not ids: ps = [p for p in ps if not os.path.exists(os.path.join(HERE, 'best', p['id'] + '.json'))]
    out = os.path.join(HERE, 'in_best'); os.makedirs(out, exist_ok=True)
    per = int(os.environ.get('PER', 5))
    groups = [ps] if os.environ.get('PILOT') else [ps[i:i + per] for i in range(0, len(ps), per)]
    none = []
    for n, part in enumerate(groups, 1):
        name = 'pilot' if os.environ.get('PILOT') else 'best_%d' % n
        bs = [block(p, res) for p in part]
        none += [b[1]['id'] for b in bs if not b[1]['tests']]
        open(os.path.join(out, name + '.txt'), 'w', encoding='utf-8').write(''.join(b[0] for b in bs))
        json.dump([b[1] for b in bs], open(os.path.join(out, name + '.json'), 'w', encoding='utf-8'), ensure_ascii=False)
    print('problems', len(ps), '| batches', len(groups), '| no example tests:', len(none), none[:20])
