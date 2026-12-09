"""v217 🧱 分块学代码 for every nc / carl / ext problem without tiyi/blocks/<id>.json (the user: 「帮我补充哪些还没有完成的」 after the
10-problem pilot). Each item: the shown solution with line numbers (blank lines left out), its ★ key lines, the line notes' short 白话 as
hints. → tiyi/in_blocks/k_N.txt + k_N.json (ids). usage: make_blocks_batches.py [PER]"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from common import page_data
from make_step2_batches import shown_sol, stars

def todo():
    return [p for p in page_data() if p['src'] in ('nc', 'carl', 'ext') and not os.path.exists(os.path.join(HERE, 'blocks', p['id'] + '.json'))]

if __name__ == '__main__':
    PER = int(sys.argv[1]) if len(sys.argv) > 1 else 30
    sh = json.load(open(os.path.join(HERE, 'lshort.json'), encoding='utf-8'))
    P = todo(); n = 0
    for b in range(0, len(P), PER):
        n += 1; ids = []; txt = []
        for p in P[b:b + PER]:
            ids.append(p['id']); s = shown_sol(p); L = s['c'].split('\n')
            try: st = sorted(stars(p, s['c']))
            except Exception: st = []
            hint = sh.get(p['id'], {})
            txt.append('=' * 60 + '\nID: %s   %s   ★ 关键行: %s' % (p['id'], p['name'], st or '无'))
            for i, l in enumerate(L, 1):
                if l.strip(): txt.append('%3d %s%s   %s' % (i, '★' if i in st else ' ', l, ('# ' + hint[l.strip()]) if l.strip() in hint else ''))
        open(os.path.join(HERE, 'in_blocks', 'k_%d.txt' % n), 'w', encoding='utf-8').write('\n'.join(txt) + '\n')
        json.dump(ids, open(os.path.join(HERE, 'in_blocks', 'k_%d.json' % n), 'w'))
    print('batches', n, 'problems', len(P))
