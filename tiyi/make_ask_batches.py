"""v153 题目自己讲清楚 (the user: 「宝宝题跟热身小题题目不要省略说一些变量直接用它…例如"沿用原题的 nums 和 target。"，又要我回去看
原题才能看懂…最好这样"给你一排数 nums（可能有重复的数）和目标数 target。"」): rewrite the `ask` (and en.ask) of every new 🍼 / 🧩
card so it introduces each name in plain words and never leans on the original. Batches for the agents:
  tiyi/in_ask/<name>.txt   per problem: the 🍼 and 🧩 card's ask, args, code, first example, the 大白话 give lines (what each name is)
  tiyi/in_ask/<name>.json  [{id}] for tiyi/verify_ask.py
usage: PER=25 make_ask_batches.py   (every nc / carl / ext problem → a_N)"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from common import page_data

def card(kind, e):
    t = e['tests'][0]
    return ('--- %s「%s」 file tiyi/%s/%s.json\nask: %s\nargs: %s\n第一个例子: %s → %s\n每个名字是什么（大白话）: %s\n小名: %s\n代码:\n%s\n' %
            ({'baby2': '🍼 宝宝题', 'mini2': '🧩 热身小题'}[kind], e['title'], kind, e['id'], e['ask'], ', '.join(e['args']),
             json.dumps(t['in'], ensure_ascii=False)[:300], json.dumps(t['out'], ensure_ascii=False)[:120],
             ' | '.join(e['plain'].get('give', [])), json.dumps(e.get('nick', {}), ensure_ascii=False), e['code']))

if __name__ == '__main__':
    ps = [p for p in page_data() if p['src'] in ('nc', 'carl', 'ext')]
    out = os.path.join(HERE, 'in_ask'); os.makedirs(out, exist_ok=True)
    per = int(os.environ.get('PER', 25))
    n = 0
    for k, i in enumerate(range(0, len(ps), per)):
        part, txt = ps[i:i + per], ''
        for p in part:
            txt += '=== ID: %s（原题：%s. %s）\n' % (p['id'], p.get('n'), p.get('cn') or p['name'])
            for kind in ('baby2', 'mini2'):
                txt += card(kind, json.load(open(os.path.join(HERE, kind, p['id'] + '.json'), encoding='utf-8')))
            txt += '\n'
        open(os.path.join(out, 'a_%d.txt' % (k + 1)), 'w', encoding='utf-8').write(txt)
        json.dump([{'id': p['id']} for p in part], open(os.path.join(out, 'a_%d.json' % (k + 1)), 'w', encoding='utf-8'), ensure_ascii=False)
        n += 1
    print('batches', n, '| problems', len(ps))
