"""The statements again with the conversion that keeps a bare '<' (tiyi/refetch.py's to_text; zt/fetch.py had the old one):
rewrites `text` in zt/q/<slug>.json and writes tiyi/q_fix/<slug>.json (what the tiyi batch makers read). 3 at a time."""
import json, os, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'tiyi'))
import importlib.util
spec = importlib.util.spec_from_file_location('rf', os.path.join(HERE, '..', 'tiyi', 'refetch.py'))
src = open(spec.origin, encoding='utf-8').read()
to_text_src = src[src.index('def to_text'):src.index("Q = '")]
ns = {}
exec('import re, html\n' + to_text_src, ns)
to_text = ns['to_text']
Q = 'query q($s:String!){question(titleSlug:$s){translatedContent content}}'
picked = json.load(open(os.path.join(HERE, 'picked.json'), encoding='utf-8'))


def one(s):
    out = os.path.join(HERE, '..', 'tiyi', 'q_fix', s + '.json')
    if os.path.exists(out):
        return 'skip'
    for k in range(4):
        r = subprocess.run(['curl', '-s', '-m', '30', '-A', 'Mozilla/5.0', '-H', 'Content-Type: application/json',
                            '-H', 'Referer: https://leetcode.cn/problems/%s/' % s, 'https://leetcode.cn/graphql/',
                            '-d', json.dumps({'query': Q, 'variables': {'s': s}})], capture_output=True, text=True)
        try:
            q = json.loads(r.stdout)['data']['question']
            text = to_text(q.get('translatedContent')) or to_text(q.get('content'))
            f = os.path.join(HERE, 'q', s + '.json')
            d = json.load(open(f, encoding='utf-8'))
            changed = d['text'] != text
            d['text'] = text
            json.dump(d, open(f, 'w', encoding='utf-8'), ensure_ascii=False)
            json.dump({'slug': s, 'text': text}, open(out, 'w', encoding='utf-8'), ensure_ascii=False)
            time.sleep(0.3)
            return 'changed' if changed else 'same'
        except Exception:
            time.sleep(2 * (k + 1))
    return 'fail'


with ThreadPoolExecutor(3) as ex:
    res = list(ex.map(one, [x['slug'] for x in picked]))
import collections
print(collections.Counter(res))
