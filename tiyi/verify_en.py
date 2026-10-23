"""Check the English versions of the created problems (tiyi/en/<id>.json): python verify_en.py tiyi/in/en_N.json  (a list of {id})
{"id", "baby": {title, ask, hint}, "mini": {title, ask, hint},
 "vary": [{title, ask, hint, was, now}, {title, ask, hint, was, now}, {title, ask, hint, was, now, q, talk}]}
Each field is the English of the same field of the Chinese card (tiyi/baby, tiyi/mini, tiyi/vary, tiyi/vary3): no Chinese left
(except inside `code` or a quoted example value), every `code` span of the Chinese kept, every number kept as digits."""
import json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

FIELDS = {'baby': ('title', 'ask', 'hint'), 'mini': ('title', 'ask', 'hint'), 'v0': ('title', 'ask', 'hint', 'was', 'now'),
          'v1': ('title', 'ask', 'hint', 'was', 'now'), 'v2': ('title', 'ask', 'hint', 'was', 'now', 'q', 'talk')}
LIMITS = {'title': (3, 80), 'ask': (20, 1000), 'hint': (8, 600), 'was': (5, 450), 'now': (5, 450), 'q': (10, 300), 'talk': (40, 1000)}
CJK = re.compile(r'[一-鿿]')
ZH_PUNCT = re.compile(r'[，。：；！？「」『』（）、《》【】]')
SPAN = re.compile(r'`([^`]*)`')
QUOTED = re.compile(r'"[^"\n]*"|“[^”\n]*”')
NUM = re.compile(r'(?<![\w.])-?\d+(?:\.\d+)?(?!\d)')            # 3rd counts as 3

def cards(pid):
    """the Chinese cards of one problem: {name: (fields, code)} and the solution code (variants quote it too)"""
    b = json.load(open(os.path.join(HERE, 'baby', pid + '.json'), encoding='utf-8'))
    m = json.load(open(os.path.join(HERE, 'mini', pid + '.json'), encoding='utf-8'))
    v = json.load(open(os.path.join(HERE, 'vary', pid + '.json'), encoding='utf-8'))['vars']
    v3 = json.load(open(os.path.join(HERE, 'vary3', pid + '.json'), encoding='utf-8'))['var']
    return {'baby': b, 'mini': m, 'v0': v[0], 'v1': v[1], 'v2': v3}

def plain(s):
    """the words outside `code` and outside quoted example values"""
    return QUOTED.sub(' ', SPAN.sub(' ', s))

def check(pid, sol_code=''):
    bad = []
    try:
        j = json.load(open(os.path.join(HERE, 'en', pid + '.json'), encoding='utf-8'))
    except FileNotFoundError:
        return ['缺少 tiyi/en/%s.json' % pid]
    except Exception as e:
        return ['JSON 读不出来 %s' % e]
    if not isinstance(j, dict) or set(j) != {'id', 'baby', 'mini', 'vary'}: return ['字段要正好是 id、baby、mini、vary']
    if j.get('id') != pid: bad.append('id 应该是 %s' % pid)
    if not isinstance(j.get('vary'), list) or len(j['vary']) != 3: return bad + ['vary 要是 3 个：变式 1、变式 2、大厂面试追问']
    en = {'baby': j['baby'], 'mini': j['mini'], 'v0': j['vary'][0], 'v1': j['vary'][1], 'v2': j['vary'][2]}
    zh = cards(pid)
    for name, keys in FIELDS.items():
        e, z = en[name], zh[name]
        where = {'baby': 'baby', 'mini': 'mini', 'v0': 'vary[0]', 'v1': 'vary[1]', 'v2': 'vary[2]'}[name]
        if not isinstance(e, dict) or set(e) != set(keys):
            bad.append('%s 的字段要正好是 %s' % (where, list(keys))); continue
        codes = [z.get('code') or '', sol_code] + [x for k in keys for x in SPAN.findall(z.get(k) or '')]
        for k in keys:
            s, src = e[k], z.get(k) or ''
            nm = '%s.%s' % (where, k)
            lo, hi = LIMITS[k]
            if not isinstance(s, str) or not s.strip(): bad.append('%s 是空的' % nm); continue
            if '\n' in s: bad.append('%s 里不要换行' % nm)
            if not (lo <= len(s) <= hi): bad.append('%s 要 %d–%d 个字符（现在 %d）' % (nm, lo, hi, len(s)))
            if src and len(s) < 0.5 * len(src): bad.append('%s 比中文短太多了（%d 对 %d 个字），是不是漏译了' % (nm, len(s), len(src)))
            if s.count('`') % 2: bad.append('%s 的反引号没有成对' % nm); continue
            p = plain(s)
            if CJK.search(p): bad.append('%s 里还有中文：「%s」' % (nm, CJK.search(p).group(0) + p[CJK.search(p).end():CJK.search(p).end() + 8]))
            if ZH_PUNCT.search(p): bad.append('%s 里有中文标点「%s」，换成英文标点' % (nm, ZH_PUNCT.search(p).group(0)))
            spans_en, spans_zh = SPAN.findall(s), SPAN.findall(src)
            miss = [x for x in dict.fromkeys(spans_zh) if x not in spans_en]
            if miss: bad.append('%s 少了中文里的代码 %s（反引号里的要原样留着）' % (nm, ['`%s`' % x for x in miss[:3]]))
            extra = [x for x in spans_en if x.strip() and not any(x in c for c in codes)]
            if extra: bad.append('%s 反引号里的 %s 在代码和中文里都找不到（反引号里只写代码里原样出现的东西）' % (nm, extra[:3]))
            nums_zh = NUM.findall(plain(src))
            gone = [x for x in dict.fromkeys(nums_zh) if x not in NUM.findall(s)]
            if gone: bad.append('%s 少了数字 %s（数字照写成阿拉伯数字）' % (nm, gone[:4]))
            if k == 'q' and not s.rstrip().endswith('?'): bad.append('%s 要用问号 ? 结尾' % nm)
            if k == 'talk' and 'O(' not in s: bad.append('%s 要说出复杂度 O(...)' % nm)
    return bad

if __name__ == '__main__':
    from common import page_data
    from verify_vary import main_solution
    sols = {p['id']: main_solution(p)['c'] for p in page_data()}
    batch = json.load(open(sys.argv[1], encoding='utf-8'))
    ok = 0
    for x in batch:
        bad = check(x['id'], sols.get(x['id'], ''))
        if bad: print('✗ %s: %s' % (x['id'], '；'.join(dict.fromkeys(bad))))
        else: ok += 1
    print('通过 %d / %d' % (ok, len(batch)))
    sys.exit(0 if ok == len(batch) else 1)
