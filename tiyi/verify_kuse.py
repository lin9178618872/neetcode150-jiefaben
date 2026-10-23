"""Checks tiyi/kuse/<id>.json: one {how, when} per ★ line of the problem's key solution, plain kid-level text.
usage: python verify_kuse.py <batch.json>   (or ids)  → one line per problem with problems, then 「通过 N / N」"""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import HERE, page_data
args = sys.argv[1:]
ids = json.load(open(args[0], encoding='utf-8')) if len(args) == 1 and args[0].endswith('.json') else args
D = {p['id']: p for p in page_data()}
def key_sol(p): return next((s for s in p.get('sols', []) if s.get('key')), None)
def check(where, s, lo, hi, bad):
    if not isinstance(s, str) or not s.strip(): bad.append(where + '：空的'); return
    if len(s) > hi: bad.append('%s：太长（%d 字，最多 %d）' % (where, len(s), hi))
    if len(s) < lo: bad.append('%s：太短（%d 字，至少 %d）' % (where, len(s), lo))
    if '```' in s or '\n' in s: bad.append(where + '：不要代码块、不要换行')
    if re.search(r'\bdef |\bself\b|\breturn\b', s): bad.append(where + '：不要出现 def / self / return')
    if re.search(r'第\s*\d+\s*行', s): bad.append(where + '：不要写「第 N 行」')
    if not re.search(r'[一-鿿]', s): bad.append(where + '：要用中文写')
ok = 0
for pid in ids:
    bad, f, p = [], os.path.join(HERE, 'kuse', pid + '.json'), D.get(pid)
    s = p and key_sol(p)
    if not s: bad.append('网站上没有这道题，或它没有关键行')
    elif not os.path.exists(f): bad.append('还没有 tiyi/kuse/%s.json' % pid)
    else:
        try: j = json.load(open(f, encoding='utf-8'))
        except Exception as e: j = None; bad.append('JSON 读不了：%s' % e)
        if j is not None:
            if j.get('id') != pid: bad.append('"id" 应该是 %s' % pid)
            use = j.get('use') or []
            if len(use) != len(s['key']): bad.append('"use" 应该有 %d 条（现在 %d）' % (len(s['key']), len(use)))
            for i, u in enumerate(use[:len(s['key'])]):
                if not isinstance(u, dict): bad.append('use[%d] 要是 {"how", "when"}' % i); continue
                check('use[%d].how' % i, u.get('how'), 30, 160, bad); check('use[%d].when' % i, u.get('when'), 25, 140, bad)
            hows = [u.get('how') for u in use if isinstance(u, dict)]
            if len(hows) != len(set(hows)): bad.append('几行的 how 一模一样，要各讲各的')
    if bad: print('✗ %s：%s' % (pid, '；'.join(bad[:6])))
    else: ok += 1
print('通过 %d / %d' % (ok, len(ids)))
