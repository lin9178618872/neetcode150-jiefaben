"""👣 一步一步: records every ⭐ 用法 code example (tiyi/kuse2/<id>.json hx) with kuse_tracer.py, each in a fresh python -I, into
tiyi/kuse_tr/<id>.json = {"id", "tr": [ {steps: [[line, {name: repr}, printed]], cut} | null per key line ]}. Skips ids whose
kuse2 file is older than their kuse_tr file.  usage: python kuse_steps.py [ids…]"""
import glob, json, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
TR = os.path.join(HERE, 'kuse_tracer.py')
files = [os.path.join(HERE, 'kuse2', i + '.json') for i in sys.argv[1:]] or sorted(glob.glob(os.path.join(HERE, 'kuse2', '*.json')))
done = bad = 0
for f in files:
    pid = os.path.basename(f)[:-5]
    o = os.path.join(HERE, 'kuse_tr', pid + '.json')
    if not sys.argv[1:] and os.path.exists(o) and os.path.getmtime(o) >= os.path.getmtime(f): continue
    out = []
    for e in json.load(open(f, encoding='utf-8'))['ex']:
        try:
            r = subprocess.run([sys.executable, '-I', TR], input=e['hx'], capture_output=True, text=True, timeout=5, cwd='/tmp')
            t = json.loads(r.stdout.strip().splitlines()[-1])
            printed = ''.join(s[2] for s in t['steps']).rstrip('\n')
            if printed != e['ho'].rstrip('\n') and not t['cut']: t['mismatch'] = True; bad += 1
            out.append(t)
        except Exception as ex:
            out.append(None); bad += 1
    json.dump({'id': pid, 'tr': out}, open(o, 'w', encoding='utf-8'), ensure_ascii=False)
    done += 1
print('recorded', done, 'problems; examples not recorded or printing something else:', bad)
