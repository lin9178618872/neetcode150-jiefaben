"""Batches for 🧒 动画小学生版 — a Chinese nickname for every variable the animations show. Per problem, every card that has a
recorded run: sol (我的解法 / 参考解法 ▶ 运行动画), baby, mini, v0, v1, v2 (🎬 答案动画), k1.. (⭐ 关键行的 💻 代码例子 🎬).
For each card: its code, the names the animation shows (the recording's args and every variable it changes), and for each
name a line of the card's own 小学生 explanation that mentions it (so the nickname matches what the page already calls it).
Writes <TIYI_IN>/vnick_N.txt and vnick_N.json; problems already written (tiyi/vnick/<id>.json) are left out.
usage: TIYI_IN=tiyi/in_vnick TIYI_NB=43 python make_vnick_batches.py"""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import HERE, page_data
IN_DIR = os.environ.get('TIYI_IN') or os.path.join(HERE, 'in_vnick')
os.makedirs(IN_DIR, exist_ok=True)
NB = int(os.environ.get('TIYI_NB', 43))
SKIP = {'_', 'self'}

def shown(tr):
    """the names an animation shows, in the order they first come up"""
    out = []
    def add(k):
        if k not in out and k not in SKIP and not k.startswith('.'): out.append(k)
    if isinstance(tr.get('args'), dict):
        for k in tr['args']: add(k)
    for st in tr.get('steps') or []:
        d = st.get('d') if isinstance(st, dict) else (st[1] if isinstance(st, list) and len(st) > 1 and isinstance(st[1], dict) else None)
        for k in d or {}: add(k)
    return out

def cards(p):
    """[(card key, label, code, names, explanation lines)]"""
    out = []
    s = next((s for s in p.get('sols', []) if s.get('tr')), None)
    if s: out.append(('sol', '原题解法（▶ 运行动画）', s['c'], shown(s['tr']), s.get('ex') or []))
    for k, lab in (('baby', '🍼 宝宝题的答案'), ('mini', '🧩 热身小题的答案')):
        m = p.get(k)
        if m and m.get('tr'): out.append((k, lab, m['code'], shown(m['tr']), m.get('ex') or []))
    for i, v in enumerate(p.get('vary') or []):
        if v.get('tr'): out.append(('v%d' % i, ['🔀 变式 1', '🔀 变式 2', '🏢 大厂面试追问'][i] + '的答案', v['code'], shown(v['tr']), v.get('ex') or []))
    ks = next((s for s in p.get('sols', []) if s.get('kx')), None)
    for j, x in enumerate((ks or {}).get('kx') or []):
        st = x.get('st') or {}
        if x.get('hx') and st.get('steps'):
            names = []
            for row in st['steps']:
                for n in (row[1] if len(row) > 1 and isinstance(row[1], dict) else {}):
                    if n not in names and n not in SKIP and not n.startswith('.'): names.append(n)
            if names: out.append(('k%d' % (j + 1), '⭐ 关键行 %d 的小代码例子' % (j + 1), x['hx'], names, []))
    return out

def mention(name, ex):
    """the words around `name` in the first explanation line that names it in back-ticks: what the page already calls it"""
    pat = re.compile(r'`[^`]*\b' + re.escape(name) + r'\b[^`]*`')
    for e in ex:
        m = e and pat.search(e)
        if m:
            e = re.sub(r'\s+', ' ', e)
            m = pat.search(e)
            a, b = max(0, m.start() - 16), min(len(e), m.end() + 14)
            return ('…' if a else '') + e[a:b] + ('…' if b < len(e) else '')
    return ''

rows = [p for p in page_data() if cards(p) and not os.path.exists(os.path.join(HERE, 'vnick', p['id'] + '.json'))]
only = os.environ.get('TIYI_ONLY')
if only: keep = set(json.load(open(only))); rows = [p for p in rows if p['id'] in keep]
size = -(-len(rows) // NB) if rows else 1
for b in range(NB):
    part = rows[b * size:(b + 1) * size]
    if not part: continue
    json.dump([p['id'] for p in part], open(os.path.join(IN_DIR, 'vnick_%d.json' % (b + 1)), 'w', encoding='utf-8'))
    out = []
    for p in part:
        out += ['=== ID: %s' % p['id'], '题目：%s（%s）' % (p['name'], p.get('cn') or '')]
        for key, lab, code, names, ex in cards(p):
            out += ['--- 卡片 %s：%s' % (key, lab)]
            has = re.compile(r'\b(' + '|'.join(re.escape(n) for n in names) + r')\b')   # only the lines that use a name
            out += ['  %2d| %s' % (i + 1, l) for i, l in enumerate(code.split('\n')) if l.strip() and has.search(l)]
            out.append('  要起小名：' + '、'.join(names))
            said = {}
            for n in names:
                m = mention(n, ex)
                if m: said.setdefault(m, []).append(n)
            for m, ns in said.items(): out.append('    讲解里（%s）：%s' % ('、'.join(ns), m))
        out.append('')
    open(os.path.join(IN_DIR, 'vnick_%d.txt' % (b + 1)), 'w', encoding='utf-8').write('\n'.join(out))
print('problems', len(rows), '| batches', -(-len(rows) // size) if rows else 0, 'of', size)
