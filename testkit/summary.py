"""one short line per test from a run_all.sh output file: python testkit/summary.py /tmp/claude-501/shots/run_all_X.txt"""
import json, re, sys
KEEP = ('errs', 'done', 'pages', 'withBaby', 'withVary', 'wrongCount', 'jumpsCount', 'overCount', 'over', 'innerScroll', 'badCount', 'bad',
        'retDiffCount', 'noBtn', 'animJumpCount', 'animInnerCount', 'taJumpCount', 'taOverCount', 'playJumpCount', 'playInnerCount', 'playInner', 'heights')
for line in open(sys.argv[1], encoding='utf-8'):
    m = re.match(r'\[(\w+) (\d+)s\] (.*)', line.strip())
    if not m: print(line.strip()[:200]); continue
    try: j = json.loads(m.group(3))
    except Exception: print(m.group(1), m.group(3)[:200]); continue
    print(m.group(1), m.group(2) + 's', json.dumps({k: v for k, v in j.items() if k in KEEP}, ensure_ascii=False)[:400])
