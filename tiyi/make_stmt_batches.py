"""v152 📄 原题题目 中文 / English before 「我的解法」 (the user: 「把原题题目中英文版本加上去原题解法的前面吧，先加前面三个标签」).
The project has each statement in one language only: leetcode.cn's Chinese for 658 problems, NeetCode's English for the 7 paid
ones (q['text_from']). Agents translate the other one; batches:
  tiyi/in_stmt/<name>.txt   every problem's statement (common.statement), to be translated
  tiyi/in_stmt/<name>.json  [{id, to: 'en' | 'cn'}] for tiyi/verify_stmt.py
usage: PER=30 make_stmt_batches.py      (every nc / carl / ext problem not yet in tiyi/stmt/ → st_N; the English-only ones → st_cn)"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from common import page_data, statement

def block(p):
    q, text = statement(p)
    to = 'cn' if q.get('text_from') else 'en'
    head = '=== ID: %s（%s. %s / %s）→ 要写 %s\n' % (p['id'], p.get('n'), p['name'], p.get('cn', ''), {'en': 'English', 'cn': '中文'}[to])
    return head + text.strip() + '\n\n', {'id': p['id'], 'to': to}

if __name__ == '__main__':
    ps = [p for p in page_data() if p['src'] in ('nc', 'carl', 'ext')]
    todo = [p for p in ps if not os.path.exists(os.path.join(HERE, 'stmt', p['id'] + '.json'))]
    out = os.path.join(HERE, 'in_stmt'); os.makedirs(out, exist_ok=True)
    per = int(os.environ.get('PER', 30))
    to_cn = [p for p in todo if statement(p)[0].get('text_from')]
    to_en = [p for p in todo if p not in to_cn]
    groups = [('st_%d' % (k + 1), to_en[i:i + per]) for k, i in enumerate(range(0, len(to_en), per))]
    if to_cn: groups.append(('st_cn', to_cn))
    for name, part in groups:
        bs = [block(p) for p in part]
        open(os.path.join(out, name + '.txt'), 'w', encoding='utf-8').write(''.join(b[0] for b in bs))
        json.dump([b[1] for b in bs], open(os.path.join(out, name + '.json'), 'w', encoding='utf-8'), ensure_ascii=False)
    print('batches', len(groups), '| problems', sum(len(g[1]) for g in groups))
