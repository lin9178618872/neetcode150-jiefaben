"""Check the 🔍 热身小题 → 原题 comparisons (tiyi/m2s/<id>.json): python verify_m2s.py tiyi/in/m2s_N.json  (a list of {id})
Like verify_b2m.py, one step up: each row puts some lines of the 热身小题 answer (m) beside some lines of the original
solution (s — the one the 热身小题 was made from, evo_common.main_sol), with a short 小学生 note (why):
  m and s, the same line → 一样      m and s, different → 改了      only s → 新加      only m → 拿掉
Every line of the solution that counts (evo_common.need_lines: not blank, not only a comment or brackets) is in exactly one
row, in order; every line of the 热身小题 answer is in at least one row."""
import json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from verify_vary import check_text                           # noqa: E402
from evo_common import main_sol, need_lines                  # noqa: E402
from common import page_data                                 # noqa: E402

KEYS, ROWKEYS = {'id', 'rows'}, {'m', 's', 'why'}
TAGS = re.compile(r'^\s*(改了|新加|拿掉|一样|新加的|改成)\s*[：:]')
_SOLS = None

def sol_of(pid):
    global _SOLS
    if _SOLS is None: _SOLS = {p['id']: main_sol(p) for p in page_data()}
    return _SOLS[pid]

def kind(row, ml, sl):
    if not row['s']: return 'gone'
    if not row['m']: return 'new'
    if len(row['m']) == 1 and len(row['s']) == 1 and ml[row['m'][0] - 1].strip() == sl[row['s'][0] - 1].strip(): return 'same'
    return 'chg'

