"""Check the notes of one batch: python videos/verify_notes.py videos/note_in/batch_N.json
Each note: videos/notes/<key with ':' -> '_'>.json = {"key", "sum", "pts": [3..5], "ex"?, "tip"?}"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
batch = json.load(open(sys.argv[1], encoding='utf-8'))
CJK = re.compile(r'[一-鿿]')
ok, errs = 0, []
for it in batch:
    key = it['key']
    f = os.path.join(HERE, 'notes', key.replace(':', '_') + '.json')
    bad = []
    try:
        j = json.load(open(f, encoding='utf-8'))
    except FileNotFoundError:
        errs.append('✗ %s: 缺少 %s' % (key, os.path.relpath(f, os.path.dirname(HERE)))); continue
    except Exception as e:
        errs.append('✗ %s: JSON 读不出来 %s' % (key, e)); continue
    if j.get('key') != key: bad.append('key 应该是 %s' % key)
    s = j.get('sum', '')
    if not isinstance(s, str) or not (8 <= len(s) <= 70): bad.append('sum 要 8–70 字（现在 %d）' % len(s or ''))
    pts = j.get('pts')
    if not isinstance(pts, list) or not (3 <= len(pts) <= 5): bad.append('pts 要 3–5 条')
    else:
        for i, x in enumerate(pts):
            if not isinstance(x, str) or not (6 <= len(x) <= 80): bad.append('pts[%d] 要 6–80 字（现在 %d）' % (i, len(x or '')))
    for fld, mx in (('ex', 100), ('tip', 70)):
        if fld in j and j[fld] and (not isinstance(j[fld], str) or len(j[fld]) > mx): bad.append('%s 最多 %d 字' % (fld, mx))
    extra = set(j) - {'key', 'sum', 'pts', 'ex', 'tip'}
    if extra: bad.append('多了字段 %s' % sorted(extra))
    text = ' '.join([s] + (pts or []) + [j.get('ex') or '', j.get('tip') or ''])
    if '\n' in text: bad.append('不要换行')
    if len(CJK.findall(text)) < 30: bad.append('要用中文写')
    if it.get('kind') == 'neetcode' and '英文' not in text: bad.append('NeetCode 的视频要在 tip 里提醒是英文')
    if bad: errs.append('✗ %s: %s' % (key, '；'.join(bad)))
    else: ok += 1
for e in errs: print(e)
print('通过 %d / %d' % (ok, len(batch)))
