"""Shared by make_batches.py and verify.py: the problem statements, their official examples, and the animation's example."""
import json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

# one list's batches can go to their own folder (TIYI_IN), made only for some problems (TIYI_ONLY = a JSON file with ids):
# the batch makers read page_data() and write into IN_DIR, so the earlier lists' batch files stay as they are
IN_DIR = os.environ.get('TIYI_IN') or os.path.join(HERE, 'in')
os.makedirs(IN_DIR, exist_ok=True)


def unpack_details(ps, b64, zdict):
    """📦 patch_lazy.py: each problem's details were packed on their own (raw DEFLATE with the dictionary zdict.bin) → put back,
    so the problems look as before (no z / zk)"""
    import base64, zlib
    bin_ = base64.b64decode(b64)
    for p in ps:
        z = p.pop('z', None)
        if z is None: continue
        d = zlib.decompressobj(-15, zdict=zdict)
        h = json.loads((d.decompress(bin_[z[0]:z[0] + z[1]]) + d.flush()).decode('utf-8'))
        for k in p.pop('zk', []): p[k] = h[k]
        for s, hs in zip(p['sols'], h['s']):
            s.pop('zk', None); s.update(hs)
    return ps

def page_data():
    """the problems as the page has them; the page may keep them gzip-compressed in base64 (data-z="gzip", patch_zip.py) and
    each problem's details packed on their own (#nc-heavy, patch_lazy.py)"""
    h = open(os.path.join(ROOT, 'neetcode150.html'), encoding='utf-8').read()
    m = re.search(r'<script type="[^"]+" id="nc-data"( data-z="gzip")?>(.*?)</script>', h, re.S)
    import base64, gzip, glob
    data = json.loads(gzip.decompress(base64.b64decode(m.group(2).strip())).decode('utf-8')) if m.group(1) else json.loads(m.group(2).replace('<\\/', '</'))
    hv = re.search(r'<script type="text/plain" id="nc-heavy">(.*?)</script>', h, re.S)
    zd = re.search(r'<script type="text/plain" id="nc-zdict">(.*?)</script>', h, re.S)
    zdict = base64.b64decode(zd.group(1).strip()) if zd else b''
    if hv and hv.group(1).strip(): unpack_details(data, hv.group(1).strip(), zdict)
    # 🏢 大厂真题 (src zt) lives in its own files zt/zt-<batch>.js (build.rb; the page alone would pass 16 MB), in order `zo`
    zt = []
    for f in sorted(glob.glob(os.path.join(ROOT, 'zt', 'zt-*.js'))):
        src = open(f, encoding='utf-8').read()
        old = re.search(r'push\("([^"]+)"\)', src)
        if old: zt += json.loads(gzip.decompress(base64.b64decode(old.group(1))).decode('utf-8')); continue
        m2 = re.search(r'push\(\{l: "([^"]+)", h: "([^"]*)"\}\)', src)
        zt += unpack_details(json.loads(gzip.decompress(base64.b64decode(m2.group(1))).decode('utf-8')), m2.group(2), zdict)
    data = data + sorted(zt, key=lambda p: p.get('zo', 0))
    if os.environ.get('TIYI_ONLY'):
        only = set(json.load(open(os.environ['TIYI_ONLY'], encoding='utf-8')))
        data = [p for p in data if p['id'] in only]
    return data

def slug(p):
    return p.get('slug') or re.search(r'problems/([^/]+)', p['lc']).group(1)

def statement(p):
    f = os.path.join(ROOT, 'ext3/q' if p['src'] == 'ext' else 'zt/q' if p['src'] == 'zt' else 'tiyi/q', slug(p) + '.json')
    q = json.load(open(f, encoding='utf-8'))
    t = q['text']
    if q.get('text_from'):                                  # NeetCode's page: drop the hints / topics that follow
        t = t.split('<details')[0]
        t = re.sub(r'(?m)^\s*<br>\s*$', '', t)
        t = re.sub(r'!\[[^\]]*\]\([^)]*\)', '[图]', t)
    t = re.sub(r'\n\s*\n\t• ', '\n• ', t)
    t = re.sub(r'[ \t]+\n', '\n', t)
    t = re.sub(r'\n{3,}', '\n\n', t).strip()
    return q, t

