"""v176 rewrite 🌉 过渡题 that came out as the original itself (redo_brg_list.json: 29 problems whose 过渡题 had ≥ 80% of the original's
lines AND code similarity ≥ 0.7; the user: 「好，就按你说的改」). Batches → in_redo_brg/rb_N.txt (make_step2_batches.block + the current
宝宝题 2 + the old 过渡题 + the limits) and in_redo_brg/rb_N.json [{id, sol, star, baby_lines, baby_code, mini_code, orig_lines, max_lines,
old_fn, old_code, bb2_code, bb2_bridge_old}] for verify_redo_brg.py. Old cards backed up in brg_old_v175/."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from common import page_data
from make_step2_batches import block
def lines(c): return [l.strip() for l in (c or '').split('\n') if l.strip() and not l.strip().startswith('#') and not l.strip().startswith('class ')]
def maxl(ol): return max(3, int(ol * 0.7))
# v178: `make_redo_brg_batches.py LIST BACKUP PREFIX` (redo_brg2_list.json brg_old_v177 rc: the 16 whose 宝宝题 2 shrank in v175/v177 and whose 过渡题 is as long as the 热身小题)
LIST, OLD, PRE = (sys.argv[1:4] if len(sys.argv) > 3 else ('redo_brg_list.json', 'brg_old_v175', 'rb'))
if __name__ == '__main__':
    todo = [x['id'] for x in json.load(open(os.path.join(HERE, LIST), encoding='utf-8'))]
    pd = {p['id']: p for p in page_data()}; ps = [pd[i] for i in todo]
    os.makedirs(os.path.join(HERE, 'in_redo_brg'), exist_ok=True)
    for k, i in enumerate(range(0, len(ps), 5)):
        name = '%s_%d' % (PRE, k + 1); txt, meta = [], []
        for p in ps[i:i + 5]:
            t, m = block(p)
            old = json.load(open(os.path.join(HERE, OLD, p['id'] + '.json'), encoding='utf-8'))
            b2 = json.load(open(os.path.join(HERE, 'bb2', p['id'] + '.json'), encoding='utf-8'))
            ol = len(lines(m['sol'])); mx = maxl(ol)
            t += ('--- 🍼 宝宝题 2「%s」（第 ② 级，不要改它的代码；只改它的 bridge 字段，让它说怎么用到你的新过渡题）\n```python\n%s\n```\n它现在的 bridge：%s\n\n'
                  '--- 旧的 🌉 过渡题「%s」（几乎就是原题，要整张重写；函数名不能再用 %s；它练的是原题第 %s 行）\n```python\n%s\n```\n'
                  '→ 新的过渡题：代码最多 %d 行（原题 %d 行），和原题代码的相似度要小于 0.6；只练那一句 ★ 重点句（连同它自己的循环），它要的东西直接当参数给进来\n\n') % (
                  b2['title'], b2['code'].rstrip(), b2.get('bridge', ''), old['title'], old['fn'],
                  '、'.join(map(str, (old.get('link') or {}).get('lines') or [])), old['code'].rstrip(), mx, ol)
            txt.append(t)
            m.update({'orig_lines': ol, 'max_lines': mx, 'old_fn': old['fn'], 'old_code': old['code'], 'bb2_code': b2['code'], 'bb2_bridge_old': b2.get('bridge', '')})
            meta.append(m)
        open(os.path.join(HERE, 'in_redo_brg', name + '.txt'), 'w', encoding='utf-8').write(''.join(txt))
        json.dump(meta, open(os.path.join(HERE, 'in_redo_brg', name + '.json'), 'w', encoding='utf-8'), ensure_ascii=False)
    print('batches', k + 1, 'problems', len(ps))
