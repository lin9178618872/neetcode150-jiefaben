"""After all batches: every problem with a 热身小题 has a 🍼 宝宝题 that passes verify_baby.py, and nothing looks copied.
python audit_baby.py   (prints problems to look at by hand)"""
import json, os, re, sys, glob, collections
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import verify_baby as V                                           # noqa: E402  (runs nothing on import)

ids = sorted(os.path.basename(f)[:-5] for f in glob.glob(os.path.join(HERE, 'mini', '*.json')))
missing, bad = [], []
for pid in ids:
    if not os.path.exists(os.path.join(HERE, 'baby', pid + '.json')): missing.append(pid); continue
    b = V.check(pid)
    if b: bad.append('%s: %s' % (pid, '；'.join(dict.fromkeys(b))[:200]))
print('babies: %d / %d (missing %d) | failing the checker: %d' % (len(ids) - len(missing), len(ids), len(missing), len(bad)))
for x in missing[:30]: print('  missing', x)
for x in bad[:30]: print('  ✗', x)
# the same answer or the same title on many problems: fine for a few (one basic move serves several problems), worth a look
babies = {pid: json.load(open(os.path.join(HERE, 'baby', pid + '.json'), encoding='utf-8')) for pid in ids if pid not in missing}
norm = lambda c: '\n'.join(l.strip() for l in c.split('\n')[1:] if l.strip())
code = collections.defaultdict(list); title = collections.defaultdict(list)
for pid, b in babies.items():
    code[norm(b['code'])].append(pid); title[b['title']].append(pid)
same_code = sorted((v for v in code.values() if len(v) > 2), key=len, reverse=True)
same_title = sorted((v for v in title.values() if len(v) > 2), key=len, reverse=True)
print('answers shared by 3+ problems: %d groups' % len(same_code))
for v in same_code[:12]: print('  %d × %s' % (len(v), ', '.join(v[:6])))
print('titles shared by 3+ problems: %d groups' % len(same_title))
for v in same_title[:12]: print('  %d × %s: %s' % (len(v), babies[v[0]]['title'], ', '.join(v[:6])))
inside = [pid for pid, b in babies.items() if re.search(r'(?m)^\s+(import|from)\s', b['code'])]
print('imports inside the function (move them to the top, like the warm-ups): %d %s' % (len(inside), inside[:20]))
lines = sorted(len([l for l in b['code'].split('\n') if l.strip()]) for b in babies.values())
if lines: print('answer lines: median %d, max %d' % (lines[len(lines) // 2], lines[-1]))
