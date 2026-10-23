"""Checks tiyi/kuse3/<id>.json: for every ★ line one list of 2–7 steps (8–90 chars each), the last starting with 「所以」.
usage: python verify_kuse3.py <batch.json>   (or ids)  → one line per problem with problems, then 「通过 N / N」"""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import HERE, page_data
args = sys.argv[1:]
ids = json.load(open(args[0], encoding='utf-8')) if len(args) == 1 and args[0].endswith('.json') else args
D = {p['id']: p for p in page_data()}
def key_sol(p): return next((s for s in p.get('sols', []) if s.get('key')), None)
ok = 0
for pid in ids:
    bad, f, p = [], os.path.join(HERE, 'kuse3', pid + '.json'), D.get(pid)
    s = p and key_sol(p)
    if not s: bad.append('网站上没有这道题，或它没有关键行')
    elif not os.path.exists(f): bad.append('还没有 tiyi/kuse3/%s.json' % pid)
    else:
        try: j = json.load(open(f, encoding='utf-8'))
        except Exception as e: j = None; bad.append('JSON 读不了：%s' % e)
        if j is not None:
            if j.get('id') != pid: bad.append('"id" 应该是 %s' % pid)
            ws = j.get('ws') or []
            if len(ws) != len(s['key']): bad.append('"ws" 应该有 %d 组（现在 %d）' % (len(s['key']), len(ws)))
            for i, st in enumerate(ws[:len(s['key'])]):
                w = 'ws[%d]' % i
                if not isinstance(st, list) or not 2 <= len(st) <= 7: bad.append(w + ' 要是 2～7 步的列表'); continue
                for k, x in enumerate(st):
                    if not isinstance(x, str) or not 8 <= len(x) <= 90: bad.append('%s 第 %d 步长度要 8～90 字' % (w, k + 1))
                    elif '\n' in x or re.search(r'第\s*\d+\s*行', x) or re.search(r'\bdef |\bself\b|\breturn\b', x): bad.append('%s 第 %d 步：不要换行 / 「第 N 行」 / 代码词' % (w, k + 1))
                if isinstance(st[-1], str) and not st[-1].startswith('所以'): bad.append(w + ' 最后一步要以「所以」开头')
    if bad: print('✗ %s：%s' % (pid, '；'.join(bad[:6])))
    else: ok += 1
print('通过 %d / %d' % (ok, len(ids)))
