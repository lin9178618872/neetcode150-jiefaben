"""verify_ol.py <name>: orig_logic/<name>.json gives every id of in_ol/<name>.json one known logic type"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
TAGS = {'hash', 'twoptr', 'window', 'prefix', 'stack', 'bsearch', 'linked', 'tree', 'graph', 'graph2', 'heap', 'back', 'trie', 'dp', 'greedy', 'sort', 'math', 'bit'}
name = sys.argv[1]
ids = json.load(open(os.path.join(HERE, 'in_ol', name + '.json')))
f = os.path.join(HERE, 'orig_logic', name + '.json')
got = json.load(open(f, encoding='utf-8')) if os.path.exists(f) else {}
bad = [i for i in ids if got.get(i) not in TAGS]
for i in bad[:20]: print('bad:', i, got.get(i))
extra = set(got) - set(ids)
if extra: print('ids not in this batch:', sorted(extra)[:5])
print('通过 %d / %d' % (len(ids) - len(bad), len(ids)))
