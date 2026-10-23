"""v109: the 2403 ★ lines that had no 招式 (keypat/in2) get one: the writers' picks (keypat/out2/b*.json), merged by
keypat/out2/merge.json (+ merge_names.json for the new canonical patterns) → keypat/assign2.json {"id#line": pattern} and the new
patterns appended to keypat/patterns.json (backup patterns.before-assign2.json, made once)."""
import glob, json, os, shutil, collections
os.chdir(os.path.dirname(os.path.abspath(__file__)))
if not os.path.exists('patterns.before-assign2.json'): shutil.copy('patterns.json', 'patterns.before-assign2.json')
old = json.load(open('patterns.before-assign2.json', encoding='utf-8'))
merge = json.load(open('out2/merge.json', encoding='utf-8'))
names = json.load(open('out2/merge_names.json', encoding='utf-8'))
a = {}
for f in sorted(glob.glob('out2/b*.json')): a.update(json.load(open(f, encoding='utf-8')))
out, bad = {}, []
for k, v in a.items():
    c = v if v in old else merge.get(v)
    if c is None or (c not in old and c not in names): bad.append((k, v)); continue
    out[k] = c
pats = dict(old)
for pid in sorted({c for c in out.values() if c not in old}):
    pats[pid] = {'name': names[pid]['name'], 'desc': names[pid]['desc']}
json.dump(out, open('assign2.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
json.dump(pats, open('patterns.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
use = collections.Counter(out.values())
print('lines', len(out), 'unassigned', len(bad), bad[:5], '| patterns', len(old), '→', len(pats), '| used by 1 line only', sum(1 for v in use.values() if v == 1))
