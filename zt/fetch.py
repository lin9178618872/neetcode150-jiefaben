"""Each picked problem's details from leetcode.cn (as ext3_fetch.py did for 接着刷): Chinese statement, examples, metaData
(function name, parameters and types), the Python 3 starting code, tags → zt/q/<slug>.json {slug, n, title, cn, diff,
tags, examples, meta, py, text}. Already fetched ones are skipped; gentle (0.4 s apart, retries)."""
import json, re, time, subprocess, html, os
HERE = os.path.dirname(os.path.abspath(__file__))
picked = json.load(open(os.path.join(HERE, 'picked.json'), encoding='utf-8'))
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
for i, x in enumerate(picked):
    s = x['slug']
    out = os.path.join(HERE, 'q', s + '.json')
    if os.path.exists(out):
        continue
    body = json.dumps({'query': Q, 'variables': {'s': s}})
    for k in range(4):
        r = subprocess.run(['curl', '-s', '-m', '30', '-A', 'Mozilla/5.0', '-H', 'Content-Type: application/json',
                            '-H', 'Referer: https://leetcode.cn/problems/%s/' % s, 'https://leetcode.cn/graphql/', '-d', body],
                           capture_output=True, text=True)
        try:
            q = json.loads(r.stdout)['data']['question']
            py = next((c['code'] for c in (q.get('codeSnippets') or []) if c['langSlug'] == 'python3'), '')
            json.dump({'slug': s, 'n': q['questionFrontendId'], 'title': q['title'], 'cn': q.get('translatedTitle') or '',
                       'diff': q['difficulty'], 'paid': q.get('isPaidOnly'), 'tags': [t.get('translatedName') or t['name'] for t in q.get('topicTags') or []],
                       'tags_en': [t['name'] for t in q.get('topicTags') or []],
                       'examples': q.get('exampleTestcases') or '', 'meta': q.get('metaData') or '', 'py': py,
                       'text': to_text(q.get('translatedContent')) or to_text(q.get('content'))},
                      open(out, 'w', encoding='utf-8'), ensure_ascii=False)
            break
        except Exception as e:
            time.sleep(2 * (k + 1))
    else:
        fails.append('%s: %s' % (s, (r.stdout or r.stderr)[:120]))
    time.sleep(0.4)
    if i % 50 == 0:
        print(i, 'done', flush=True)
print('fetched', len(os.listdir(os.path.join(HERE, 'q'))), '| failed', len(fails))
for f in fails[:20]:
    print('  ', f)
