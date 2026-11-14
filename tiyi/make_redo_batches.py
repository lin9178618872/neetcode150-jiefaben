"""v175 rewrite 🍼 宝宝题 2 where it came out nearly as big as the original (redo_bb2_list.json: 79 problems whose 宝宝题 2 had ≥ 80% of
the original's lines; the user chose 「B. 这 79 道重写宝宝题 2」). Batches → in_redo/<name>.txt (as make_step2_batches + the old card and the
limits) and in_redo/<name>.json [{id, sol, star, baby_lines, baby_code, mini_code, orig_lines, max_lines, old_fn, old_code}] for verify_redo.py"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from common import page_data
from make_step2_batches import block
def lines(c): return [l.strip() for l in (c or '').split('\n') if l.strip() and not l.strip().startswith('#') and not l.strip().startswith('class ')]
if __name__ == '__main__':
    # v177: `make_redo_batches.py NAME id…` makes one batch of those ids (128 longest-consecutive-sequence: 「128的宝宝题2都改了吧，太长了」)
    todo = set(sys.argv[2:]) if len(sys.argv) > 2 else {x['id'] for x in json.load(open(os.path.join(HERE, 'redo_bb2_list.json'), encoding='utf-8'))}
    ps = [p for p in page_data() if p['id'] in todo]
    for k, i in enumerate(range(0, len(ps), 5)):
        name = sys.argv[1] if len(sys.argv) > 2 else 'rd_%d' % (k + 1); txt, meta = [], []
        for p in ps[i:i + 5]:
            t, m = block(p)
            old = json.load(open(os.path.join(HERE, 'bb2', p['id'] + '.json'), encoding='utf-8'))
            ol = len(lines(m['sol'])); mx = max(3, int(ol * 0.6))
            t += ('--- 旧的 🍼 宝宝题 2「%s」（太像原题了，要整张重写；函数名不能再用 %s）\n```python\n%s\n```\n'
                  '→ 新的宝宝题 2：代码最多 %d 行（原题 %d 行），和原题的代码要明显不一样，只练一个更小的本事，用更简单的输入\n\n') % (
                  old['title'], old['fn'], old['code'].rstrip(), mx, ol)
            txt.append(t)
            m.update({'orig_lines': ol, 'max_lines': mx, 'old_fn': old['fn'], 'old_code': old['code']})
            meta.append(m)
        open(os.path.join(HERE, 'in_redo', name + '.txt'), 'w', encoding='utf-8').write(''.join(txt))
        json.dump(meta, open(os.path.join(HERE, 'in_redo', name + '.json'), 'w', encoding='utf-8'), ensure_ascii=False)
    print('batches', k + 1, 'problems', len(ps))
