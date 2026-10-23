"""usage: python3.12 review_kid.py <id> [<id> ...]   — code next to its new explanation."""
import json, sys, glob
items = {}
for f in glob.glob('kid_in/batch_*.json'):
    for it in json.load(open(f, encoding='utf-8')):
        items[it['id']] = it
for pid in sys.argv[1:]:
    it = items[pid]
    j = json.load(open('explain_kid/%s.json' % pid, encoding='utf-8'))
    print('\n#####', pid, '\nIDEA:', j['idea'])
    for k, ln in enumerate(it['code'].split('\n'), 1):
        if ln.strip():
            print('%3d| %s\n     → %s' % (k, ln.strip()[:70], j['lines'].get(str(k), '（缺）')))
