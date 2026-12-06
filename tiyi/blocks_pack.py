"""v213 check tiyi/blocks/<id>.json against the shown solution and pack tiyi/blocks.json {id: {h: header code, b: [{t, w, k, c}]}}:
blocks in order, not overlapping, every non-blank line from the first block to the end inside a block (lines before the first block =
the header: imports, class, def), t ≤ 16 字, w ≤ 40 字, 2–6 blocks. The code goes into the pack, so the page needs no line numbers."""
import json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from common import page_data
from make_step2_batches import shown_sol

def check(p, d):
    L = shown_sol(p)['c'].split('\n'); bl = d['blocks']; errs = []
    if not 2 <= len(bl) <= 6: errs.append('块数 %d（要 2–6）' % len(bl))
    prev = 0
    for x in bl:
        if not (1 <= x['a'] <= x['b'] <= len(L)): errs.append('行号不对 %s' % x); continue
        if x['a'] <= prev: errs.append('块重叠或顺序不对：%s' % x['t'])
        if any(L[n - 1].strip() for n in range(prev + 1, x['a'])) and prev: errs.append('第 %d–%d 行没有放进任何一块' % (prev + 1, x['a'] - 1))
        prev = x['b']
        if len(re.sub('`', '', x['t'])) > 16: errs.append('名字太长：%s' % x['t'])
        if len(re.sub('`', '', x['w'])) > 40: errs.append('说明太长：%s' % x['w'])
    if any(L[n - 1].strip() for n in range(prev + 1, len(L) + 1)): errs.append('最后几行没有放进任何一块')
    return errs, L

if __name__ == '__main__':
    out, ok, bad = {}, 0, 0
    P = {p['id']: p for p in page_data()}
    for f in sorted(os.listdir(os.path.join(HERE, 'blocks'))):
        d = json.load(open(os.path.join(HERE, 'blocks', f), encoding='utf-8')); p = P.get(d['id'])
        if not p: continue
        errs, L = check(p, d)
        if errs: bad += 1; print('✗', d['id'], '；'.join(errs[:4])); continue
        ok += 1
        a0 = d['blocks'][0]['a']
        nums = lambda a, b: [n for n in range(a, b + 1) if L[n - 1].strip()]   # v214: which line of the shown solution each code line is (for its notes)
        out[d['id']] = {'h': '\n'.join(l for l in L[:a0 - 1] if l.strip()), 'hn': nums(1, a0 - 1),
                        'b': [dict({'t': x['t'], 'w': x['w'], 'c': '\n'.join(l for l in L[x['a'] - 1:x['b']] if l.strip()), 'n': nums(x['a'], x['b'])}, **({'k': 1} if x.get('k') else {})) for x in d['blocks']]}
    json.dump(out, open(os.path.join(HERE, 'blocks.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    print('blocks: %d problems ok, %d failed' % (ok, bad))
