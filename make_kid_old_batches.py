"""Batches for rewriting the OLDER Python versions of each NeetCode problem in the 小学生 style.
Output files: explain_kid/<problem id>__<solution index>.json (index = position in data_sorted.json sols)."""
import json
data = json.load(open('data_sorted.json', encoding='utf-8'))
cases = json.load(open('cases.json', encoding='utf-8'))
ext = json.load(open('ext.json', encoding='utf-8'))
items = []
for p in data:
    pys = [(i, s) for i, s in enumerate(p['sols']) if s['l'] == 'py']
    if len(pys) < 2:
        continue
    newest = max(pys, key=lambda t: (str(t[1]['d2']), str(t[1]['d'])))[0]
    kid_main = json.load(open('explain_kid/%s.json' % p['id'], encoding='utf-8'))
    for i, s in pys:
        if i == newest:
            continue
        j = json.load(open('explain/%s__%d.json' % (p['id'], i), encoding='utf-8'))
        lines = s['c'].split('\n')
        items.append({'id': '%s__%d' % (p['id'], i), 'pid': p['id'], 'n': (ext.get(p['id']) or {}).get('n'), 'name': p['name'],
                      'cat': p['cat'], 'date': s['d2'], 'example': ((cases.get(p['id']) or {}).get('c') or [''])[0].replace('\n', ', '),
                      'idea': j.get('idea', ''), 'main_idea': kid_main['idea'], 'code': s['c'],
                      'old': [(j.get('lines') or {}).get(str(k + 1), '') for k in range(len(lines))]})
NB = 16
load = [0] * NB; batches = [[] for _ in range(NB)]
for it in sorted(items, key=lambda x: -len([l for l in x['code'].split('\n') if l.strip()])):
    b = load.index(min(load)); batches[b].append(it); load[b] += len([l for l in it['code'].split('\n') if l.strip()])
for b, rows in enumerate(batches, 1):
    json.dump([{'id': r['id'], 'code': r['code'], 'old': r['old']} for r in rows], open('kid_old_in/batch_%d.json' % b, 'w', encoding='utf-8'), ensure_ascii=False)
    out = []
    for r in rows:
        out += ['=== ID: %s' % r['id'], 'LeetCode #%s · %s · 分类：%s · 这是你 %s 提交的旧版本' % (r['n'], r['name'], r['cat'], r['date']),
                '例子（动画用的 Example 1）：%s' % (r['example'] or '（没有，自己挑一个很小的例子）'),
                '同一题最新版的小学生版整体思路（只作参考，这一版的做法可能不一样）：%s' % r['main_idea'],
                '这一版原来的整体思路：%s' % r['idea'], '代码（行号| 代码），下面一行是原来的解释，只用来核对意思：']
        for k, ln in enumerate(r['code'].split('\n'), 1):
            out.append('%3d| %s' % (k, ln))
            if ln.strip():
                out.append('     原：%s' % ((r['old'][k - 1] if k - 1 < len(r['old']) else '') or '（无）'))
        out.append('')
    open('kid_old_in/batch_%d.txt' % b, 'w', encoding='utf-8').write('\n'.join(out))
print('old versions:', len(items), 'in', len({i['pid'] for i in items}), 'problems | lines per batch', load, '| total', sum(load))
