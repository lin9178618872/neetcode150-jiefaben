"""Check the 🔍 宝宝题 → 热身小题 comparisons (tiyi/b2m/<id>.json): python verify_b2m.py tiyi/in/b2m_N.json  (a list of {id})
A comparison is a list of rows in the order of the 热身小题 answer: each row puts some lines of the 宝宝题 answer (b) beside
some lines of the 热身小题 answer (m), with a short 小学生 note (why) saying what changed and why:
  b and m, the same line  → 一样 (no note needed)      b and m, different → 改了
  only m                  → 新加                        only b             → 拿掉
Every line of the 热身小题 answer is in exactly one row, in order; every line of the 宝宝题 answer is in at least one row."""
import json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from verify_vary import check_text                           # noqa: E402

KEYS, ROWKEYS = {'id', 'rows'}, {'b', 'm', 'why'}
TAGS = re.compile(r'^\s*(改了|新加|拿掉|一样|新加的|改成)\s*[：:]')

def kind(row, bl, ml):
    if not row['m']: return 'gone'
    if not row['b']: return 'new'
    if len(row['b']) == 1 and len(row['m']) == 1 and bl[row['b'][0] - 1].strip() == ml[row['m'][0] - 1].strip(): return 'same'
    return 'chg'

def check(pid, j=None, b=None, m=None):
    """j, b, m: the table, the 宝宝题 and the 热身小题 given directly (verify_mini2.py) instead of read from tiyi/b2m, baby, mini"""
    bad = []
    if j is None:
        try:
            j = json.load(open(os.path.join(HERE, 'b2m', pid + '.json'), encoding='utf-8'))
        except FileNotFoundError:
            return ['缺少 tiyi/b2m/%s.json' % pid]
        except Exception as e:
            return ['JSON 读不出来 %s' % e]
    if b is None: b = json.load(open(os.path.join(HERE, 'baby', pid + '.json'), encoding='utf-8'))
    if m is None: m = json.load(open(os.path.join(HERE, 'mini', pid + '.json'), encoding='utf-8'))
    bl, ml = b['code'].split('\n'), m['code'].split('\n')
    bnon = [i + 1 for i, l in enumerate(bl) if l.strip()]
    mnon = [i + 1 for i, l in enumerate(ml) if l.strip()]
    if not isinstance(j, dict) or set(j) != KEYS: return ['字段要正好是 %s' % sorted(KEYS)]
    if j.get('id') != pid: bad.append('id 应该是 %s' % pid)
    rows = j.get('rows')
    if not isinstance(rows, list) or not (2 <= len(rows) <= 40): return bad + ['rows 要是 2–40 行的列表']
    order, uses, kinds = [], {}, []
    for k, r in enumerate(rows):
        nm = 'rows[%d]' % k
        if not isinstance(r, dict) or not ({'b', 'm'} <= set(r) <= ROWKEYS):
            bad.append('%s 要像 {"b": [宝宝题行号], "m": [热身小题行号], "why": "…"}' % nm); kinds.append(None); continue
        if not all(isinstance(r[x], list) and all(isinstance(n, int) and not isinstance(n, bool) for n in r[x]) for x in ('b', 'm')):
            bad.append('%s 的 b、m 要是行号列表' % nm); kinds.append(None); continue
        if not r['b'] and not r['m']: bad.append('%s 的 b 和 m 不能都是空的' % nm); kinds.append(None); continue
        if r['b'] != sorted(set(r['b'])) or r['m'] != sorted(set(r['m'])): bad.append('%s 的行号要从小到大、不重复' % nm)
        if any(n not in bnon for n in r['b']): bad.append('%s 的 b 里有宝宝题答案没有的行（或空行）：%s（宝宝题答案是第 1–%d 行）' % (nm, [n for n in r['b'] if n not in bnon], len(bl)))
        if any(n not in mnon for n in r['m']): bad.append('%s 的 m 里有热身小题答案没有的行（或空行）：%s（热身小题答案是第 1–%d 行）' % (nm, [n for n in r['m'] if n not in mnon], len(ml)))
        if any(n not in bnon for n in r['b']) or any(n not in mnon for n in r['m']): kinds.append(None); continue
        if r['m'] and r['m'] != mnon[mnon.index(r['m'][0]):mnon.index(r['m'][0]) + len(r['m'])]:
            bad.append('%s 的 m 要是连着的几行（现在是 %s）' % (nm, r['m']))
        t = kind(r, bl, ml)
        kinds.append(t)
        order += r['m']
        for n in r['b']: uses.setdefault(n, []).append(t)
        why = r.get('why')
        if t == 'same':
            if why is not None: check_text(nm + ' 的 why', why, 4, 40, [b['code'], m['code']], 2, bad)
        elif why is None: bad.append('%s 不是一样的一行，要写 why：%s' % (nm, {'chg': '改了什么、为什么改', 'new': '为什么要新加这几行', 'gone': '为什么热身小题不要这几行了'}[t]))
        else:
            check_text(nm + ' 的 why', why, 6, 80, [b['code'], m['code']], 4, bad, '宝宝题或热身小题的答案')
            if isinstance(why, str) and TAGS.match(why): bad.append('%s 的 why 开头不用写「改了：」「新加：」这种标签，页面会自己标' % nm)
    if order != mnon:
        miss, dup = [n for n in mnon if n not in order], sorted({n for n in order if order.count(n) > 1})
        bad.append('热身小题答案的每一行要正好出现一次、按顺序排' + ('；漏了 %s' % miss if miss else '') + ('；重复了 %s' % dup if dup else '') +
                   ('；顺序不对' if not miss and not dup else ''))
    miss = [n for n in bnon if n not in uses]
    if miss: bad.append('宝宝题答案的第 %s 行没有出现在任何一行里（不要了就写一行 {"b": [行号], "m": [], "why": "…"}）' % miss)
    for n, ts in uses.items():
        if len(ts) > 1 and any(t in ('same', 'gone') for t in ts):
            bad.append('宝宝题第 %d 行出现了好几次：只有「改了」的行能把一行宝宝题拆成好几行' % n)
    # a 热身小题 line written exactly like a 宝宝题 line is 一样, not 新加
    left = {}
    for n in bnon: left[bl[n - 1].strip()] = left.get(bl[n - 1].strip(), 0) + 1
    for r, t in zip(rows, kinds):
        if t == 'same': left[ml[r['m'][0] - 1].strip()] -= 1
    for k, (r, t) in enumerate(zip(rows, kinds)):
        if t == 'new':
            for n in r['m']:
                s = ml[n - 1].strip()
                if left.get(s, 0) > 0:
                    same = [x for x in bnon if bl[x - 1].strip() == s]
                    bad.append('热身小题第 %d 行 `%s` 和宝宝题第 %s 行一模一样，应该单独写一行「一样」：{"b": [%d], "m": [%d]}' % (n, s[:40], same, same[0], n))
    # the two headers side by side at the top
    bdef = next((n for n in bnon if re.match(r'def\s+' + re.escape(b['fn']) + r'\s*\(', bl[n - 1])), None)
    mdef = next((n for n in mnon if re.match(r'def\s+' + re.escape(m['fn']) + r'\s*\(', ml[n - 1])), None)
    if bdef and mdef and not any(isinstance(r, dict) and mdef in (r.get('m') or []) and bdef in (r.get('b') or []) for r in rows):
        bad.append('两个函数头（宝宝题第 %d 行、热身小题第 %d 行）要放在同一行里比：{"b": [%d], "m": [%d], "why": "…"}' % (bdef, mdef, bdef, mdef))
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
