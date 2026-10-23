"""Batches for the elementary-school rewrite of the line explanations.
Target = the newest Python solution of each NeetCode problem + the 代码随想录 reference solution."""
import json

data = json.load(open('data_sorted.json', encoding='utf-8'))
extra = json.load(open('newprobs.json', encoding='utf-8'))
cases = json.load(open('cases.json', encoding='utf-8'))
ext = json.load(open('ext.json', encoding='utf-8'))
items = []
for p in data:
    pys = [(i, s) for i, s in enumerate(p['sols']) if s['l'] == 'py']
    if not pys:
        continue
    i, s = max(pys, key=lambda t: (str(t[1]['d2']), str(t[1]['d'])))
    j = json.load(open('explain/%s__%d.json' % (p['id'], i), encoding='utf-8'))
    lines = s['c'].split('\n')
    old = [(j.get('lines') or {}).get(str(k + 1), '') for k in range(len(lines))]
    ex = ((cases.get(p['id']) or {}).get('c') or [''])[0].replace('\n', ', ')
    items.append({'id': p['id'], 'n': (ext.get(p['id']) or {}).get('n'), 'name': p['name'], 'cat': p['cat'],
                  'example': ex, 'idea': j.get('idea', ''), 'code': s['c'], 'old': old})
for p in extra:
    s = p['sols'][0]
    tr = s.get('tr') or {}
    ex = ', '.join('%s=%s' % (k, json.dumps(v, ensure_ascii=False)) for k, v in (tr.get('args') or {}).items())
    items.append({'id': p['id'], 'n': p.get('n'), 'name': '%s（%s）' % (p['name'], p.get('cn', '')), 'cat': p['cat'],
                  'example': ex, 'idea': s.get('idea', ''), 'code': s['c'], 'old': list(s.get('ex') or [])})

NB = 12
load = [0] * NB
batches = [[] for _ in range(NB)]
for it in sorted(items, key=lambda x: -len([l for l in x['code'].split('\n') if l.strip()])):
    b = load.index(min(load))
    batches[b].append(it)
    load[b] += len([l for l in it['code'].split('\n') if l.strip()])
for b, rows in enumerate(batches, 1):
    json.dump([{'id': r['id'], 'code': r['code'], 'old': r['old']} for r in rows],
              open('kid_in/batch_%d.json' % b, 'w', encoding='utf-8'), ensure_ascii=False)
    out = []
    for r in rows:
        out.append('=== ID: %s' % r['id'])
        out.append('LeetCode #%s · %s · 分类：%s' % (r['n'], r['name'], r['cat']))
        out.append('例子（动画用的 Example 1）：%s' % (r['example'] or '（没有，自己挑一个很小的例子）'))
        out.append('原来的整体思路：%s' % r['idea'])
        out.append('代码（行号| 代码），下面一行是原来的解释，只用来核对意思：')
        for k, ln in enumerate(r['code'].split('\n'), 1):
            out.append('%3d| %s' % (k, ln))
            if ln.strip():
                out.append('     原：%s' % ((r['old'][k - 1] if k - 1 < len(r['old']) else '') or '（无）'))
        out.append('')
    open('kid_in/batch_%d.txt' % b, 'w', encoding='utf-8').write('\n'.join(out))
print('solutions', len(items), '| lines per batch', load)
