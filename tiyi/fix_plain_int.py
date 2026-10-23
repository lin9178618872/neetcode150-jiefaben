"""drop the 「`int]`」 give lines agents added while verify_plain split dict[str, int] wrongly (fixed in make_plain_batches.params)"""
import json, glob, os
HERE = os.path.dirname(os.path.abspath(__file__)); n = 0
for f in glob.glob(os.path.join(HERE, 'plain', '*.json')):
    j = json.load(open(f, encoding='utf-8')); ch = False
    for c in j['cards'].values():
        g = [x for x in c['give'] if not str(x).startswith('`int]`')]
        if len(g) != len(c['give']): c['give'] = g; ch = True
    if ch: json.dump(j, open(f, 'w', encoding='utf-8'), ensure_ascii=False, indent=1); n += 1
print('fixed', n)
