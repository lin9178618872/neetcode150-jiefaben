"""Audit all 🔍 热身小题 → 原题 comparisons: every file passes verify_m2s, plus counts, and rows worth a second look:
a changed row whose two sides share no word at all, a new line that looks like a 热身小题 line that was taken out.
python audit_m2s.py [--show]"""
import difflib, glob, json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from verify_m2s import check, kind, sol_of                             # noqa: E402

TOK = re.compile(r'\w+|[^\w\s]')
def words(s): return [w for w in TOK.findall(s) if w not in ('(', ')', ':', ',', '[', ']')]

ids = sorted(os.path.basename(f)[:-5] for f in glob.glob(os.path.join(HERE, 'mini', '*.json')))
have = [i for i in ids if os.path.exists(os.path.join(HERE, 'm2s', i + '.json'))]
bad, look, counts, rows_n, why_len = {}, [], {'same': 0, 'chg': 0, 'new': 0, 'gone': 0}, [], []
for pid in have:
    e = check(pid)
    if e: bad[pid] = e; continue
    j = json.load(open(os.path.join(HERE, 'm2s', pid + '.json'), encoding='utf-8'))
    bl = json.load(open(os.path.join(HERE, 'mini', pid + '.json'), encoding='utf-8'))['code'].split('\n')
    ml = sol_of(pid)['c'].split('\n')
    rows_n.append(len(j['rows']))
    gone = [bl[n - 1].strip() for r in j['rows'] if not r['s'] for n in r['m']]
    for r in j['rows']:
        k = kind(r, bl, ml)
        r = {'b': r['m'], 'm': r['s'], 'why': r.get('why')}
        counts[k] += 1
        if r.get('why'): why_len.append(len(r['why']))
        if k == 'chg' and not set(words(' '.join(bl[n - 1] for n in r['b']))) & set(words(' '.join(ml[n - 1] for n in r['m']))):
            look.append('%s: 改了，但两边没有一个词一样：%s ⇢ %s' % (pid, [bl[n - 1].strip() for n in r['b']], [ml[n - 1].strip() for n in r['m']]))
        if k == 'new':
            for n in r['m']:
                for g in gone:
                    if difflib.SequenceMatcher(None, g, ml[n - 1].strip()).ratio() > 0.8:
                        look.append('%s: 新加的 `%s` 很像拿掉的 `%s`' % (pid, ml[n - 1].strip(), g))
print('comparisons %d / %d | failing the check %d | rows: median %d, max %d' % (len(have), len(ids), len(bad), sorted(rows_n)[len(rows_n) // 2] if rows_n else 0, max(rows_n or [0])))
print('rows by kind:', counts, '| note length: median %d, max %d' % (sorted(why_len)[len(why_len) // 2] if why_len else 0, max(why_len or [0])))
for pid, e in list(bad.items())[:20]: print('  ✗', pid, '；'.join(e)[:200])
print('worth a second look: %d' % len(look))
for x in look[:60 if '--show' in sys.argv else 15]: print('  ', x)
missing = [i for i in ids if i not in have]
if missing: print('missing %d: %s' % (len(missing), ' '.join(missing[:10])))
