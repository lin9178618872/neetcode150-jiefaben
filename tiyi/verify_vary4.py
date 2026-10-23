"""Check v122 更多大厂变形题 of one batch: python verify_vary4.py tiyi/in_vary4/vary4_N.json
tiyi/vary4/<id>.json = {id, vars: [🏢 面试官追问 2 {q, talk, …}, 🔀 变式 3 {…}]}, each with every field of a 🔀 variant plus why, s2, en,
nick; tiyi/vary4_check/<id>.json = {id, vars: [{brute, gen} | {nocheck}, …]}. Each card is checked like a 🔀 variant
(verify_vary.check_variant: run on its tests and on 100 random inputs against brute, half the solution kept, one explanation per
line), the follow-up like a 🏢 one (q, talk with O(…), no company names), and neither may repeat the problem's other cards."""
import json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import verify_vary as V                                     # noqa: E402
from verify_vary3 import COMPANY                            # noqa: E402
from verify_ladderfix import names_of, NICK, CJK            # noqa: E402
EXTRA = {'why', 's2', 'en', 'nick'}

def check(pid, data):
    bad = []
    try:
        j = json.load(open(os.path.join(HERE, 'vary4', pid + '.json'), encoding='utf-8'))
        c = json.load(open(os.path.join(HERE, 'vary4_check', pid + '.json'), encoding='utf-8'))
    except FileNotFoundError as e: return ['缺少文件 %s' % os.path.relpath(e.filename, HERE)]
    except Exception as e: return ['文件读不出来：%s' % e]
    if not isinstance(j, dict) or set(j) != {'id', 'vars'} or j.get('id') != pid or not isinstance(j['vars'], list) or len(j['vars']) != 2:
        return ['tiyi/vary4/%s.json 要是 {"id": "%s", "vars": [面试官追问 2, 变式 3]}' % (pid, pid)]
    if not isinstance(c, dict) or c.get('id') != pid or not isinstance(c.get('vars'), list) or len(c['vars']) != 2:
        return ['tiyi/vary4_check/%s.json 要是 {"id": "%s", "vars": [两个对拍]}' % (pid, pid)]
    p = data[pid]; s = V.main_solution(p); java = s['l'] != 'py'
    old = (p.get('vary') or [])[:3]                       # the page may already hold these two new cards as vary[3], vary[4]
    cards = [x for x in [p.get('baby'), p.get('mini'), p.get('mid')] + old if x]
    for k, (v0, chk) in enumerate(zip(j['vars'], c['vars'])):
        tag = ['面试官追问 2', '变式 3'][k]
        if not isinstance(v0, dict): bad.append('%s 要是一个对象' % tag); continue
        v = dict(v0); extra = {x: v.pop(x, None) for x in EXTRA}
        q, talk = v.pop('q', None), v.pop('talk', None)
        sub = []
        V.check_variant(pid, 3 + k, v, chk, s['c'], java, j['vars'][1 - k] if k else None, sub)
        bad += [x.replace('变式 %d' % (4 + k), tag) for x in sub]
        if k == 0:
            codes = [v.get('code') or '', s['c']]
            V.check_text(tag + ' 的 q', q, 8, 80, codes, 6, bad, '变式或原题的代码')
            if isinstance(q, str) and not q.rstrip().endswith(('？', '?')): bad.append('q 要用「？」结尾')
            V.check_text(tag + ' 的 talk', talk, 30, 180, codes, 15, bad, '变式或原题的代码')
            if isinstance(talk, str) and 'O(' not in talk: bad.append('talk 要说出时间和空间复杂度（O(n) 这样）')
        elif q is not None or talk is not None: bad.append('变式 3 不要写 q / talk')
        words = ' '.join(str(x) for x in (q, talk, v.get('ask'), v.get('idea'), v.get('bridge'), v.get('was'), v.get('now'), extra.get('s2')))
        if COMPANY.search(words): bad.append('%s 不要写具体是哪家公司（「%s」）' % (tag, COMPANY.search(words).group(0)))
        # not one of the cards the problem has already
        for o in cards:
            if isinstance(v.get('code'), str) and o.get('code', '').strip() == v['code'].strip(): bad.append('%s 的 code 和已有的「%s」一样了' % (tag, o.get('title')))
            if v.get('title') == o.get('title'): bad.append('%s 的 title 和已有的卡一样了' % tag)
            if v.get('now') and v.get('now') == o.get('now'): bad.append('%s 改的条件和已有的「%s」一样了' % (tag, o.get('title')))
        # the extras
        tests = v.get('tests') or []
        why = extra['why']
        if not isinstance(why, list) or len(why) != min(2, len(tests)) or not all(isinstance(w, str) and len(CJK.findall(w)) >= 8 for w in why):
            bad.append('%s 的 why 要是前 %d 组测试各一段中文例子讲解' % (tag, min(2, len(tests))))
        elif not all('所以' in w for w in why): bad.append('%s 的 why 每段最后要写「所以答案是 …」' % tag)
        s2 = extra['s2']
        if not (isinstance(s2, str) and 40 <= len(s2) <= 320 and len(CJK.findall(s2)) >= 20): bad.append('%s 的 s2 要 40–300 字中文' % tag)
        en = extra['en']; want = {'title', 'ask', 'hint', 'was', 'now'} | ({'q', 'talk'} if k == 0 else set())
        if not isinstance(en, dict) or set(en) != want or not all(isinstance(x, str) and x.strip() and not CJK.search(x) for x in en.values()):
            bad.append('%s 的 en 要正好是 %s，全是英文' % (tag, sorted(want)))
        nk = extra['nick']; code = v.get('code') or ''
        args = []
        m = re.search(r'def\s+%s\s*\(([^)]*)\)' % re.escape(str(v.get('fn'))), code)
        if m: args = [a.split(':')[0].split('=')[0].strip() for a in m.group(1).split(',') if a.strip() and a.strip() != 'self']
        need = [n for n in names_of(code, args) if n != 'self']
        if not isinstance(nk, dict): bad.append('%s 的 nick 要是 {名字: 小名}' % tag)
        else:
            lack = [n for n in need if n not in nk]
            if lack: bad.append('%s 的 nick 少了 %s' % (tag, '、'.join(lack[:8])))
            if any(not (isinstance(x, str) and NICK.match(x)) for x in nk.values()): bad.append('%s 的小名要 1～6 个汉字' % tag)
            if len(set(nk.values())) != len(nk): bad.append('%s 里有两个名字用了同一个小名' % tag)
    return bad

if __name__ == '__main__':
    from common import page_data
    data = {p['id']: p for p in page_data()}
    batch = []
    for a in sys.argv[1:]: batch += json.load(open(a, encoding='utf-8')) if a.endswith('.json') else [{'id': a}]
    ok = 0
    for b in batch:
        bad = check(b['id'], data)
        if bad: print('✗ %s: %s' % (b['id'], '；'.join(dict.fromkeys(bad))))
        else: ok += 1
    print('通过 %d / %d' % (ok, len(batch)))
    sys.exit(0 if ok == len(batch) else 1)
