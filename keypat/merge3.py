"""Batch 5 (2026-10-15): the 417 new ★ lines' 招式 (keypat/out3/b*.json, new ones in out3/new_*.json) → added to
keypat/assign2.json and keypat/patterns.json (backups *.before-assign3.json, made once)."""
import glob, json, os, shutil
os.chdir(os.path.dirname(os.path.abspath(__file__)))
for f in ('assign2.json', 'patterns.json'):
    b = f.replace('.json', '.before-assign3.json')
    if not os.path.exists(b): shutil.copy(f, b)
pats = json.load(open('patterns.before-assign3.json', encoding='utf-8'))
assign = json.load(open('assign2.before-assign3.json', encoding='utf-8'))
new = {}
for f in sorted(glob.glob('out3/new_*.json')): new.update(json.load(open(f, encoding='utf-8')))
a = {}
for f in sorted(glob.glob('out3/b*.json')): a.update(json.load(open(f, encoding='utf-8')))
bad = [k for k, v in a.items() if v not in pats and v not in new]
for pid in sorted({v for v in a.values() if v not in pats}): pats[pid] = {'name': new[pid]['name'], 'desc': new[pid]['desc']}
assign.update({k: v for k, v in a.items() if k not in bad})
json.dump(assign, open('assign2.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
json.dump(pats, open('patterns.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('assigned', len(a) - len(bad), '| unknown ids', bad[:5], '| patterns now', len(pats))
