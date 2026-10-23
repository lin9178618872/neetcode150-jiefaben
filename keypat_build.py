"""keypat/patterns_def.txt + keypat/rows.json -> keypat/patterns.json + keypat/assign.json, with checks."""
import json, sys, collections

rows = {r['i']: r for r in json.load(open('keypat/rows.json', encoding='utf-8'))}
pats, assign, errs = {}, {}, []
for ln in open('keypat/patterns_def.txt', encoding='utf-8'):
    ln = ln.strip()
    if not ln or ln.startswith('#'):
        continue
    pid, name, desc, members = [x.strip() for x in ln.split('|')]
    if pid in pats:
        errs.append('重复的 id ' + pid)
    if len(name) > 24 or len(desc) > 50 or '"' in name + desc:
        errs.append('%s: 名字 %d 字 / 说明 %d 字（或含双引号）' % (pid, len(name), len(desc)))
    pats[pid] = {'name': name, 'desc': desc}
    probs = set()
    for m in members.split():
        r = rows.get(int(m))
        if not r:
            errs.append('%s: 编号 %s 不存在' % (pid, m)); continue
        k = '%s#%d' % (r['pid'], r['l'])
        if k in assign:
            errs.append('%s: 编号 %s 已经属于 %s' % (pid, m, assign[k]))
        assign[k] = pid
        probs.add(r['pid'])
    if len(probs) < 2:
        errs.append('%s: 只出现在 %d 道题里' % (pid, len(probs)))
for e in errs:
    print('✗', e)
json.dump(pats, open('keypat/patterns.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
json.dump(assign, open('keypat/assign.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
lines_with = len(assign)
probs_with = len({k.split('#')[0] for k in assign})
print('套路 %d 个；归类的关键行 %d / %d；涉及 %d 题；错误 %d' % (len(pats), lines_with, len(rows), probs_with, len(errs)))
if '--review' in sys.argv:
    by = collections.defaultdict(list)
    for r in rows.values():
        k = '%s#%d' % (r['pid'], r['l'])
        if k in assign:
            by[assign[k]].append(r)
    for pid in pats:
        print('\n##', pid, pats[pid]['name'])
        for r in by[pid]:
            print('  %4s %-24s %s' % (r['n'], r['name'][:24], r['code'][:70]))
sys.exit(1 if errs else 0)
