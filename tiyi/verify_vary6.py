"""Check v129 🧭 方向练习 of one batch: python verify_vary6.py tiyi/in_vary6/vary6_N.json   (or ids)
tiyi/vary6/<id>.json = {id, vars: [{dir, q, talk, why, s2, en, nick, + every field of a 🔀 variant} | {dir, skip}]}, one per 🧭 direction
that has no card yet (tiyi/dirs/<id>.json, cards == []), in that order; tiyi/vary6_check/<id>.json = {id, vars: [{brute, gen} |
{nocheck} | {skip}]}. Each card is checked like 🏢 大厂面试追问 3 (verify_vary5: tests, 100 random inputs against brute, at least
30% of the solution's lines kept, up to 25 lines longer, one explanation per line, q / talk / why / s2 / en / nick), and none may
repeat the problem's other cards or another new card."""
import json, math, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import verify_vary as V                                     # noqa: E402
from verify_vary3 import COMPANY                            # noqa: E402
from verify_ladderfix import names_of, NICK, CJK            # noqa: E402
EXTRA = {'why', 's2', 'en', 'nick'}
KEEP = 0.3
MAX_SKIP = 1
_diff = V.diff_lines

def card(pid, p, s, java, v0, chk, tag, cards, bad):
    v = dict(v0); v.pop('dir', None); extra = {x: v.pop(x, None) for x in EXTRA}
    q, talk = v.pop('q', None), v.pop('talk', None)
    real = {}
    def diff(orig, var):
        marks, gone, equal, n0 = _diff(orig, var)
        real.update(equal=equal, n0=n0)
        return marks, gone, (10 ** 6 if equal >= math.ceil(n0 * KEEP) else equal), n0 + 10
    V.diff_lines = diff
    sub = []
    try: V.check_variant(pid, 6, v, chk, s['c'], java, None, sub)
    finally: V.diff_lines = _diff
    for x in sub:
        if '至少要原样留下' in x and real:
            x = '%s 要在原题解法上改：原题 %d 行里至少要原样留下 %d 行，现在只留下 %d 行' % (tag, real['n0'], math.ceil(real['n0'] * KEEP), real['equal'])
        bad.append(x.replace('变式 7', tag))
    codes = [v.get('code') or '', s['c']]
    V.check_text(tag + ' 的 q', q, 8, 90, codes, 6, bad, '变式或原题的代码')
    if isinstance(q, str) and not q.rstrip().endswith(('？', '?')): bad.append('%s 的 q 要用「？」结尾' % tag)
    V.check_text(tag + ' 的 talk', talk, 30, 220, codes, 15, bad, '变式或原题的代码')
    if isinstance(talk, str) and 'O(' not in talk: bad.append('%s 的 talk 要说出时间和空间复杂度（O(n) 这样）' % tag)
    words = ' '.join(str(x) for x in (q, talk, v.get('ask'), v.get('idea'), v.get('bridge'), v.get('was'), v.get('now'), extra.get('s2')))
    if COMPANY.search(words): bad.append('%s 不要写具体是哪家公司（「%s」）' % (tag, COMPANY.search(words).group(0)))
    for o in cards:
        if isinstance(v.get('code'), str) and o.get('code', '').strip() == v['code'].strip(): bad.append('%s 的 code 和已有的「%s」一样了' % (tag, o.get('title')))
        if v.get('title') == o.get('title'): bad.append('%s 的 title 和已有的卡「%s」一样了' % (tag, o.get('title')))
        if v.get('now') and v.get('now') == o.get('now'): bad.append('%s 改的条件和已有的「%s」一样了' % (tag, o.get('title')))
    tests = v.get('tests') or []
    why = extra['why']
    if not isinstance(why, list) or len(why) != min(2, len(tests)) or not all(isinstance(w, str) and len(CJK.findall(w)) >= 8 for w in why):
        bad.append('%s 的 why 要是前 %d 组测试各一段中文例子讲解' % (tag, min(2, len(tests))))
    elif not all('所以' in w for w in why): bad.append('%s 的 why 每段最后要写「所以答案是 …」' % tag)
    else:
        for w, t in zip(why, tests):
            tail = w[w.rfind('所以'):].replace('`', '')
            if not any(f in tail for f in V.forms(t.get('out'))) and len(json.dumps(t.get('out'))) < 60:
                bad.append('%s 的 why 最后的答案要和测试的答案 %s 一样' % (tag, V.pyrepr(t.get('out'))[:40]))
    s2 = extra['s2']
    if not (isinstance(s2, str) and 40 <= len(s2) <= 320 and len(CJK.findall(s2)) >= 20): bad.append('%s 的 s2 要 40–300 字中文' % tag)
    en = extra['en']; want = {'title', 'ask', 'hint', 'was', 'now', 'q', 'talk'}
    if not isinstance(en, dict) or set(en) != want or not all(isinstance(x, str) and x.strip() and not CJK.search(x) for x in en.values()):
        bad.append('%s 的 en 要正好是 %s，全是英文' % (tag, sorted(want)))
    nk = extra['nick']; code = v.get('code') or ''
    m = re.search(r'def\s+%s\s*\(([^)]*)\)' % re.escape(str(v.get('fn'))), code)
    args = [a.split(':')[0].split('=')[0].strip() for a in m.group(1).split(',') if a.strip() and a.strip() != 'self'] if m else []
    need = [n for n in names_of(code, args) if n != 'self']
    if not isinstance(nk, dict): bad.append('%s 的 nick 要是 {名字: 小名}' % tag)
    else:
        lack = [n for n in need if n not in nk]
        if lack: bad.append('%s 的 nick 少了 %s' % (tag, '、'.join(lack[:8])))
        if any(not (isinstance(x, str) and NICK.match(x)) for x in nk.values()): bad.append('%s 的小名要 1～6 个汉字' % tag)
        if len(set(nk.values())) != len(nk): bad.append('%s 里有两个名字用了同一个小名' % tag)
    return v

