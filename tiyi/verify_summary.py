"""Check the 解题总结 of one batch: python verify_summary.py tiyi/in/sum_N.json"""
import json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
CJK = re.compile(r'[一-鿿]')
KEYS = {'id', 'sum', 'steps', 'tricks', 'cx', 'traps', 'rhyme'}
norm = lambda s: re.sub(r'\s+', '', s).replace('（', '(').replace('）', ')').replace('×', '*').replace('·', '*').lower()
def big_o(s):
    out, i = [], 0
    while True:
        i = s.find('O(', i)
        if i < 0: return out
        d, j = 0, i + 1
        while j < len(s):
            d += {'(': 1, ')': -1}.get(s[j], 0)
            if d == 0: break
            j += 1
        out.append(norm(s[i:j + 1])); i = j + 1

def L(name, s, lo, hi, bad):
    if not isinstance(s, str) or not (lo <= len(s) <= hi) or '\n' in s:
        bad.append('%s 要 %d–%d 字、不换行（现在 %s）' % (name, lo, hi, len(s) if isinstance(s, str) else '不是字符串'))

batch = json.load(open(sys.argv[1], encoding='utf-8'))
ok = 0
for b in batch:
    pid = b['id']
    f = os.path.join(HERE, 'summary', pid + '.json')
    bad = []
    try:
        j = json.load(open(f, encoding='utf-8'))
    except FileNotFoundError:
        print('✗ %s: 缺少 tiyi/summary/%s.json' % (pid, pid)); continue
    except Exception as e:
        print('✗ %s: JSON 读不出来 %s' % (pid, e)); continue
    if not isinstance(j, dict) or set(j) != KEYS: bad.append('字段要正好是 %s' % sorted(KEYS))
    if j.get('id') != pid: bad.append('id 应该是 %s' % pid)
    L('sum', j.get('sum'), 20, 100, bad)
    L('cx', j.get('cx'), 10, 100, bad)
    L('rhyme', j.get('rhyme'), 4, 20, bad)
    for fld, lo, hi, a, z in (('steps', 3, 6, 6, 70), ('tricks', 1, 3, 4, 60), ('traps', 0, 3, 6, 70)):
        v = j.get(fld)
        if not isinstance(v, list) or not (lo <= len(v) <= hi): bad.append('%s 要 %d–%d 条' % (fld, lo, hi)); continue
        for i, x in enumerate(v): L('%s[%d]' % (fld, i), x, a, z, bad)
    if isinstance(j.get('tricks'), list) and not all(isinstance(x, str) and re.search(r'[：:]', x) for x in j['tricks']):
        bad.append('tricks 每条写成「名字：大白话」')
    text = ' '.join([str(j.get('sum', '')), str(j.get('cx', '')), str(j.get('rhyme', ''))] + [str(x) for k in ('steps', 'tricks', 'traps') for x in (j.get(k) or [])])
    if len(CJK.findall(text)) < 60: bad.append('要用中文写（现在中文太少）')
    code = b['code']
    names = sorted({m for m in re.findall(r'`([^`]+)`', text) if m.strip() and m not in code})
    if names: bad.append('反引号里的 %s 在这份代码里找不到（变量名要用代码里的）' % names[:4])
    if b['cx']:
        want, got = big_o(b['cx']), big_o(str(j.get('cx', '')))
        miss = [w for w in want if w not in got]
        if miss: bad.append('cx 要照抄页面上标的复杂度：%s' % b['cx'])
    elif 'O(' not in str(j.get('cx', '')): bad.append('cx 里要写出 O(…)')
    if bad: print('✗ %s: %s' % (pid, '；'.join(dict.fromkeys(bad))))
    else: ok += 1
print('通过 %d / %d' % (ok, len(batch)))
sys.exit(0 if ok == len(batch) else 1)
