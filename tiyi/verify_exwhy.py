"""Checks tiyi/exwhy/<id>.json for the problems of a batch: one explanation per example of every card, each a short kid-level
walk through THAT example ending 「所以答案是 `<the answer as the page shows it>`」.
usage: python verify_exwhy.py <batch.json>   (or ids)  → one line per problem with problems, then 「通过 N / N」"""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import HERE, page_data
from exwhy_common import pyrepr, call, cards, examples, slot

args = sys.argv[1:]
ids = json.load(open(args[0], encoding='utf-8')) if len(args) == 1 and args[0].endswith('.json') else args
D = {p['id']: p for p in page_data()}
ok = 0
for pid in ids:
    bad = []
    f = os.path.join(HERE, 'exwhy', pid + '.json')
    p = D.get(pid)
    if p is None: bad.append('网站上没有这道题')
    elif not os.path.exists(f): bad.append('还没有 tiyi/exwhy/%s.json' % pid)
    else:
        try: j = json.load(open(f, encoding='utf-8'))
        except Exception as e: j = None; bad.append('JSON 读不了：%s' % e)
        if j is not None:
            if j.get('id') != pid: bad.append('"id" 应该是 %s' % pid)
            nv = len(p.get('vary') or [])
            if len(j.get('vary') or []) != nv: bad.append('"vary" 应该有 %d 组（现在 %d）' % (nv, len(j.get('vary') or [])))
            for lv, m in cards(p):
                exs, got = examples(m), slot(j, lv)
                if not isinstance(got, list) or len(got) != len(exs):
                    bad.append('%s：应该是 %d 段讲解的列表' % (lv, len(exs))); continue
                for i, (t, s) in enumerate(zip(exs, got)):
                    where = '%s 例子 %d' % (lv, i + 1)
                    if not isinstance(s, str) or not s.strip(): bad.append(where + '：空的'); continue
                    ans = pyrepr(t['out'])
                    limit = 260 + (len(ans) if len(ans) > 40 else 0)
                    if len(s) > limit: bad.append('%s：太长（%d 字，最多 %d）' % (where, len(s), limit))
                    if len(s) < 25: bad.append('%s：太短（%d 字）' % (where, len(s)))
                    if '```' in s or re.search(r'\bdef |\bself\b|\breturn\b', s): bad.append(where + '：不要讲代码（出现了 ``` / def / self / return）')
                    if len(ans) <= 120:
                        if ('所以答案是 `%s`' % ans) not in s: bad.append('%s：要有「所以答案是 `%s`」（答案要和页面上一模一样）' % (where, ans))
                    elif '所以答案是' not in s: bad.append(where + '：要有「所以答案是 …」')
    if bad: print('✗ %s：%s' % (pid, '；'.join(bad[:6]) + (' …（还有 %d 条）' % (len(bad) - 6) if len(bad) > 6 else '')))
    else: ok += 1
print('通过 %d / %d' % (ok, len(ids)))
