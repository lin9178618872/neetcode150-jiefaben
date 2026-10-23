"""🪜 NeetCode 150 台阶修改 (the user: 「把 neetcode 150 系列的全部需要改的都改吧」): per problem the review (tiyi/ladder_review),
what to write (PLAN: new 宝宝题 / 热身小题 cards, or a new ③ 进阶小题 between 热身小题 and 原题), and the cards as they are now.
Writes tiyi/in_ladderfix/<id>.txt and tiyi/in_ladderfix/batch_N.json; the example file tiyi/ladderfix_example.json."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import HERE, page_data
OUT = os.path.join(HERE, 'in_ladderfix')
# which cards each fix writes (from the reviews' fix text): b = 宝宝题, m = 热身小题, d = new 进阶小题
PLAN = {
 'duplicate-integer': 'b', 'longest-consecutive-sequence': 'b', 'three-integer-sum': 'b', 'network-delay-time': 'b',
 'serialize-and-deserialize-binary-tree': 'b', 'palindromic-substrings': 'bm',
 'count-number-of-islands': 'm', 'design-twitter-feed': 'm', 'rotting-fruit': 'm', 'plus-one': 'bm', 'swim-in-rising-water': 'm',
 'subtree-of-a-binary-tree': 'bm',
 'find-duplicate-integer': 'd', 'foreign-dictionary': 'd', 'lru-cache': 'd', 'median-of-two-sorted-arrays': 'bd',
 'min-cost-to-connect-points': 'md', 'n-queens': 'md', 'pacific-atlantic-water-flow': 'd', 'palindrome-partitioning': 'd',
 'permutation-string': 'd', 'search-for-word-ii': 'd', 'search-for-word': 'd', 'set-zeroes-in-matrix': 'd',
 'trapping-rain-water': 'bd', 'word-ladder': 'd'}
NAME = {'b': '🍼 宝宝题（baby）', 'm': '🧩 热身小题（mini）', 'd': '🧗 进阶小题（mid，新的一级）'}

def num(code, ex=None):
    return '\n'.join('  %2d| %s' % (i + 1, l) + (('\n        讲解：' + ex[i]) if ex and i < len(ex) and ex[i] else '') for i, l in enumerate(code.split('\n')))

def card_json(m):
    m = {k: v for k, v in m.items() if k not in ('tr',)}
    return json.dumps(m, ensure_ascii=False, indent=1)

if __name__ == '__main__':
    D = {p['id']: p for p in page_data()}
    ex = D['duplicate-integer']
    json.dump({'说明': '这是网站现在 217 的宝宝题和热身小题的样子（格式范例，不是要你写的内容）', 'baby': {k: v for k, v in ex['baby'].items() if k != 'tr'},
               'mini': {k: v for k, v in ex['mini'].items() if k != 'tr'}}, open(os.path.join(HERE, 'ladderfix_example.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    ids = list(PLAN)
    for pid in ids:
        p = D[pid]; rv = json.load(open(os.path.join(HERE, 'ladder_review', pid + '.json'), encoding='utf-8'))
        s = next((s for s in p['sols'] if s.get('m')), None) or next(s for s in p['sols'] if s.get('tr'))
        plan = PLAN[pid]
        out = ['=== ID: %s' % pid, '题目：%s. %s（%s）· %s' % (p.get('n'), p['name'], p.get('cn') or '', p['diff']),
               '', '## 评审意见', '哪里不好：' + rv['problem'], '怎么改：' + rv['fix'], '',
               '## 你要写的卡片：' + '、'.join(NAME[c] for c in plan) + ('（加了进阶小题以后，台阶是 宝宝题 → 热身小题 → 进阶小题 → 原题）' if 'd' in plan else ''),
               '', '## 原题解法（网站「我的解法」里的那一份，comparisons 和 evo 的行号都按它；★ 关键行：第 %s 行）' % '、'.join(str(k['l']) for k in s.get('key') or []),
               num(s['c'], s.get('ex')), '']
        for k, lab in (('baby', '🍼 现在的宝宝题'), ('mini', '🧩 现在的热身小题')):
            out += ['## ' + lab + '（整张卡的 JSON，tr 动画省略）', card_json(p[k]), '']
        open(os.path.join(OUT, pid + '.txt'), 'w', encoding='utf-8').write('\n'.join(out))
    groups = [ids[i::9] for i in range(9)]
    for i, g in enumerate(groups, 1): json.dump(g, open(os.path.join(OUT, 'batch_%d.json' % i), 'w'))
    print('problems', len(ids), 'batches', len(groups), [len(g) for g in groups])
