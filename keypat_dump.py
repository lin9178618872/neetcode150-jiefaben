"""Dump every key line (code + reason) with a short numeric id, sorted by a rough code 'shape' so look-alikes sit together."""
import json, re, io, tokenize, keyword, builtins

h = open('neetcode150.html', encoding='utf-8').read()
data = json.loads(re.search(r'<script type="application/json" id="nc-data">(.*?)</script>', h, re.S).group(1).replace('<\\/', '</'))
BUILTIN = set(dir(builtins)) | {'heapq', 'heappush', 'heappop', 'heapify', 'append', 'pop', 'popleft', 'appendleft', 'add', 'remove',
                                'get', 'sort', 'sorted', 'Counter', 'defaultdict', 'deque', 'self', 'next', 'left', 'right', 'val', 'children'}


def shape(code):
    out = []
    try:
        for t in tokenize.generate_tokens(io.StringIO(code.strip() + '\n').readline):
            if t.type == tokenize.NAME:
                out.append(t.string if keyword.iskeyword(t.string) or t.string in BUILTIN else 'x')
            elif t.type == tokenize.NUMBER:
                out.append(t.string if t.string in ('0', '1', '2') else 'N')
            elif t.type == tokenize.STRING:
                out.append('S')
            elif t.type == tokenize.OP:
                out.append(t.string)
    except Exception:
        return code.strip()
    return ' '.join(out)


rows = []
for p in data:
    s = next((x for x in p['sols'] if x.get('key')), None)
    if not s:
        continue
    lines = s['c'].split('\n')
    for rank, k in enumerate(s['key']):
        code = lines[k['l'] - 1].strip()
        rows.append({'pid': p['id'], 'src': p['src'], 'n': p.get('n'), 'name': p['name'], 'cat': p['cat'],
                     'l': k['l'], 'rank': rank, 'code': code, 'why': k['why'], 'shape': shape(code)})
rows.sort(key=lambda r: (r['shape'], r['code']))
for i, r in enumerate(rows, 1):
    r['i'] = i
json.dump(rows, open('keypat/rows.json', 'w', encoding='utf-8'), ensure_ascii=False)
with open('keypat/rows.txt', 'w', encoding='utf-8') as f:
    for r in rows:
        f.write('%d\t%s\t%s#%s\t%s\t%s\n' % (r['i'], r['cat'][:14], r['n'], r['name'][:22], r['code'][:90], r['why'][:26]))
print(len(rows), 'key lines')
