"""Pick the 405 free extension problems and fetch each one's details from leetcode.cn (for the helpers to read)."""
import json, re, time, subprocess, html, os, collections

allp = json.load(open('ext3/lc_all.json', encoding='utf-8'))['stat_status_pairs']
info = {x['stat']['question__title_slug']: x for x in allp}
h = open('neetcode150.html', encoding='utf-8').read()
d = json.loads(re.search(r'<script type="application/json" id="nc-data">(.*?)</script>', h, re.S).group(1).replace('<\\/', '</'))
slug = lambda p: (re.search(r'problems/([^/]+)', p.get('lc') or '') or [None, ''])[1]
have = {slug(p) for p in d}
picked = collections.OrderedDict()
for p in d:
    for pos, x in enumerate((p.get('ext') or [])[:10]):
        s = x['s']
        if s in have or s not in info or info[s]['paid_only']:
            continue
        e = picked.setdefault(s, {'slug': s, 't': x['t'], 'd': x.get('d'), 'parents': []})
        e['parents'].append({'id': p['id'], 'src': p['src'], 'cat': p['cat'], 'name': p['name'], 'cn': p.get('cn'), 'n': p.get('n'), 'pos': pos})
json.dump(list(picked.values()), open('ext3/picked.json', 'w', encoding='utf-8'), ensure_ascii=False)
print('picked', len(picked))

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
for i, s in enumerate(picked):
    out = 'ext3/q/%s.json' % s
    if os.path.exists(out):
        continue
    body = json.dumps({'query': Q, 'variables': {'s': s}})
    r = subprocess.run(['curl', '-s', '-m', '30', '-A', 'Mozilla/5.0', '-H', 'Content-Type: application/json',
                        '-H', 'Referer: https://leetcode.cn/problems/%s/' % s, 'https://leetcode.cn/graphql/', '-d', body],
                       capture_output=True, text=True)
    try:
        q = json.loads(r.stdout)['data']['question']
        py = next((c['code'] for c in (q.get('codeSnippets') or []) if c['langSlug'] == 'python3'), '')
        json.dump({'slug': s, 'n': q['questionFrontendId'], 'title': q['title'], 'cn': q.get('translatedTitle') or '',
                   'diff': q['difficulty'], 'tags': [t.get('translatedName') or t['name'] for t in q.get('topicTags') or []],
                   'examples': q.get('exampleTestcases') or '', 'meta': q.get('metaData') or '', 'py': py,
                   'text': to_text(q.get('translatedContent')) or to_text(q.get('content'))},
                  open(out, 'w', encoding='utf-8'), ensure_ascii=False)
    except Exception as e:
        fails.append('%s: %s' % (s, (r.stdout or r.stderr)[:120]))
    time.sleep(0.35)
    if i % 50 == 0:
        print(i, 'done', flush=True)
print('fetched', len(os.listdir('ext3/q')), '| failed', len(fails))
for f in fails[:10]:
    print('  ', f)
