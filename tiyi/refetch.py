"""Re-fetch every leetcode.cn statement with a text conversion that keeps bare '<' (e.g. `1 <= n`), which the first one ate."""
import json, re, time, subprocess, html, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import page_data, slug

def to_text(s):
    if not s:
        return ''
    s = re.sub(r'<(?![a-zA-Z/!])', '&lt;', s)          # a bare '<' is text, not a tag
    s = re.sub(r'<sup>(.*?)</sup>', r'^\1', s)
    s = re.sub(r'<img[^>]*>', '[图]', s)
    s = re.sub(r'<li>', '• ', s)
    s = re.sub(r'</(p|li|pre|div|ul|ol|h\d)>|<br\s*/?>', '\n', s)
    s = re.sub(r'<[^>]+>', '', s)
    s = html.unescape(s).replace('\xa0', ' ')
    return re.sub(r'\n{3,}', '\n\n', s).strip()

Q = 'query q($s:String!){question(titleSlug:$s){translatedContent content isPaidOnly}}'
fails = 0
for i, p in enumerate(page_data()):
    s = slug(p)
    out = 'tiyi/q_fix/%s.json' % s
    if os.path.exists(out):
        continue
    r = subprocess.run(['curl', '-s', '-m', '30', '-A', 'Mozilla/5.0', '-H', 'Content-Type: application/json',
                        '-H', 'Referer: https://leetcode.cn/problems/%s/' % s, 'https://leetcode.cn/graphql/',
                        '-d', json.dumps({'query': Q, 'variables': {'s': s}})], capture_output=True, text=True)
    try:
        q = json.loads(r.stdout)['data']['question']
        json.dump({'slug': s, 'text': to_text(q.get('translatedContent')) or to_text(q.get('content'))}, open(out, 'w', encoding='utf-8'), ensure_ascii=False)
    except Exception:
        fails += 1
    time.sleep(0.3)
    if i % 100 == 0:
        print(i, flush=True)
print('done', len(os.listdir('tiyi/q_fix')), 'failed', fails)
