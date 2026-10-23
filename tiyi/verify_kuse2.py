"""Checks tiyi/kuse2/<id>.json: one {hx, ho, wx} per ★ line; RUNS every hx (fresh python -I, 2 s) and compares its output with ho.
usage: python verify_kuse2.py <batch.json>   (or ids)  → one line per problem with problems, then 「通过 N / N」"""
import json, os, re, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import HERE, page_data
args = sys.argv[1:]
ids = json.load(open(args[0], encoding='utf-8')) if len(args) == 1 and args[0].endswith('.json') else args
D = {p['id']: p for p in page_data()}
def key_sol(p): return next((s for s in p.get('sols', []) if s.get('key')), None)
def run(code):
    try:
        r = subprocess.run([sys.executable, '-I', '-c', code], capture_output=True, text=True, timeout=2, cwd='/tmp')
        return r.stdout.rstrip('\n'), (r.stderr.strip().splitlines() or [''])[-1]
    except subprocess.TimeoutExpired: return None, '超时（要 2 秒内跑完）'
ok = 0
for pid in ids:
    bad, f, p = [], os.path.join(HERE, 'kuse2', pid + '.json'), D.get(pid)
    s = p and key_sol(p)
    if not s: bad.append('网站上没有这道题，或它没有关键行')
    elif not os.path.exists(f): bad.append('还没有 tiyi/kuse2/%s.json' % pid)
    else:
        try: j = json.load(open(f, encoding='utf-8'))
        except Exception as e: j = None; bad.append('JSON 读不了：%s' % e)
        if j is not None:
            if j.get('id') != pid: bad.append('"id" 应该是 %s' % pid)
            ex = j.get('ex') or []
            if len(ex) != len(s['key']): bad.append('"ex" 应该有 %d 条（现在 %d）' % (len(s['key']), len(ex)))
            for i, e in enumerate(ex[:len(s['key'])]):
                w = 'ex[%d]' % i
                if not isinstance(e, dict): bad.append(w + ' 要是 {"hx", "ho", "wx"}'); continue
                hx, ho, wx = e.get('hx') or '', e.get('ho'), e.get('wx') or ''
                if not hx.strip(): bad.append(w + '.hx 空的'); continue
                if len(hx.split('\n')) > 16 or len(hx) > 520: bad.append(w + '.hx 太长（最多 16 行、520 字符；v110 起一行式改成了普通循环）')
                if re.search(r'\bdef |\bclass |\breturn\b|\bself\b|#', hx): bad.append(w + '.hx 不要 def / class / return / self / 注释')
                if re.search(r'^\s*import |input\(|random', hx, re.M): bad.append(w + '.hx 不要 import（from … import 可以）、input、random')
                if 'print(' not in hx: bad.append(w + '.hx 要用 print 打印结果')
                if not isinstance(ho, str) or not ho.strip() or len(ho) > 120: bad.append(w + '.ho 要有，最多 120 个字符')
                else:
                    got, err = run(hx)
                    if got is None or err and got == '': bad.append('%s.hx 跑不起来：%s' % (w, err))
                    elif got != ho.rstrip('\n'): bad.append('%s.ho 和运行结果不一样：运行打印的是 %r' % (w, got[:120]))
                if not wx.startswith('比如：'): bad.append(w + '.wx 要以「比如：」开头')
                if not 25 <= len(wx) <= 150: bad.append('%s.wx 长度要 25～150（现在 %d）' % (w, len(wx)))
                if '\n' in wx or re.search(r'第\s*\d+\s*行', wx): bad.append(w + '.wx 不要换行、不要写「第 N 行」')
            hxs = [e.get('hx') for e in ex if isinstance(e, dict)]
            if len(hxs) != len(set(hxs)): bad.append('几行的 hx 一模一样，要各不相同')
    if bad: print('✗ %s：%s' % (pid, '；'.join(bad[:6])))
    else: ok += 1
print('通过 %d / %d' % (ok, len(ids)))
