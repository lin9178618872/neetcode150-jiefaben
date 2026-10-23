"""Write the types into the function headers of every 🍼 宝宝题 (tiyi/baby) and 🧩 热身小题 (tiyi/mini), and add a sentence
explaining them to that line's explanation (baby `ex`, tiyi/mini_ex `ex`) — see typehints.py.
python add_typehints.py            : dry run — what would change, and which `quotes` in the texts would stop matching the code
python add_typehints.py --write    : do it (the old files are kept once in baby.before-types / mini.before-types / mini_ex.before-types)"""
import glob, json, os, re, shutil, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from typehints import header                                  # noqa: E402

WRITE = '--write' in sys.argv
SPAN = re.compile(r'`([^`]*)`')

def texts(j, keys):
    for k in keys:
        v = j.get(k)
        if isinstance(v, str): yield k, v
        elif isinstance(v, list):
            for n, x in enumerate(v):
                if isinstance(x, str): yield '%s[%d]' % (k, n), x
                elif isinstance(x, dict):
                    for kk, xx in x.items():
                        if isinstance(xx, str): yield '%s[%d].%s' % (k, n, kk), xx

def lost(where, items, old, new, others=()):
    """`quotes` that were in the old code but are in neither the new code nor the other codes"""
    out = []
    for name, s in items:
        for x in SPAN.findall(s):
            if x.strip() and x in old and x not in new and not any(x in c for c in others):
                out.append('%s %s: `%s`' % (where, name, x))
    return out

def retype(j):
    """(new code, def line index, sentence) or None"""
    h = header(j['code'], j['fn'], j['args'], j['tests'])
    if not h: return None
    i, line, sentence = h
    lines = j['code'].split('\n')
    lines[i] = line
    return '\n'.join(lines), i, sentence

def add_to(ex, i, sentence):
    e = ex[i].rstrip()
    return e + ('' if e.endswith(('。', '！', '？', '）')) else '。') + sentence

def save(path, j, indent=1):
    tmp = path + '.tmp'
    with open(tmp, 'w', encoding='utf-8') as f:
        json.dump(j, f, ensure_ascii=False, indent=indent)
    os.replace(tmp, path)

def main():
    pids = sorted(os.path.basename(f)[:-5] for f in glob.glob(os.path.join(HERE, 'mini', '*.json')))
    sols = {}
    try:
        from common import page_data
        from verify_vary import main_solution
        sols = {p['id']: main_solution(p)['c'] for p in page_data()}
    except Exception as e:
        print('(could not read the solutions: %s)' % e)
    if WRITE:
        for d in ('baby', 'mini', 'mini_ex'):
            keep = os.path.join(HERE, d + '.before-types')
            if not os.path.isdir(keep): shutil.copytree(os.path.join(HERE, d), keep)
    done, skip, broken, longest = 0, [], [], []
    for pid in pids:
        mp, bp, xp = (os.path.join(HERE, d, pid + '.json') for d in ('mini', 'baby', 'mini_ex'))
        m, b, x = (json.load(open(p, encoding='utf-8')) for p in (mp, bp, xp))
        sol = sols.get(pid, '')
        rm, rb = retype(m), retype(b)
        if rm is None or rb is None:
            skip.append(pid + (' mini' if rm is None else '') + (' baby' if rb is None else '')); continue
        mcode, mi, ms = rm
        bcode, bi, bs = rb
        # texts that quote the code: would any quote stop matching?
        broken += lost(pid + ' baby', texts(b, ('ask', 'hint', 'idea', 'ex')), b['code'], bcode)
        broken += lost(pid + ' baby', texts(b, ('bridge',)), b['code'] + '\n' + m['code'], bcode + '\n' + mcode)
        broken += lost(pid + ' mini', texts(m, ('ask', 'hint', 'bridge')), m['code'], mcode, (sol,))
        broken += lost(pid + ' mini_ex', texts(x, ('idea', 'ex')), m['code'], mcode)
        ep = os.path.join(HERE, 'evo', pid + '.json')
        if os.path.exists(ep):
            broken += lost(pid + ' evo', texts(json.load(open(ep, encoding='utf-8')), ('start', 'end', 'steps')), m['code'], mcode, (sol,))
        bex, xex = add_to(b['ex'], bi, bs), add_to(x['ex'], mi, ms)
        longest += [(len(bex), pid + ' baby'), (len(xex), pid + ' mini')]
        if WRITE:
            raw = open(mp, encoding='utf-8').read()
            old = json.dumps(m['code'], ensure_ascii=False)
            if raw.count(old) == 1: open(mp, 'w', encoding='utf-8').write(raw.replace(old, json.dumps(mcode, ensure_ascii=False)))
            else:
                m['code'] = mcode; save(mp, m, 2)
            b['code'] = bcode; b['ex'][bi] = bex; save(bp, b)
            x['ex'][mi] = xex; save(xp, x)
        done += 1
    longest.sort(reverse=True)
    print('%s %d problems (baby + mini) | skipped %d %s' % ('typed' if WRITE else 'would type', done, len(skip), skip[:10]))
    print('def-line explanation length: max %s' % longest[:3])
    print('quotes that would stop matching: %d' % len(broken))
    for s in broken[:60]: print('  ', s)

if __name__ == '__main__':
    main()
