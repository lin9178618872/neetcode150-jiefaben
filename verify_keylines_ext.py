"""usage: python3.12 verify_keylines_ext.py keyline_ext/batch_3.json
The usual key-line checks (verify_keylines.py) plus: each key line may name a trick "p" from keypat/patterns.json,
and the text stays in plain words (no 哈希 / 复杂度 / O(…))."""
import json, os, sys, io, contextlib
import verify_keylines

pats = json.load(open('keypat/patterns.json', encoding='utf-8'))
rows = json.load(open(sys.argv[1], encoding='utf-8'))
buf = io.StringIO()
with contextlib.redirect_stdout(buf):
    verify_keylines.main() if False else None
sys.argv = [sys.argv[0], sys.argv[1]]
with contextlib.redirect_stdout(buf):
    base_rc = verify_keylines.main()
base_fail = {l.split(':')[0].replace('  失败 ', '').strip(): l.strip() for l in buf.getvalue().splitlines() if l.strip().startswith('失败')}
ok = 0
for r in rows:
    pid = r['id']
    errs = [base_fail[pid]] if pid in base_fail else []
    f = 'keylines/%s.json' % pid
    if os.path.exists(f) and not errs:
        try:
            k = json.load(open(f, encoding='utf-8'))
            text = k.get('summary', '') + ''.join(str(x.get('why', '')) for x in k.get('key', []))
            for w in ('哈希', '复杂度', 'O('):
                if w in text:
                    errs.append('用了「%s」，换成大白话' % w)
            for x in k.get('key', []):
                if 'p' in x and x['p'] not in pats:
                    errs.append('第 %s 行的 p=%r 不在 keypat/patterns.json 里（没有合适的就不写 p）' % (x.get('l'), x['p']))
        except Exception as e:
            errs.append('JSON 有问题 %s' % e)
    elif not os.path.exists(f):
        errs = errs or ['缺文件 %s' % f]
    if errs:
        print('✗ %s: %s' % (pid, '；'.join(errs)))
    else:
        ok += 1
print('通过 %d / %d' % (ok, len(rows)))
sys.exit(0 if ok == len(rows) else 1)
