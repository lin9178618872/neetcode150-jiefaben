"""Checks tiyi/sum2/<id>.json for the problems of a batch: b2m (when the problem has 🍼 and 🧩) and one summary per 🔀/🏢 card,
each 60–220 characters of plain kid-level text (no code block, code words, line numbers or line breaks).
usage: python verify_sum2.py <batch.json>   (or ids)  → one line per problem with problems, then 「通过 N / N」"""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import HERE, page_data

args = sys.argv[1:]
ids = json.load(open(args[0], encoding='utf-8')) if len(args) == 1 and args[0].endswith('.json') else args
D = {p['id']: p for p in page_data()}

def check(where, s, bad):
    if not isinstance(s, str) or not s.strip(): bad.append(where + '：空的'); return
    if len(s) > 220: bad.append('%s：太长（%d 字，最多 220）' % (where, len(s)))
    if len(s) < 60: bad.append('%s：太短（%d 字，至少 60）' % (where, len(s)))
    if '```' in s or '\n' in s: bad.append(where + '：不要代码块、不要换行')
    if re.search(r'\bdef |\bself\b|\breturn\b', s): bad.append(where + '：不要出现 def / self / return')
    if re.search(r'第\s*\d+\s*行', s): bad.append(where + '：不要写「第 N 行」')
    if not re.search(r'[一-鿿]', s): bad.append(where + '：要用中文写')

ok = 0
for pid in ids:
    bad, f, p = [], os.path.join(HERE, 'sum2', pid + '.json'), D.get(pid)
    if p is None: bad.append('网站上没有这道题')
    elif not os.path.exists(f): bad.append('还没有 tiyi/sum2/%s.json' % pid)
    else:
        try: j = json.load(open(f, encoding='utf-8'))
        except Exception as e: j = None; bad.append('JSON 读不了：%s' % e)
        if j is not None:
            if j.get('id') != pid: bad.append('"id" 应该是 %s' % pid)
            if p.get('baby') and p.get('mini'): check('b2m', j.get('b2m'), bad)
            nv, got = len(p.get('vary') or []), j.get('vary') or []
            if len(got) != nv: bad.append('"vary" 应该有 %d 段（现在 %d）' % (nv, len(got)))
            for k, s in enumerate(got[:nv]): check('vary[%d]' % k, s, bad)
    if bad: print('✗ %s：%s' % (pid, '；'.join(bad[:6])))
    else: ok += 1
print('通过 %d / %d' % (ok, len(ids)))
