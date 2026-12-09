"""check tiyi/blocks/<id>.json for a batch: python verify_blocks.py tiyi/in_blocks/k_N.json (same rules as blocks_pack.check, plus:
fields only id / blocks, each block t / w / a / b (/ k: 1), t 4–16 字, w 8–40 字, at least one ★ block when the problem has ★ lines,
and the ★ block holds a ★ line)."""
import json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from common import page_data
from make_step2_batches import shown_sol, stars
from blocks_pack import check as pack_check

def check(p):
    f = os.path.join(HERE, 'blocks', p['id'] + '.json')
    if not os.path.exists(f): return ['没有文件']
    try: d = json.load(open(f, encoding='utf-8'))
    except Exception as e: return ['JSON 读不出来：%s' % e]
    if set(d) != {'id', 'blocks'} or d['id'] != p['id']: return ['字段要正好是 id、blocks']
    errs = []
    for x in d['blocks']:
        if not set(x) <= {'t', 'w', 'a', 'b', 'k'} or not {'t', 'w', 'a', 'b'} <= set(x): errs.append('块的字段要是 t w a b（k 可选）：%s' % x); continue
        if not isinstance(x['a'], int) or not isinstance(x['b'], int): errs.append('a、b 要是整数行号'); continue
        if not 4 <= len(re.sub('`', '', x['t'])) <= 16: errs.append('t 要 4–16 字：%s' % x['t'])
        if not 8 <= len(re.sub('`', '', x['w'])) <= 40: errs.append('w 要 8–40 字：%s' % x['w'])
        if 'k' in x and x['k'] != 1: errs.append('k 只能是 1')
    if errs: return errs
    e2, L = pack_check(p, d); errs += e2
    try: st = set(stars(p, shown_sol(p)['c']))
    except Exception: st = set()
    ks = [x for x in d['blocks'] if x.get('k')]
    if st and not ks: errs.append('有 ★ 关键行 %s，要把含它的那块标 k: 1' % sorted(st))
    for x in ks:
        if st and not any(x['a'] <= n <= x['b'] for n in st): errs.append('标 ★ 的块「%s」里没有 ★ 关键行' % x['t'])
    return errs

if __name__ == '__main__':
    P = {p['id']: p for p in page_data()}
    ids = json.load(open(sys.argv[1])) if len(sys.argv) > 1 else [i for i, p in P.items() if p['src'] in ('nc', 'carl', 'ext')]
    ok = 0
    for i in ids:
        e = check(P[i])
        if e: print('✗', i, '；'.join(e[:5]))
        else: ok += 1
    print('通过 %d / %d' % (ok, len(ids)))
