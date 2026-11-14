"""v177 rewrite 🍼 宝宝题 (① baby, tiyi/baby2/<id>.json) where it came out nearly a copy of the original (redo_baby_list.json: 8 problems
with baby ≥ 80% of the original's lines and similarity ≥ 0.6; the user: 「把宝宝题1那8道也改了吧」). With the card go the parts made for
the old one: mini2/<id>.json b2m (🔍 宝宝题 ↔ 热身小题) + baby_s2 (📝 总结), bb2/<id>.json baby_bridge, cwhy cards.baby, canim cards.baby,
and the 逻辑清单 line (baby_logic/redo_<batch>.json). Batches → in_redo_baby/rbb_N.txt + .json for verify_redo_baby.py.
Old files backed up in baby_old_v176/<dir>__<id>.json."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from common import page_data
from make_baby2_batches import block
from evo_common import main_sol
def lines(c): return [l.strip() for l in (c or '').split('\n') if l.strip() and not l.strip().startswith('#') and not l.strip().startswith('class ')]
def maxl(ol): return max(2, int(ol * 0.5))
J = lambda f: json.load(open(os.path.join(HERE, f), encoding='utf-8'))
# v181: `make_redo_baby_batches.py LIST BACKUP PREFIX` (redo_baby2_list.json baby_old_v180 rbc)
LIST, BAK, PRE = sys.argv[1:4] if len(sys.argv) > 3 else ('redo_baby_list.json', 'baby_old_v176', 'rbb')
if __name__ == '__main__':
    todo = J(LIST); pd = {p['id']: p for p in page_data()}
    for k, i in enumerate(range(0, len(todo), 4)):
        name = '%s_%d' % (PRE, k + 1); txt, meta = [], []
        for pid in todo[i:i + 4]:
            p = pd[pid]; t, m = block(p)
            ob, m2, b2 = J(BAK + '/baby2__%s.json' % pid), J('mini2/%s.json' % pid), J('bb2/%s.json' % pid)
            ol = len(lines(main_sol(p)['c'])); mx = maxl(ol)
            t += ('--- 旧的 🍼 宝宝题「%s」（几乎就是原题，要整张重写；函数名不能再用 %s）\n```python\n%s\n```\n'
                  '--- 🍼 宝宝题 2「%s」（第 ② 级，不要改它的代码；只改它的 baby_bridge：从你的新宝宝题怎么走到它）\n```python\n%s\n```\n它现在的 baby_bridge：%s\n'
                  '--- 🧩 热身小题「%s」的答案（不要改；只重写 tiyi/mini2/%s.json 里的 b2m 和 baby_s2）\n```python\n%s\n```\n它现在的 baby_s2：%s\n'
                  '→ 新的宝宝题：代码最多 %d 行（原题 %d 行，宝宝题 2 是 %d 行），和原题代码的相似度要小于 0.5，只练原题里的一个小工具\n\n') % (
                  ob['title'], ob['fn'], ob['code'].rstrip(), b2['title'], b2['code'].rstrip(), b2.get('baby_bridge', ''),
                  m2['title'], pid, m2['code'].rstrip(), m2.get('baby_s2', ''), mx, ol, len(lines(b2['code'])))
            txt.append(t)
            m.update({'orig_lines': ol, 'max_lines': mx, 'old_fn': ob['fn'], 'old_code': ob['code'], 'bb2_code': b2['code'],
                      'bb2_bb_old': b2.get('baby_bridge', ''), 's2_old': m2.get('baby_s2', ''), 'mini_code': m2['code'], 'bak': BAK})
            meta.append(m)
        open(os.path.join(HERE, 'in_redo_baby', name + '.txt'), 'w', encoding='utf-8').write(''.join(txt))
        json.dump(meta, open(os.path.join(HERE, 'in_redo_baby', name + '.json'), 'w', encoding='utf-8'), ensure_ascii=False)
    print('batches', k + 1, 'problems', len(todo))
