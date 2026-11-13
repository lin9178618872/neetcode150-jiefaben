"""verify_bl.py <name>: bb2_logic/<name>.json has every id of in_bl/<name>.json, a known tag and a short plain sentence"""
import json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
TAGS = {'count', 'loop', 'dict', 'best', 'table', 'stack', 'heap', 'split', 'back', 'case', 'ptr', 'rec', 'find'}
name = sys.argv[1]
ids = json.load(open(os.path.join(HERE, 'in_bl', name + '.json')))
f = os.path.join(HERE, 'bb2_logic', name + '.json')
got = json.load(open(f, encoding='utf-8')) if os.path.exists(f) else {}
bad = []
for i in ids:
    v = got.get(i)
    if not (isinstance(v, list) and len(v) == 2): bad.append(i + ': missing or not [tag, how]'); continue
    tag, how = v
    if tag not in TAGS: bad.append(i + ': unknown tag ' + str(tag))
    if not isinstance(how, str) or not (12 <= len(how) <= 95): bad.append(i + ': how length %d (12–95)' % len(how or ''))
    elif how.count('`') % 2: bad.append(i + ': unbalanced backticks')
    elif not re.search(r'[一-鿿]', how): bad.append(i + ': no Chinese')
    elif not how.endswith('。'): bad.append(i + ': should end with 。')
extra = set(got) - set(ids)
if extra: bad.append('ids not in this batch: ' + ', '.join(sorted(extra)[:5]))
for b in bad[:30]: print(b)
print('通过 %d / %d' % (len(ids) - len({b.split(':')[0] for b in bad if ':' in b}), len(ids)))
