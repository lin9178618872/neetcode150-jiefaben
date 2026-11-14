"""v181 rewrite the 🍼 宝宝题 of 4 🏢 大厂真题 problems whose baby is nearly a copy of the original (redo_ztbaby_list.json: 2351 1748 453 201;
user 「把…大厂真题4道也改了吧」). A zt baby lives in tiyi/baby/<id>.json (title ask fn args tests hint code bridge idea ex) with its parts
spread over en/<id>.json baby, exwhy/<id>.json baby, sum2/<id>.json b2m (📝 总结 baby → mini), vnick/<id>.json baby, b2m/<id>.json rows
(🔍 宝宝题 → 热身小题) and kp/<id>.json cards.baby. → in_redo_zt/rz_1.txt + .json for verify_redo_ztbaby.py. Backups baby_old_v180z/<dir>__<id>.json"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from common import page_data
from make_baby2_batches import block
from evo_common import main_sol
def lines(c): return [l.strip() for l in (c or '').split('\n') if l.strip() and not l.strip().startswith('#') and not l.strip().startswith('class ')]
J = lambda f: json.load(open(os.path.join(HERE, f), encoding='utf-8'))
if __name__ == '__main__':
    todo = J('redo_ztbaby_list.json'); pd = {p['id']: p for p in page_data()}; txt, meta = [], []
    for pid in todo:
        p = pd[pid]; t, m = block(p); ob = J('baby_old_v180z/baby__%s.json' % pid); mi = J('mini/%s.json' % pid)
        ol = len(lines(main_sol(p)['c'])); mx = max(2, int(ol * 0.5))
        t += ('--- 旧的 🍼 宝宝题「%s」（几乎就是原题，要整张重写；函数名不能再用 %s）\n```python\n%s\n```\n'
              '--- 🧩 热身小题「%s」的答案（不要改）\n```python\n%s\n```\n'
              '→ 新的宝宝题：代码最多 %d 行（原题 %d 行），和原题代码的相似度要小于 0.5，只练原题里的一个小工具\n\n') % (
              ob['title'], ob['fn'], ob['code'].rstrip(), mi.get('title'), mi['code'].rstrip(), mx, ol)
        txt.append(t)
        m.update({'orig_lines': ol, 'max_lines': mx, 'old_fn': ob['fn'], 'old_code': ob['code'], 'mini_code': mi['code']})
        meta.append(m)
    open(os.path.join(HERE, 'in_redo_zt', 'rz_1.txt'), 'w', encoding='utf-8').write(''.join(txt))
    json.dump(meta, open(os.path.join(HERE, 'in_redo_zt', 'rz_1.json'), 'w', encoding='utf-8'), ensure_ascii=False)
    print('problems', len(meta))