def check(pid, data):
    try:
        j = json.load(open(os.path.join(HERE, 'vary6', pid + '.json'), encoding='utf-8'))
        c = json.load(open(os.path.join(HERE, 'vary6_check', pid + '.json'), encoding='utf-8'))
        d = json.load(open(os.path.join(HERE, 'dirs', pid + '.json'), encoding='utf-8'))
    except FileNotFoundError as e: return ['缺少文件 %s' % os.path.relpath(e.filename, HERE)]
    except Exception as e: return ['文件读不出来：%s' % e]
    want = [k + 1 for k, x in enumerate(d['dirs']) if not x['cards']]
    if not isinstance(j, dict) or set(j) != {'id', 'vars'} or j.get('id') != pid or not isinstance(j['vars'], list):
        return ['tiyi/vary6/%s.json 要是 {"id": "%s", "vars": […]}' % (pid, pid)]
    got = [v.get('dir') if isinstance(v, dict) else None for v in j['vars']]
    if got != want: return ['vars 要正好按顺序写方向 %s 各一张（现在是 %s）' % (want, got)]
    if not isinstance(c, dict) or c.get('id') != pid or not isinstance(c.get('vars'), list) or len(c['vars']) != len(want):
        return ['tiyi/vary6_check/%s.json 要是 {"id": "%s", "vars": [每张卡一个对拍]}' % (pid, pid)]
    p = data[pid]; s = V.main_solution(p); java = s['l'] != 'py'
    cards = [x for x in [p.get('baby'), p.get('mini'), p.get('mid')] + (p.get('vary') or [])[:6] if x]
    bad, skips = [], 0
    for k, (v0, chk) in enumerate(zip(j['vars'], c['vars'])):
        tag = '方向 %d 的卡' % want[k]
        if set(v0) == {'dir', 'skip'}:
            skips += 1
            if not (isinstance(v0['skip'], str) and len(CJK.findall(v0['skip'])) >= 10): bad.append('%s 的 skip 要写清楚为什么没法出成一道能运行、能判对错的题（至少 10 个字）' % tag)
            if chk != {'skip': True}: bad.append('%s 跳过了，vary6_check 里对应的要写 {"skip": true}' % tag)
            continue
        if not isinstance(chk, dict): bad.append('%s 的对拍要是一个对象' % tag); continue
        cards.append(card(pid, p, s, java, v0, chk, tag, cards, bad))
    if skips > MAX_SKIP: bad.append('最多跳过 %d 个方向（现在 %d 个）：想办法把方向出成一道能运行的题' % (MAX_SKIP, skips))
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