MANUAL_EX = {   # statements whose example is not written as 输入/输出
    'ext-sliding-window-median': [('示例1', 'nums = [1,3,-1,-3,5,3,6,7], k = 3', '[1,-1,-1,3,5,6]')],
    'zt-design-circular-queue': [('示例1', 'MyCircularQueue(3)、enQueue(1)、enQueue(2)、enQueue(3)、enQueue(4)、Rear()、isFull()、deQueue()、enQueue(4)、Rear()',
                                  '[null, true, true, true, false, 3, true, true, true, 4]')],
}

def official_examples(text, pid=None):
    if pid in MANUAL_EX:
        return MANUAL_EX[pid]
    """[(label, input, output)] parsed from the statement: 示例 N … 输入：… 输出：… (or NeetCode's Example N / Input: / Output:)."""
    out = []
    parts = re.split(r'(?m)^\s*(?:示例|\*\*Example)\s*(\d*)\s*[:：]?\s*(?:\*\*)?\s*[:：]?', text)
    for k in range(1, len(parts) - 1, 2):
        n, chunk = parts[k] or '1', parts[k + 1]
        mi = re.search(r'(?:输入|Input)\s*[:：]?\s*(.*?)\s*(?:输出|Output)\s*[:：]?', chunk, re.S)
        mo = re.search(r'(?:输出|Output)\s*[:：]?\s*(.*?)\s*(?:\n\s*\n|```|解释|Explanation|$)', chunk, re.S)
        if mi and mo:
            clean = lambda s: re.sub(r'\s*\n\s*', ' ', s.replace('`', '')).strip()
            o = re.split(r'\s*(?:说明|提示|解析|注意)\s*[:：，,]|\s*（答案', clean(mo.group(1)))[0].strip()   # a note glued to the output line
            out.append(('示例' + n, clean(mi.group(1)), o))
    return out

class Unusable(Exception):
    pass

def render(v):
    if v is None: return 'null'
    if v is True: return 'true'
    if v is False: return 'false'
    if isinstance(v, (int, float)): return repr(v)
    if isinstance(v, str): return json.dumps(v, ensure_ascii=False)
    if isinstance(v, list): return '[' + ','.join(render(x) for x in v) + ']'
    if isinstance(v, dict):
        t = v.get('__t')
        if t == 'tree': return render(v['v'])
        if t == 'llist' and not v.get('cyc'): return render(v['v'])
        raise Unusable(t or 'dict')
    raise Unusable(type(v).__name__)

def anim_example(p):
    """(input, output, extra) of the example the page's animation runs, rendered like LeetCode; None if it can't be one line."""
    tr = next((s['tr'] for s in p['sols'] if s.get('tr')), None)
    if not tr or not tr.get('args'):
        return None
    try:
        args = ', '.join('%s = %s' % (k, render(v)) for k, v in tr['args'].items())
        last = {}
        for st in tr.get('steps') or []:
            for k, v in (st.get('d') or {}).items():
                if k in tr['args']:
                    last[k] = v
        changed = [k for k, v in last.items() if json.dumps(v, sort_keys=True) != json.dumps(tr['args'][k], sort_keys=True)]
        if tr['ret'] is None:
            if tr.get('trunc') or not changed:
                return None
            return args, '（没有返回值，原地改）' + '，'.join('%s 变成 %s' % (k, render(last[k])) for k in changed), ''
        ret = render(tr['ret'])
        extra = '' if tr.get('trunc') else '，'.join('%s 变成 %s' % (k, render(last[k])) for k in changed)
        return args, ret, extra
    except Unusable:
        return None

TOK = re.compile(r'"(?:[^"\\]|\\.)*"|\'(?:[^\'\\]|\\.)*\'|-?\d+(?:\.\d+)?|\b(?:true|false|True|False|null|None)\b')

def tokens(s):
    """numbers / booleans as a list, quoted strings as a set — what an example must keep when it is copied."""
    vals, strs = [], set()
    for m in TOK.finditer(s or ''):
        x = m.group(0)
        if x[0] in '"\'':
            strs.add(x[1:-1])
        elif x in ('null', 'None'):
            continue
        elif x in ('true', 'True', 'false', 'False'):
            vals.append(x.lower())
        else:
            f = float(x)
            vals.append(str(int(f)) if f == int(f) and abs(f) < 1e15 else repr(f))
    return sorted(vals), strs
