"""Fetch the leetcode.cn statement of every NeetCode 150 / 代码随想录 problem (the 接着刷 ones are already in ext3/q)."""
import json, re, time, subprocess, html, os

h = open('neetcode150.html', encoding='utf-8').read()
d = json.loads(re.search(r'<script type="application/json" id="nc-data">(.*?)</script>', h, re.S).group(1).replace('<\\/', '</'))
slug = lambda p: p.get('slug') or re.search(r'problems/([^/]+)', p['lc']).group(1)
todo = [slug(p) for p in d if p['src'] != 'ext' and not os.path.exists('tiyi/q/%s.json' % slug(p))]
print('to fetch', len(todo), flush=True)

Q = 'query q($s:String!){question(titleSlug:$s){questionFrontendId title translatedTitle difficulty isPaidOnly topicTags{name translatedName} exampleTestcases metaData codeSnippets{langSlug code} translatedContent content}}'

def to_text(s):
    if not s:
        return ''
    s = re.sub(r'<sup>(.*?)</sup>', r'^\1', s)
    s = re.sub(r'<img[^>]*>', '[图]', s)
    s = re.sub(r'<li>', '• ', s)
    s = re.sub(r'</(p|li|pre|div|ul|ol|h\d)>|<br\s*/?>', '\n', s)
    s = re.sub(r'<[^>]+>', '', s)
    s = html.unescape(s).replace('\xa0', ' ')
    return re.sub(r'\n{3,}', '\n\n', s).strip()

fails = []
for i, s in enumerate(todo):
    body = json.dumps({'query': Q, 'variables': {'s': s}})
    r = subprocess.run(['curl', '-s', '-m', '30', '-A', 'Mozilla/5.0', '-H', 'Content-Type: application/json',
                        '-H', 'Referer: https://leetcode.cn/problems/%s/' % s, 'https://leetcode.cn/graphql/', '-d', body],
                       capture_output=True, text=True)
    try:
        q = json.loads(r.stdout)['data']['question']
        py = next((c['code'] for c in (q.get('codeSnippets') or []) if c['langSlug'] == 'python3'), '')
        json.dump({'slug': s, 'n': q['questionFrontendId'], 'title': q['title'], 'cn': q.get('translatedTitle') or '',
                   'diff': q['difficulty'], 'paid': bool(q.get('isPaidOnly')),
                   'tags': [t.get('translatedName') or t['name'] for t in q.get('topicTags') or []],
                   'examples': q.get('exampleTestcases') or '', 'meta': q.get('metaData') or '', 'py': py,
                   'text': to_text(q.get('translatedContent')) or to_text(q.get('content'))},
                  open('tiyi/q/%s.json' % s, 'w', encoding='utf-8'), ensure_ascii=False)
    except Exception as e:
        fails.append('%s: %s' % (s, (r.stdout or r.stderr)[:120]))
    time.sleep(0.35)
    if i % 50 == 0:
        print(i, 'done', flush=True)
print('fetched', len(os.listdir('tiyi/q')), '| failed', len(fails))
for f in fails[:20]:
    print('  ', f)
