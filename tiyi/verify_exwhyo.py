"""Checks tiyi/exwhyo/<id>.json: one kid-level explanation per official example (示例 N) of the problem's statement, in order,
each ending 「所以答案是 `<the output exactly as the statement writes it>`」.
usage: python verify_exwhyo.py <batch.json>  (or ids)  → problems with issues, then 「通过 N / N」"""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import HERE, page_data, statement, official_examples

args = sys.argv[1:]
ids = json.load(open(args[0], encoding='utf-8')) if len(args) == 1 and args[0].endswith('.json') else args
D = {p['id']: p for p in page_data()}
ok = 0
for pid in ids:
    bad = []
    f = os.path.join(HERE, 'exwhyo', pid + '.json')
    p = D.get(pid)
    if p is None: bad.append('网站上没有这道题')
    elif not os.path.exists(f): bad.append('还没有 tiyi/exwhyo/%s.json' % pid)
    else:
        exs = official_examples(statement(p)[1], pid)
        try: j = json.load(open(f, encoding='utf-8'))
        except Exception as e: j = None; bad.append('JSON 读不了：%s' % e)
        if j is not None:
            got = j.get('ex')
            if j.get('id') != pid: bad.append('"id" 应该是 %s' % pid)
            if not isinstance(got, list) or len(got) != len(exs): bad.append('"ex" 应该是 %d 段讲解的列表' % len(exs))
            else:
                for i, ((lab, _, out), s) in enumerate(zip(exs, got)):
                    where = '第 %d 段（%s）' % (i + 1, lab)
                    if not isinstance(s, str) or not s.strip(): bad.append(where + '：空的'); continue
                    limit = 300 + (len(out) if len(out) > 40 else 0)
                    if len(s) > limit: bad.append('%s：太长（%d 字，最多 %d）' % (where, len(s), limit))
                    if len(s) < 25: bad.append('%s：太短（%d 字）' % (where, len(s)))
                    if '```' in s or re.search(r'\bdef |\bself\b|\breturn\b', s): bad.append(where + '：不要讲代码（出现了 ``` / def / self / return）')
                    if len(out) <= 120:
                        if ('所以答案是 `%s`' % out) not in s: bad.append('%s：要有「所以答案是 `%s`」（和题面的输出一模一样）' % (where, out))
                    elif '所以答案是' not in s: bad.append(where + '：要有「所以答案是 …」')
    if bad: print('✗ %s：%s' % (pid, '；'.join(bad[:6])))
    else: ok += 1
print('通过 %d / %d' % (ok, len(ids)))
