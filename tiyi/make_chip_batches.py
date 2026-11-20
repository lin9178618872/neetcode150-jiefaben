"""v197 灰色字在这一行的白话 (the user: 「我是改成白话这个在这句代码的功能，不是他的正常意思」 → 「麻烦改全部 665 题简单功能意思就行，不用详细解析」).
For every nc/carl/ext problem: the grey `chips` of the line notes of the shown solution (我的解法 first tab = shown_sol) and of the
③ 过渡题 (tiyi/brg/<id>.json). One short sentence per (line, chip): what that word / name does IN THAT LINE.
→ tiyi/in_chip/c_N.txt (for the agent) + c_N.json (ids). usage: make_chip_batches.py [PER]
Also importable: items(p) → {'sol': [(n, code, ex, [chips])], 'brg': [...]}"""
import json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from common import page_data
from make_step2_batches import shown_sol

def chips(ex):
    out = []
    for m in re.findall(r'`([^`]+)`', ex or ''):
        if m not in out: out.append(m)
    return out

def part(code, ex):
    L = (code or '').split('\n'); r = []
    for i, e in enumerate(ex or []):
        c = chips(e)
        if c and i < len(L): r.append((i + 1, L[i], e, c))
    return r

def items(p):
    s = shown_sol(p)
    d = {'sol': part(s['c'], s.get('ex'))}
    f = os.path.join(HERE, 'brg', p['id'] + '.json')
    if os.path.exists(f):
        b = json.load(open(f, encoding='utf-8')); d['brg'] = part(b.get('code'), b.get('ex'))
    else: d['brg'] = []
    return d

def todo():
    return [p for p in page_data() if p['src'] in ('nc', 'carl', 'ext')]

if __name__ == '__main__':
    PER = int(sys.argv[1]) if len(sys.argv) > 1 else 15
    P = todo(); n = 0; tot = 0
    for b in range(0, len(P), PER):
        n += 1; ids = []; txt = []
        for p in P[b:b + PER]:
            d = items(p); ids.append(p['id'])
            txt.append('=' * 60 + '\nID: ' + p['id'] + '   ' + p['name'])
            for k, name in (('sol', '原题（我的解法）'), ('brg', '③ 过渡题')):
                if not d[k]: continue
                txt.append('--- ' + k + '  ' + name)
                for ln, code, ex, cs in d[k]:
                    tot += len(cs)
                    txt.append('%3d | %s\n    讲解：%s\n    灰色字：%s' % (ln, code, ex, ' ‖ '.join(cs)))
        open(os.path.join(HERE, 'in_chip', 'c_%d.txt' % n), 'w', encoding='utf-8').write('\n'.join(txt) + '\n')
        json.dump(ids, open(os.path.join(HERE, 'in_chip', 'c_%d.json' % n), 'w'))
    print('batches', n, 'problems', len(P), 'chips', tot)
