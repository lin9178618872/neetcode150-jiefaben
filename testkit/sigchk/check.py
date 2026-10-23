"""Every card as the page now starts it, through pyrun/harness.py, each job in its own process (8 s limit): a variant's box
as it starts must at least be found (no Missing / Params), every card's own answer must pass with the parameter check,
and the parameters the page checks must be the ones ast reads from the answer.
usage: python testkit/sigchk/check.py   (after: mkbase.py neetcode150.html stubdump && dump.sh stubdump)"""
import sys, re, json, html, ast, collections, subprocess, os
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, 'tiyi'))
from common import page_data
PY, ONE = sys.executable, os.path.join(HERE, 'one.py')
s = open('/tmp/claude-501/shots/stubdump_dom.html', encoding='utf-8').read()
out = json.loads(html.unescape(re.search(r'<pre id="testout">TESTOUT(.*?)TESTEND</pre>', s, re.S).group(1)))
D = {p['id']: p for p in page_data()}


def ast_params(code, fn, method=True):
    for n in ast.walk(ast.parse(code)):
        if method and isinstance(n, ast.ClassDef) and n.name == 'Solution':
            for f in n.body:
                if isinstance(f, ast.FunctionDef) and f.name == fn:
                    a = f.args
                    return [x.arg for x in a.posonlyargs + a.args if x.arg != 'self'] + ([a.vararg.arg] if a.vararg else []) + [x.arg for x in a.kwonlyargs]
        if not method and isinstance(n, ast.FunctionDef) and n.name == fn:
            return [x.arg for x in n.args.args]
    return None


def run(job):
    try:
        r = subprocess.run([PY, ONE, os.path.join(ROOT, 'pyrun')], input=json.dumps(job), capture_output=True, text=True, timeout=8)
        return json.loads(r.stdout) if r.stdout.strip() else {'crash': r.stderr[-300:]}
    except subprocess.TimeoutExpired:
        return {'timeout': True}


jobs, wantbad = [], []          # (what, card, job)
for c in out['cards']:
    p = D[c['id']]
    if c['lv'].startswith('v'):
        m = p['vary'][int(c['lv'][1])]
        design = bool(m['tests'] and 'ops' in m['tests'][0])
        if not design and ast_params(m['code'], m['fn']) != c['want']:
            wantbad.append((c['id'], c['lv'], ast_params(m['code'], m['fn']), c['want']))
        base = {'fn': m['fn'], 'tests': m['tests'], 'kind': 'leet', 'pid': p['id'], 'params': c['want']}
        jobs.append(('ref', c, dict(base, code=m['code'])))
        jobs.append(('stub', c, dict(base, code=c['stub'])))
    else:
        m = p[c['lv']]
        t = ast_params(m['code'], m['fn'], method=False)
        if t is not None and c['want'] is not None and len(t) != len(c['want']):
            wantbad.append((c['id'], c['lv'], t, c['want']))
        jobs.append(('ref', c, {'fn': m['fn'], 'tests': m['tests'], 'kind': 'func', 'pid': p['id'], 'params': c['want'], 'code': m['code']}))
with ThreadPoolExecutor(10) as ex:
    res = list(ex.map(lambda j: run(j[2]), jobs))
cat, exs, refbad, errtypes, attr = collections.Counter(), collections.defaultdict(list), [], collections.Counter(), []
for (what, c, job), r in zip(jobs, res):
    ok = not r.get('timeout') and not r.get('crash') and not r.get('fail') and all(t.get('ok') for t in r.get('tests', []))
    if what == 'ref':
        if not ok:
            refbad.append((c['id'], c['lv'], r.get('fail') or r.get('crash') or ('timeout' if r.get('timeout') else [t for t in r['tests'] if not t.get('ok')][:1])))
        continue
    k = 'timeout' if r.get('timeout') else 'crash' if r.get('crash') else ('fail:' + r['fail']['type']) if r.get('fail') else 'all ok' if ok \
        else 'runs, some errors' if any('err' in t for t in r['tests']) else 'runs, some wrong'
    cat[k] += 1
    exs[k].append((c['id'], c['lv'], (r.get('fail') or {}).get('msg', '') or str(r.get('crash', ''))[:120]))
    for t in r.get('tests', []):
        if 'err' in t:
            errtypes[t['err']['type']] += 1
            if t['err']['type'] in ('AttributeError', 'NameError'): attr.append((t['err']['type'], c['id'], c['lv'], t['err']['msg'][:80], c['lines']))
            break
print('cards', len(out['cards']), 'jobs', len(jobs))
print('variant boxes as they start:', dict(cat))
for k in cat:
    if k.startswith('fail') or k == 'crash':
        print(' ', k, exs[k][:10])
print('first error of the boxes that run with errors, by type:', dict(errtypes.most_common()))


def orig_params(p, m):
    """the parameters of the solution's method the variant's box started from (as varyOrigParams on the page)"""
    sol = next(x for x in p['sols'] if x.get('m'))
    vs = {f.name for n in ast.walk(ast.parse(m['code'])) if isinstance(n, ast.ClassDef) and n.name == 'Solution' for f in n.body if isinstance(f, ast.FunctionDef)}
    for n in ast.walk(ast.parse(sol['c'])):
        if isinstance(n, ast.ClassDef) and n.name == 'Solution':
            fs = [f for f in n.body if isinstance(f, ast.FunctionDef)]
            f = next((f for f in fs if f.name == m['fn']), None) or next((f for f in fs if f.name not in vs), None) or (fs[0] if fs else None)
            return [a.arg for a in f.args.args if a.arg != 'self'] if f else []
    return []


hinted, plain = [], []
for typ, pid, lv, msg, lines in attr:
    if typ != 'NameError':
        continue
    nm = re.search(r"name '(\w+)'", msg)
    card = next(c for c in out['cards'] if c['id'] == pid and c['lv'] == lv)
    m = D[pid]['vary'][int(lv[1])]
    if nm and card['want'] and nm.group(1) not in card['want'] and nm.group(1) in orig_params(D[pid], m):
        hinted.append((pid, lv, nm.group(1)))
    else:
        plain.append((pid, lv, msg, card['want'], orig_params(D[pid], m)))
print('NameError with the 小提示 (an original parameter the variant no longer gives):', len(hinted), '; without:', len(plain))
for x in plain[:12]: print('   ', x)
print('AttributeError:', [x for x in attr if x[0] == 'AttributeError'])
print('checked parameters differ from ast:', len(wantbad), wantbad[:8])
print('own answers failing:', len(refbad), refbad[:8])
json.dump(exs, open(os.path.join(HERE, 'cats.json'), 'w'), ensure_ascii=False)
