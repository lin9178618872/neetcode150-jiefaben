"""After all batches: every 热身小题 has a checked 答案解析, and its idea states the example's real answer.
python audit_miniex.py   (prints problems to look at by hand)"""
import json, os, re, subprocess, sys, glob
HERE = os.path.dirname(os.path.abspath(__file__))
PY = sys.executable

def pyrepr(v):
    if v is None: return 'None'
    if v is True: return 'True'
    if v is False: return 'False'
    if isinstance(v, str): return json.dumps(v, ensure_ascii=False)
    if isinstance(v, list): return '[' + ', '.join(pyrepr(x) for x in v) + ']'
    if isinstance(v, dict): return '{' + ', '.join(json.dumps(k, ensure_ascii=False) + ': ' + pyrepr(x) for k, x in v.items()) + '}'
    return str(v)

def forms(v):
    """ways an answer may be written in Chinese prose: [0, 1] / [0,1] / True / "abc" / abc / 2.5"""
    out = {pyrepr(v), json.dumps(v, ensure_ascii=False), json.dumps(v, ensure_ascii=False, separators=(',', ':')), pyrepr(v).replace(', ', ',')}
    if isinstance(v, str): out |= {v, "'" + v + "'", '「' + v + '」', '“' + v + '”'}
    if isinstance(v, float) and v.is_integer(): out.add(str(int(v)))
    return {x for x in out if x}

# 1. every batch passes the checker
fails = []
for f in sorted(glob.glob(os.path.join(HERE, 'in', 'miniex_*.json')), key=lambda x: (len(x), x)):
    r = subprocess.run([PY, os.path.join(HERE, 'verify_miniex.py'), f], capture_output=True, text=True)
    last = r.stdout.strip().split('\n')[-1] if r.stdout.strip() else r.stderr.strip()[-200:]
    if r.returncode: fails.append('%s: %s' % (os.path.basename(f), last))
    print('%-22s %s' % (os.path.basename(f), last))
# 2. the idea says the example's answer
ids = [os.path.basename(f)[:-5] for f in glob.glob(os.path.join(HERE, 'mini', '*.json'))]
missing, noans = [], []
for pid in sorted(ids):
    fx = os.path.join(HERE, 'mini_ex', pid + '.json')
    if not os.path.exists(fx): missing.append(pid); continue
    m = json.load(open(os.path.join(HERE, 'mini', pid + '.json'), encoding='utf-8'))
    j = json.load(open(fx, encoding='utf-8'))
    idea = re.sub(r'`', '', j.get('idea', ''))
    out = m['tests'][0]['out']
    if not any(x in idea for x in forms(out)):
        noans.append('%s: 答案 %s' % (pid, pyrepr(out)[:60]))
print('\nfiles: %d / %d (missing %d)' % (len(ids) - len(missing), len(ids), len(missing)))
if missing: print('  missing:', missing[:20])
print('batches failing the checker: %d' % len(fails))
for x in fails: print('  ', x)
print('ideas that do not show the example answer as written on the page: %d (read these by hand)' % len(noans))
for x in noans[:60]: print('  ', x)
