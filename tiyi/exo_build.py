"""📚 原题的例子 for the page: every problem's official examples (示例 N, parsed from its statement) with the explanation written
for each (tiyi/exwhyo/<id>.json, checked by verify_exwhyo.py) → tiyi/exo.json {id: [[label, input, output, why or null], …]}.
build.sh runs it before build.rb, which attaches it as p["exo"]."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import HERE, page_data, statement, official_examples

out, n_ex, n_why = {}, 0, 0
for p in page_data():
    exs = official_examples(statement(p)[1], p['id'])
    if not exs: continue
    f = os.path.join(HERE, 'exwhyo', p['id'] + '.json')
    whys = json.load(open(f, encoding='utf-8')).get('ex') if os.path.exists(f) else None
    if not isinstance(whys, list) or len(whys) != len(exs): whys = [None] * len(exs)
    out[p['id']] = [[lab, i, o, w] for (lab, i, o), w in zip(exs, whys)]
    n_ex += len(exs); n_why += sum(1 for w in whys if w)
json.dump(out, open(os.path.join(HERE, 'exo.json'), 'w', encoding='utf-8'), ensure_ascii=False)
print('原题的例子: %d problems, %d examples, %d explained' % (len(out), n_ex, n_why))
