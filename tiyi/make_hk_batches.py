"""v194 batches for the 困难题 key-line wave (hk_plan.py). Each block gets the TARGET ★ key line its card must practise.
  python make_hk_batches.py baby            → in_redo_baby/hkb_N.txt/.json (via make_redo_baby_batches, 4 a batch, backups hk_old_v193/)
  python make_hk_batches.py bb2 LIST PRE [PER] → in_hk/PRE_N.txt/.json (the ② 宝宝题 2 of LIST, the CURRENT tiyi/baby2 as ①)"""
import json, os, re, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from common import page_data
from make_step2_batches import block
PLAN = json.load(open(os.path.join(HERE, 'hk_plan.json'), encoding='utf-8'))
J = lambda f: json.load(open(os.path.join(HERE, f), encoding='utf-8'))
def lines(c): return [l.strip() for l in (c or '').split('\n') if l.strip() and not l.strip().startswith('#') and not l.strip().startswith('class ')]

def tgt(pid, lv):
    v = PLAN[pid]; k, t = v[lv]
    other = v['baby'] if lv == 'bb2' else v['bb2']
    return ('→★ 这张新卡必须练原题的 ★ 关键句：第 %d 行 `%s`。link.lines 要包含第 %d 行；答案代码里要有一行就是这一句（可以是它的小版本，名字照原题），'
            '把那一行的行号（卡片代码从 def 那行算第 1 行）写进 okey 文件。不要去练第 %d 行（那是%s要练的）%s。\n\n') % (
            k, t, k, other[0], '② 宝宝题 2' if lv == 'baby' else '① 宝宝题',
            ('；③ 过渡题已经在练第 %s 行' % '、'.join(map(str, v['brg']))) if v['brg'] else '')

if __name__ == '__main__':
    if sys.argv[1] == 'baby':
        subprocess.run([sys.executable, os.path.join(HERE, 'make_redo_baby_batches.py'), 'hk_baby_list.json', 'hk_old_v193', 'hkb'], check=True)
        for f in sorted(os.listdir(os.path.join(HERE, 'in_redo_baby'))):
            if not re.match(r'hkb_\d+\.json$', f): continue
            base = os.path.join(HERE, 'in_redo_baby', f[:-5])
            meta = J(base + '.json'); txt = open(base + '.txt', encoding='utf-8').read()
            parts = re.split(r'(?m)^(?==== ID: )', txt)
            out = []
            for part in parts:
                m = re.match(r'=== ID: (\S+)', part)
                out.append(part.rstrip('\n') + '\n' + tgt(m.group(1), 'baby') if m else part)
            open(base + '.txt', 'w', encoding='utf-8').write(''.join(out))
            for it in meta: it['target'] = PLAN[it['id']]['baby']
            json.dump(meta, open(base + '.json', 'w', encoding='utf-8'), ensure_ascii=False)
    else:
        lst, pre = sys.argv[2], sys.argv[3]; per = int(sys.argv[4]) if len(sys.argv) > 4 else 6
        todo = J(lst); pd = {p['id']: p for p in page_data()}
        for k, i in enumerate(range(0, len(todo), per)):
            txt, meta = [], []
            for pid in todo[i:i + per]:
                p = dict(pd[pid]); p['baby'] = J('baby2/%s.json' % pid)            # the ① as it is now (rewritten in the first wave)
                t, m = block(p)
                t = re.sub(r'(?m)^→ 过渡题要练的重点句：.*\n', '', t)
                old, brg = J('hk_old_v193/bb2__%s.json' % pid), J('brg/%s.json' % pid)
                ol = len(lines(m['sol'])); nb, nr = len(lines(p['baby']['code'])), len(lines(brg['code']))
                mx = max(3, min(max(4, int(ol * 0.6)), max(nb + 2, nr)))     # small: about the size of the ① or the ③
                t += ('--- 🌉 过渡题「%s」（第 ③ 级，不要改它；你的 bridge 要讲新宝宝题 2 怎么接到它）\n```python\n%s\n```\n'
                      '--- 旧的 🍼 宝宝题 2「%s」（练的不是原题关键句，要整张重写；函数名不能再用 %s）\n```python\n%s\n```\n'
                      '→ 新的宝宝题 2：代码最多 %d 行（不算空行；宝宝题 %d 行，过渡题 %d 行，原题 %d 行）；和原题代码的相似度要小于 0.5，和宝宝题的代码相似度也要小于 0.5\n') % (
                      brg['title'], brg['code'].rstrip(), old['title'], old['fn'], old['code'].rstrip(), mx, nb, nr, ol)
                txt.append(t + tgt(pid, 'bb2'))
                m.update({'orig_lines': ol, 'max_lines': mx, 'old_fn': old['fn'], 'old_code': old['code'], 'diff_baby': True, 'no_baby_line': True,
                          'target': PLAN[pid]['bb2'], 'brg_code': brg['code']})
                meta.append(m)
            name = '%s_%d' % (pre, k + 1)
            open(os.path.join(HERE, 'in_hk', name + '.txt'), 'w', encoding='utf-8').write(''.join(txt))
            json.dump(meta, open(os.path.join(HERE, 'in_hk', name + '.json'), 'w', encoding='utf-8'), ensure_ascii=False)
        print('batches', k + 1, 'problems', len(todo))
