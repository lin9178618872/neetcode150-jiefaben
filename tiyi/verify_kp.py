"""Check the 🆕 新知识点 tags of one batch: python verify_kp.py tiyi/in/kp_N.json  (a list of {id})
tiyi/kp/<id>.json = {"id", "cards": {"baby": [{"k": key, "lines": [n, …]}, …], "mini": […], "sol": […], "v0": […], "v1": […], "v2": […]},
"new": [{"key": "new_…", "group", "name", "tip"}]} — the methods, uses and tricks (tiyi/kp_taxonomy.json) each card's code uses,
with the lines where it shows. (The Python 写法 are found by kp_syntax.py, not tagged.) "sol" is left out when the solution is in Java."""
import json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from verify_en import cards as zh_cards                         # noqa: E402

TAX = {x['key']: x for x in json.load(open(os.path.join(HERE, 'kp_taxonomy.json'), encoding='utf-8'))}
GROUPS = {'数据结构的用法', '解题方法', '小技巧'}
CJK = re.compile(r'[一-鿿]')
_SOLS = None

def codes(pid):
    """{card: code} for the six cards of a problem (no "sol" when the solution is not Python)"""
    global _SOLS
    if _SOLS is None:
        from common import page_data
        from evo_common import main_sol
        _SOLS = {p['id']: main_sol(p) for p in page_data()}
    z, s = zh_cards(pid), _SOLS[pid]
    out = {'baby': z['baby']['code'], 'mini': z['mini']['code']}
    # v120 🪜 台阶修改 (tiyi/ladderfix): a new 宝宝题 / 热身小题, and a new 🧗 进阶小题 between the 热身小题 and the solution
    f = os.path.join(HERE, 'ladderfix', pid + '.json')
    fx = json.load(open(f, encoding='utf-8')) if os.path.exists(f) else {}
    for k in ('baby', 'mini'):
        if (fx.get(k) or {}).get('code'): out[k] = fx[k]['code']
    if (fx.get('mid') or {}).get('code'): out['mid'] = fx['mid']['code']
    if s['l'] == 'py': out['sol'] = s['c']
    out.update({'v0': z['v0']['code'], 'v1': z['v1']['code'], 'v2': z['v2']['code']})
    return out

def check(pid):
    bad = []
    try:
        j = json.load(open(os.path.join(HERE, 'kp', pid + '.json'), encoding='utf-8'))
    except FileNotFoundError:
        return ['缺少 tiyi/kp/%s.json' % pid]
    except Exception as e:
        return ['JSON 读不出来 %s' % e]
    if not isinstance(j, dict) or set(j) != {'id', 'cards', 'new'}: return ['字段要正好是 id、cards、new']
    if j['id'] != pid: bad.append('id 应该是 %s' % pid)
    cs, new = codes(pid), j['new']
    if not isinstance(new, list): return bad + ['new 要是列表（没有新的就写 []）']
    newkeys = {}
    for k, x in enumerate(new):
        if not isinstance(x, dict) or set(x) != {'key', 'group', 'name', 'tip'}: bad.append('new[%d] 要正好有 key、group、name、tip' % k); continue
        if not re.fullmatch(r'new_[a-z0-9_]{2,30}', x['key'] or ''): bad.append('new[%d] 的 key 要像 new_xxx（小写英文和下划线）' % k)
        if x['group'] not in GROUPS: bad.append('new[%d] 的 group 要是 %s 之一' % (k, sorted(GROUPS)))
        if not (isinstance(x['name'], str) and 3 <= len(x['name']) <= 24 and CJK.search(x['name'])): bad.append('new[%d] 的 name 要 3–24 字的中文' % k)
        if not (isinstance(x['tip'], str) and 6 <= len(x['tip']) <= 70): bad.append('new[%d] 的 tip 要 6–70 字' % k)
        newkeys[x['key']] = x
    if len(new) > 2: bad.append('一道题最多新加 2 个知识点（先在 tiyi/kp_taxonomy.json 里找）')
    if not isinstance(j['cards'], dict) or set(j['cards']) != set(cs):
        return bad + ['cards 要正好有 %s' % sorted(cs, key=list(cs).index)]
    used = set()
    for name, code in cs.items():
        tags = j['cards'][name]
        lines = code.split('\n')
        nonblank = {i + 1 for i, l in enumerate(lines) if l.strip()}
        if not isinstance(tags, list) or not (1 <= len(tags) <= 5): bad.append('%s 要标 1–5 个' % name); continue
        seen = set()
        for t in tags:
            if not isinstance(t, dict) or set(t) != {'k', 'lines'}: bad.append('%s 里每一项要像 {"k": …, "lines": […]}' % name); continue
            k, ls = t['k'], t['lines']
            if k not in TAX and k not in newkeys: bad.append('%s 的 %s 不在 tiyi/kp_taxonomy.json 里，也不在 new 里' % (name, k))
            if k in seen: bad.append('%s 里 %s 写了两次' % (name, k))
            seen.add(k); used.add(k)
            if not isinstance(ls, list) or not (1 <= len(ls) <= 8) or not all(isinstance(n, int) and n in nonblank for n in ls) or ls != sorted(set(ls)):
                bad.append('%s 的 %s 的 lines 要是 1–8 个从小到大、不重复、不是空行的行号（这段代码是第 1–%d 行）' % (name, k, len(lines)))
    for k in newkeys:
        if k not in used: bad.append('新加的 %s 没有用在任何一张卡上' % k)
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
