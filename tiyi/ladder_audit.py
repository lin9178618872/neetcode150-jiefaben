"""🪜 ladder audit (free, no agents): does every problem's 宝宝题 → 热身小题 → 原题 add only a little at each step?
From the line-by-line comparisons the page already has (mini.b2m: baby → mini, mini.m2s: mini → the solution) it counts,
per problem, how much of each step is carried over and how much is new, whether the ★ key lines are reached by the
warm-up, and whether the baby already uses the solution's set / dict (the 217 case). Writes tiyi/ladder_audit.json."""
import json, os, re, sys, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import HERE, page_data

def kinds(c):
    k = set()
    if re.search(r'\bset\(|\bset\[|\bfrozenset\(', c) or re.search(r'=\s*\{[^:{}]+\}', c): k.add('集合')
    if re.search(r'=\s*\{\}|\bdict\(|defaultdict|Counter\(|\bdict\[', c) or re.search(r'=\s*\{[^{}]*:', c): k.add('字典')
    if re.search(r'heapq|heappush', c): k.add('堆')
    if re.search(r'\bdeque\(', c): k.add('队列')
    return k

def boiler(line):
    t = line.strip()
    return not t or t.startswith('class ') or t.startswith('def ') or t.startswith('@')

def step(rows, a, b, code_a, code_b):
    """rows of a comparison a → b: (lines of a kept, lines of a, new real lines in b, real lines in b)"""
    la, lb = code_a.split('\n'), code_b.split('\n')
    real_a = [i + 1 for i, l in enumerate(la) if not boiler(l)]
    real_b = [i + 1 for i, l in enumerate(lb) if not boiler(l)]
    kept = set(); new = set()
    for r in rows:
        if r.get(a) and r.get(b): kept.update(r[a])
        if not r.get(a) and r.get(b): new.update(r[b])
    kept_real = len([i for i in real_a if i in kept])
    new_real = len([i for i in real_b if i in new])
    return kept_real, len(real_a), new_real, len(real_b)

out = []
for p in page_data():
    s = next((s for s in p['sols'] if s.get('tr')), None) or next((s for s in p['sols'] if s.get('key')), None)
    m, b = p.get('mini'), p.get('baby')
    if not (s and m and b and m.get('b2m') and m.get('m2s')): continue
    bk, bn, mnew, mn = step(m['b2m']['rows'], 'b', 'm', b['code'], m['code'])
    mk, mn2, snew, sn = step(m['m2s']['rows'], 'm', 's', m['code'], s['c'])
    keys = [k['l'] for k in s.get('key') or []]
    from_mini = set()
    for r in m['m2s']['rows']:
        if r.get('m') and r.get('s'): from_mini.update(r['s'])
    key_hit = [l for l in keys if l in from_mini]
    ks, kb, km = kinds(s['c']), kinds(b['code']), kinds(m['code'])
    struct = sorted((ks & km) - kb)           # the warm-up and the solution use it, the baby does not
    r = {'id': p['id'], 'src': p['src'], 'n': p.get('n'), 'name': p['name'],
         'baby_kept': round(bk / bn, 2) if bn else 1, 'mini_new': round(mnew / mn, 2) if mn else 0,
         'mini_kept': round(mk / mn2, 2) if mn2 else 1, 'sol_new': round(snew / sn, 2) if sn else 0, 'sol_new_n': snew, 'sol_n': sn,
         'keys': len(keys), 'key_hit': len(key_hit), 'struct': struct}
    flags = []
    if r['baby_kept'] < 0.5: flags.append('宝宝题和热身小题接不上')
    if r['mini_kept'] < 0.5: flags.append('热身小题和原题接不上')
    if r['sol_new'] > 0.5 and snew >= 4: flags.append('热身小题到原题一步跳太大')
    if keys and not key_hit: flags.append('关键行热身小题没练到')
    if struct: flags.append('宝宝题没用原题的' + '/'.join(struct))
    r['flags'] = flags
    out.append(r)
json.dump(out, open(os.path.join(HERE, 'ladder_audit.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
C = collections.Counter(f for r in out for f in r['flags'])
by = collections.defaultdict(lambda: [0, 0])
for r in out: by[r['src']][0] += 1; by[r['src']][1] += bool(r['flags'])
print('problems', len(out), '| no flag', sum(1 for r in out if not r['flags']))
for k, v in C.most_common(): print(' ', k, v)
print('by list (problems, flagged):', dict(by))
