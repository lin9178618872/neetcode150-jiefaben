"""🎬 the recordings of v136 ⬆️ 升级追问 (tiyi/up/<id>.json): each new card run on its example the way trace_vary.py does, with the
lines it changed from the solution (marks) and the ones it took out (gone). Writes tiyi/up_tr/<id>.json = [{tr, marks, gone}]
(one per entry of ups; a skipped one gets {}). `python trace_up.py [ids…]`"""
import glob, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import trace_vary as TV                                   # noqa: E402
from verify_vary import diff_lines, main_solution         # noqa: E402
from common import page_data                              # noqa: E402
data = {p['id']: p for p in page_data()}
os.makedirs(os.path.join(HERE, 'up_tr'), exist_ok=True)
done, fail = 0, []
only = set(sys.argv[1:])
for f in sorted(glob.glob(os.path.join(HERE, 'up', '*.json'))):
    pid = os.path.basename(f)[:-5]
    if only and pid not in only: continue
    s = main_solution(data[pid]); out = []
    for v in json.load(open(f, encoding='utf-8'))['ups']:
        if 'skip' in v: out.append({}); continue
        marks, gone, _, _ = diff_lines(s['c'], v['code'])
        tr, err = TV.best_trace(pid, v)
        if tr and pid in TV.LABEL_NODES: TV.label_nodes(tr)
        if tr and pid in TV.SPARSE_26: TV.sparse_26(tr)
        if tr is None or not tr['steps']: fail.append('%s 从 %s: %s' % (pid, v['from'], err or 'no steps')); tr = None
        else: done += 1
        out.append({'tr': tr, 'marks': {str(n): m for n, m in marks.items()}, 'gone': gone})
    json.dump(out, open(os.path.join(HERE, 'up_tr', pid + '.json'), 'w', encoding='utf-8'), ensure_ascii=False)
print('recorded %d | failed %d' % (done, len(fail)))
for x in fail[:20]: print('  ', x)
