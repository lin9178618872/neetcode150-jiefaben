"""Check the 🏢 大厂面试追问 of one batch: python verify_vary3.py tiyi/in/vary3_N.json
Each problem: tiyi/vary3/<id>.json = {id, var: {q, talk, + every field of a 🔀 variant}} and tiyi/vary3_check/<id>.json =
{id, brute, gen} (or {id, nocheck}). The variant is checked exactly like a 🔀 一题多变 variant (verify_vary.check_variant: run on its
tests and on 100 random inputs against brute, half of the solution's lines kept, one explanation per line), plus: the interviewer's
question q, how to answer it in an interview (talk, with its time and space), no company names, and not the same as the two variants."""
import json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import verify_vary as V                                     # noqa: E402
COMPANY = re.compile(r'Google|谷歌|Meta|Facebook|脸书|Amazon|亚马逊|字节|ByteDance|抖音|微软|Microsoft|苹果|Apple|腾讯|阿里|美团|百度|拼多多|京东|Netflix|Uber|华为')

def check(pid, data):
    bad = []
    try:
        j = json.load(open(os.path.join(HERE, 'vary3', pid + '.json'), encoding='utf-8'))
        c = json.load(open(os.path.join(HERE, 'vary3_check', pid + '.json'), encoding='utf-8'))
    except FileNotFoundError as e: return ['缺少文件 %s' % os.path.relpath(e.filename, HERE)]
    except Exception as e: return ['文件读不出来：%s' % e]
    if not isinstance(j, dict) or set(j) != {'id', 'var'} or j.get('id') != pid or not isinstance(j.get('var'), dict):
        return ['tiyi/vary3/%s.json 要是 {"id": "%s", "var": {…}}' % (pid, pid)]
    if not isinstance(c, dict) or c.get('id') != pid or not (set(c) == {'id', 'brute', 'gen'} or set(c) == {'id', 'nocheck'}):
        return ['tiyi/vary3_check/%s.json 要是 {"id": "%s", "brute": …, "gen": …}（实在没法对拍才写 {"id", "nocheck": 原因}）' % (pid, pid)]
    v = dict(j['var'])
    q, talk = v.pop('q', None), v.pop('talk', None)
    chk = {k: x for k, x in c.items() if k != 'id'}
    others = []
    f2 = os.path.join(HERE, 'vary', pid + '.json')
    if os.path.exists(f2): others = json.load(open(f2, encoding='utf-8'))['vars']
    s = V.main_solution(data[pid])
    java = s['l'] != 'py'
    V.check_variant(pid, 2, v, chk, s['c'], java, others[0] if others else None, bad)
    if len(others) > 1 and isinstance(v.get('code'), str):
        if others[1].get('code', '').strip() == v['code'].strip(): bad.append('和变式 2 的 code 一样了')
        if others[1].get('now') == v.get('now'): bad.append('和变式 2 改的条件一样了')
    codes = [v.get('code') or '', s['c']]
    V.check_text('q（面试官追问）', q, 8, 80, codes, 6, bad, '变式或原题的代码')
    if isinstance(q, str):
        if not q.rstrip().endswith(('？', '?')): bad.append('q 要是面试官问的一句话，用「？」结尾')
        if re.search(r'[「」“”]', q): bad.append('q 里不用加引号，页面会自己加「」')
    V.check_text('talk（面试时这样说）', talk, 30, 180, codes, 15, bad, '变式或原题的代码')
    if isinstance(talk, str) and 'O(' not in talk: bad.append('talk 要说出时间和空间复杂度（写成 O(n) 这样）')
    words = ' '.join(str(x) for x in (q, talk, v.get('ask'), v.get('idea'), v.get('bridge'), v.get('was'), v.get('now')))
    if COMPANY.search(words): bad.append('不要写具体是哪家公司（「%s」），没法核实' % COMPANY.search(words).group(0))
    return bad

if __name__ == '__main__':
    from common import page_data
    data = {p['id']: p for p in page_data()}
    batch = json.load(open(sys.argv[1], encoding='utf-8'))
    ok = 0
    for b in batch:
        bad = check(b['id'], data)
        if bad: print('✗ %s: %s' % (b['id'], '；'.join(dict.fromkeys(bad))))
        else: ok += 1
    print('通过 %d / %d' % (ok, len(batch)))
    sys.exit(0 if ok == len(batch) else 1)
