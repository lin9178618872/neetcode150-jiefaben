"""Check v124 🏢 大厂面试追问 3 of one batch: python verify_vary5.py tiyi/in_vary5/vary5_N.json   (or ids)
tiyi/vary5/<id>.json = {id, var: {q, talk, why, s2, en, nick, + every field of a 🔀 variant}}; tiyi/vary5_check/<id>.json =
{id, brute, gen} (or {id, nocheck}). Checked like a 🏢 follow-up (verify_vary.check_variant: tests, 100 random inputs against
brute, one explanation per line; q, talk with O(…), no company names) — but as it is the hard one, it may change more of the
solution: at least 30% of its lines kept (not half), up to 25 lines longer — and it may not repeat any of the five cards."""
import json, math, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import verify_vary as V                                     # noqa: E402
from verify_vary3 import COMPANY                            # noqa: E402
from verify_ladderfix import names_of, NICK, CJK            # noqa: E402
EXTRA = {'why', 's2', 'en', 'nick'}
KEEP = 0.3
_diff = V.diff_lines

def check(pid, data):
    bad = []
    try:
        j = json.load(open(os.path.join(HERE, 'vary5', pid + '.json'), encoding='utf-8'))
        c = json.load(open(os.path.join(HERE, 'vary5_check', pid + '.json'), encoding='utf-8'))
    except FileNotFoundError as e: return ['缺少文件 %s' % os.path.relpath(e.filename, HERE)]
    except Exception as e: return ['文件读不出来：%s' % e]
    if not isinstance(j, dict) or set(j) != {'id', 'var'} or j.get('id') != pid or not isinstance(j['var'], dict):
        return ['tiyi/vary5/%s.json 要是 {"id": "%s", "var": {…}}' % (pid, pid)]
    if not isinstance(c, dict) or c.get('id') != pid or not (set(c) == {'id', 'brute', 'gen'} or set(c) == {'id', 'nocheck'}):
        return ['tiyi/vary5_check/%s.json 要是 {"id": "%s", "brute": …, "gen": …}（实在没法对拍才写 {"id", "nocheck": 原因}）' % (pid, pid)]
    p = data[pid]; s = V.main_solution(p); java = s['l'] != 'py'
    old = (p.get('vary') or [])[:5]                       # the page may already hold this card as vary[5]
    cards = [x for x in [p.get('baby'), p.get('mini'), p.get('mid')] + old if x]
    v = dict(j['var']); extra = {x: v.pop(x, None) for x in EXTRA}
    q, talk = v.pop('q', None), v.pop('talk', None)
    chk = {k: x for k, x in c.items() if k != 'id'}
    # the hard one may change more: keep at least 30% of the solution's lines, and be up to 25 lines longer
    real = {}
    def diff(orig, var):
        marks, gone, equal, n0 = _diff(orig, var)
        real.update(equal=equal, n0=n0)
        return marks, gone, (10 ** 6 if equal >= math.ceil(n0 * KEEP) else equal), n0 + 10
    V.diff_lines = diff
    sub = []
    try: V.check_variant(pid, 5, v, chk, s['c'], java, None, sub)
    finally: V.diff_lines = _diff
    tag = '大厂面试追问 3'
    for x in sub:
        if '至少要原样留下' in x and real:
            x = '%s 要在原题解法上改：原题 %d 行里至少要原样留下 %d 行，现在只留下 %d 行' % (tag, real['n0'], math.ceil(real['n0'] * KEEP), real['equal'])
        bad.append(x.replace('变式 6', tag))
    codes = [v.get('code') or '', s['c']]
    V.check_text(tag + ' 的 q', q, 8, 90, codes, 6, bad, '变式或原题的代码')
    if isinstance(q, str) and not q.rstrip().endswith(('？', '?')): bad.append('q 要用「？」结尾')
    V.check_text(tag + ' 的 talk', talk, 30, 220, codes, 15, bad, '变式或原题的代码')
    if isinstance(talk, str) and 'O(' not in talk: bad.append('talk 要说出时间和空间复杂度（O(n) 这样）')
    words = ' '.join(str(x) for x in (q, talk, v.get('ask'), v.get('idea'), v.get('bridge'), v.get('was'), v.get('now'), extra.get('s2')))
    if COMPANY.search(words): bad.append('不要写具体是哪家公司（「%s」）' % COMPANY.search(words).group(0))
    for o in cards:
        if isinstance(v.get('code'), str) and o.get('code', '').strip() == v['code'].strip(): bad.append('code 和已有的「%s」一样了' % o.get('title'))
        if v.get('title') == o.get('title'): bad.append('title 和已有的卡一样了')
        if v.get('now') and v.get('now') == o.get('now'): bad.append('改的条件和已有的「%s」一样了' % o.get('title'))
    tests = v.get('tests') or []
    why = extra['why']
    if not isinstance(why, list) or len(why) != min(2, len(tests)) or not all(isinstance(w, str) and len(CJK.findall(w)) >= 8 for w in why):
        bad.append('why 要是前 %d 组测试各一段中文例子讲解' % min(2, len(tests)))
    elif not all('所以' in w for w in why): bad.append('why 每段最后要写「所以答案是 …」')
    else:
        for w, t in zip(why, tests):
            tail = w[w.rfind('所以'):].replace('`', '')
            if not any(f in tail for f in V.forms(t.get('out'))) and len(json.dumps(t.get('out'))) < 60:
                bad.append('why 最后的答案要和测试的答案 %s 一样' % V.pyrepr(t.get('out'))[:40])
    s2 = extra['s2']
    if not (isinstance(s2, str) and 40 <= len(s2) <= 320 and len(CJK.findall(s2)) >= 20): bad.append('s2 要 40–300 字中文')
    en = extra['en']; want = {'title', 'ask', 'hint', 'was', 'now', 'q', 'talk'}
    if not isinstance(en, dict) or set(en) != want or not all(isinstance(x, str) and x.strip() and not CJK.search(x) for x in en.values()):
        bad.append('en 要正好是 %s，全是英文' % sorted(want))
    nk = extra['nick']; code = v.get('code') or ''
    m = re.search(r'def\s+%s\s*\(([^)]*)\)' % re.escape(str(v.get('fn'))), code)
    args = [a.split(':')[0].split('=')[0].strip() for a in m.group(1).split(',') if a.strip() and a.strip() != 'self'] if m else []
    need = [n for n in names_of(code, args) if n != 'self']
    if not isinstance(nk, dict): bad.append('nick 要是 {名字: 小名}')
    else:
        lack = [n for n in need if n not in nk]
        if lack: bad.append('nick 少了 %s' % '、'.join(lack[:8]))
        if any(not (isinstance(x, str) and NICK.match(x)) for x in nk.values()): bad.append('小名要 1～6 个汉字')
        if len(set(nk.values())) != len(nk): bad.append('有两个名字用了同一个小名')
    return bad

if __name__ == '__main__':
    from common import page_data
    data = {p['id']: p for p in page_data()}
    batch = []
    for a in sys.argv[1:]: batch += json.load(open(a, encoding='utf-8')) if a.endswith('.json') else [{'id': a}]
    ok = 0
    for b in batch:
        e = check(b['id'], data)
        if e: print('✗ %s: %s' % (b['id'], '；'.join(dict.fromkeys(e))))
        else: ok += 1
    print('通过 %d / %d' % (ok, len(batch)))
    sys.exit(0 if ok == len(batch) else 1)
