"""The 7 NeetCode problems that are paid-only on LeetCode: take the statement from NeetCode's own free version (neetcode.io)."""
import json, re, subprocess, os, time
IDS = {'string-encode-and-decode': 'encode-and-decode-strings', 'islands-and-treasure': 'walls-and-gates',
       'valid-tree': 'graph-valid-tree', 'count-connected-components': 'number-of-connected-components-in-an-undirected-graph',
       'foreign-dictionary': 'alien-dictionary', 'meeting-schedule': 'meeting-rooms', 'meeting-schedule-ii': 'meeting-rooms-ii'}
for pid, s in IDS.items():
    r = subprocess.run(['curl', '-s', '-m', '30', '-A', 'Mozilla/5.0', 'https://neetcode.io/problems/%s/question' % pid], capture_output=True, text=True)
    h = r.stdout
    m = re.search(r'<script id="ng-state" type="application/json">(.*?)</script>', h, re.S)
    st = json.loads(m.group(1))
    prob = st.get('problem-' + pid) or next(v for k, v in st.items() if isinstance(v, dict) and v.get('id') == pid)
    f = 'tiyi/q/%s.json' % s
    q = json.load(open(f, encoding='utf-8'))
    q['text'] = prob['description'].strip()
    q['text_from'] = 'neetcode.io/problems/%s（NeetCode 的免费版本，英文）' % pid
    json.dump(q, open(f, 'w', encoding='utf-8'), ensure_ascii=False)
    print(pid, len(q['text']), q['text'][:90].replace('\n', ' '))
    time.sleep(0.5)
