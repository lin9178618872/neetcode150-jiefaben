"""v154 🤔 代码为什么这样写: batches for the agents —
  tiyi/in_why/<name>.txt   per problem: the statement (Chinese, the 📄 card's text) and 我的解法's first solution with line numbers
  tiyi/in_why/<name>.json  [{id}] for tiyi/verify_why.py
usage: PER=20 make_why_batches.py   (every nc / carl / ext problem not yet in tiyi/why/ → w_N)"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from common import page_data
from evo_common import shown_sol

if __name__ == '__main__':
    st = json.load(open(os.path.join(HERE, 'stmt_all.json'), encoding='utf-8'))
    ps = [p for p in page_data() if p['src'] in ('nc', 'carl', 'ext') and not os.path.exists(os.path.join(HERE, 'why', p['id'] + '.json'))]
    out = os.path.join(HERE, 'in_why'); os.makedirs(out, exist_ok=True)
    per = int(os.environ.get('PER', 20)); n = 0
    for k, i in enumerate(range(0, len(ps), per)):
        part, txt = ps[i:i + per], ''
        for p in part:
            code = shown_sol(p)['c'].rstrip('\n')
            txt += '=== ID: %s（%s. %s）\n--- 题目\n%s\n--- 「我的解法」第一份（行号就是 lines 要写的）\n%s\n\n' % (
                p['id'], p.get('n'), p.get('cn') or p['name'], (st.get(p['id']) or {}).get('cn', ''),
                '\n'.join('%2d | %s' % (j + 1, l) for j, l in enumerate(code.split('\n'))))
        open(os.path.join(out, '%s_%d.txt' % (os.environ.get('NAME', 'w'), k + 1)), 'w', encoding='utf-8').write(txt)
        json.dump([{'id': p['id']} for p in part], open(os.path.join(out, '%s_%d.json' % (os.environ.get('NAME', 'w'), k + 1)), 'w', encoding='utf-8'), ensure_ascii=False)
        n += 1
    print('batches', n, '| problems', len(ps))