def check(pid, j=None, m=None):
    """j, m: the table and the 热身小题 given directly (verify_mini2.py) instead of read from tiyi/m2s, tiyi/mini"""
    bad = []
    if j is None:
        try:
            j = json.load(open(os.path.join(HERE, 'm2s', pid + '.json'), encoding='utf-8'))
        except FileNotFoundError:
            return ['缺少 tiyi/m2s/%s.json' % pid]
        except Exception as e:
            return ['JSON 读不出来 %s' % e]
    if m is None: m = json.load(open(os.path.join(HERE, 'mini', pid + '.json'), encoding='utf-8'))
    s = sol_of(pid)
    ml, sl = m['code'].split('\n'), s['c'].split('\n')
    mnon = [i + 1 for i, l in enumerate(ml) if l.strip()]
    sneed = need_lines(s['c'])
    if not isinstance(j, dict) or set(j) != KEYS: return ['字段要正好是 %s' % sorted(KEYS)]
    if j.get('id') != pid: bad.append('id 应该是 %s' % pid)
    rows = j.get('rows')
    if not isinstance(rows, list) or not (2 <= len(rows) <= 60): return bad + ['rows 要是 2–60 行的列表']
    order, uses, kinds = [], {}, []
    for k, r in enumerate(rows):
        nm = 'rows[%d]' % k
        if not isinstance(r, dict) or not ({'m', 's'} <= set(r) <= ROWKEYS):
            bad.append('%s 要像 {"m": [热身小题行号], "s": [原题行号], "why": "…"}' % nm); kinds.append(None); continue
        if not all(isinstance(r[x], list) and all(isinstance(n, int) and not isinstance(n, bool) for n in r[x]) for x in ('m', 's')):
            bad.append('%s 的 m、s 要是行号列表' % nm); kinds.append(None); continue
        if not r['m'] and not r['s']: bad.append('%s 的 m 和 s 不能都是空的' % nm); kinds.append(None); continue
        if r['m'] != sorted(set(r['m'])) or r['s'] != sorted(set(r['s'])): bad.append('%s 的行号要从小到大、不重复' % nm)
        if any(n not in mnon for n in r['m']): bad.append('%s 的 m 里有热身小题答案没有的行（或空行）：%s（热身小题答案是第 1–%d 行）' % (nm, [n for n in r['m'] if n not in mnon], len(ml)))
        if any(n not in sneed for n in r['s']): bad.append('%s 的 s 里有不用分的行（空行、只有注释或括号的行）或原题解法没有的行：%s（要分的是 %s）' % (nm, [n for n in r['s'] if n not in sneed], sneed))
        if any(n not in mnon for n in r['m']) or any(n not in sneed for n in r['s']): kinds.append(None); continue
        if r['s'] and r['s'] != sneed[sneed.index(r['s'][0]):sneed.index(r['s'][0]) + len(r['s'])]:
            bad.append('%s 的 s 要是「要分的行」里连着的几行（现在是 %s）' % (nm, r['s']))
        t = kind(r, ml, sl)
        kinds.append(t)
        order += r['s']
        for n in r['m']: uses.setdefault(n, []).append(t)
        why = r.get('why')
        if t == 'same':
            if why is not None: check_text(nm + ' 的 why', why, 4, 40, [m['code'], s['c']], 2, bad)
        elif why is None: bad.append('%s 不是一样的一行，要写 why：%s' % (nm, {'chg': '改了什么、为什么改', 'new': '原题为什么要新加这几行', 'gone': '为什么原题不要这几行了'}[t]))
        else:
            check_text(nm + ' 的 why', why, 6, 80, [m['code'], s['c']], 4, bad, '热身小题的答案或原题解法')
            if isinstance(why, str) and TAGS.match(why): bad.append('%s 的 why 开头不用写「改了：」「新加：」这种标签，页面会自己标' % nm)
    if order != sneed:
        miss, dup = [n for n in sneed if n not in order], sorted({n for n in order if order.count(n) > 1})
        bad.append('原题解法要分的每一行要正好出现一次、按顺序排' + ('；漏了 %s' % miss if miss else '') + ('；重复了 %s' % dup if dup else '') +
                   ('；顺序不对' if not miss and not dup else ''))
    miss = [n for n in mnon if n not in uses]
    if miss: bad.append('热身小题答案的第 %s 行没有出现在任何一行里（原题不要了就写一行 {"m": [行号], "s": [], "why": "…"}）' % miss)
    for n, ts in uses.items():
        if len(ts) > 1 and any(t in ('same', 'gone') for t in ts):
            bad.append('热身小题第 %d 行出现了好几次：只有「改了」的行能把一行热身小题拆成好几行' % n)
    # a solution line written exactly like a 热身小题 line is 一样, not 新加
    left = {}
    for n in mnon: left[ml[n - 1].strip()] = left.get(ml[n - 1].strip(), 0) + 1
    for r, t in zip(rows, kinds):
        if t == 'same': left[sl[r['s'][0] - 1].strip()] -= 1
    for r, t in zip(rows, kinds):
        if t == 'new':
            for n in r['s']:
                x = sl[n - 1].strip()
                if left.get(x, 0) > 0:
                    same = [y for y in mnon if ml[y - 1].strip() == x]
                    bad.append('原题第 %d 行 `%s` 和热身小题第 %s 行一模一样，应该单独写一行「一样」：{"m": [%d], "s": [%d]}' % (n, x[:40], same, same[0], n))
    # the 热身小题's function goes somewhere in the solution
    mdef = next((n for n in mnon if re.match(r'def\s+' + re.escape(m['fn']) + r'\s*\(', ml[n - 1])), None)
    if mdef and not any(isinstance(r, dict) and mdef in (r.get('m') or []) and r.get('s') for r in rows):
        bad.append('热身小题的函数头（第 %d 行）要和原题里对应的那一行放在一起比（通常是原题的方法头 `def …(self, …)`，或者原题里做同一件事的那个函数）' % mdef)
    return bad

if __name__ == '__main__':
    batch = json.load(open(sys.argv[1], encoding='utf-8'))
    ok = 0
    for x in batch:
        bad = check(x['id'])
        if bad: print('✗ %s: %s' % (x['id'], '；'.join(dict.fromkeys(bad))))
        else: ok += 1
    print('通过 %d / %d' % (ok, len(batch)))
    sys.exit(0 if ok == len(batch) else 1)
