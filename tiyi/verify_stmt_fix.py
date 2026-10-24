"""v152: check the repaired statements (tiyi/stmt_fix/<id>.json = {id, cn, en}): leetcode.cn's Chinese text lost everything that
stood between < and > (constraints like 1 <= n <= 10^4, inequalities in sentences); the fix restores it in both languages.
python verify_stmt_fix.py tiyi/in_stmt/fix_N.json — prints 通过 X / X."""
import json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from verify_stmt import prob, values, norm, CJK
from common import statement

BROKEN = [re.compile(r'(?m)^•\s*-?[\d^]+(\s+\w{1,3})?\s*$'), re.compile(r'（\s*[A-Za-z]?\s+）|(?<![\w.])\(\s*[A-Za-z]?\s+\)')]

def check(pid, e):
    errs = []
    _, src = statement(prob(pid))
    if set(e) != {'id', 'cn', 'en'}: return ['字段要正好是 id、cn、en']
    cn, en = e['cn'], e['en']
    if not (isinstance(cn, str) and isinstance(en, str) and cn.strip() and en.strip()): return ['cn / en 不能是空的']
    if len(CJK.findall(cn)) < 10: errs.append('cn 要是中文')
    if CJK.search(en): errs.append('en 里还有中文：%s' % ''.join(CJK.findall(en)[:12]))
    for name, t in (('cn', cn), ('en', en)):
        for r in BROKEN:
            m = r.search(t)
            if m: errs.append('%s 里还有残缺的地方：%s' % (name, m.group(0).strip()[:30]))
        nt = norm(t)
        for v in values(src):
            if CJK.search(v): continue
            if norm(v) not in nt: errs.append('%s 里例子的值要原样留着：%s' % (name, v[:50]))
    if '提示' in src and '提示' not in cn: errs.append('cn 要留着「提示：」')
    if '提示' in src and 'Constraints' not in en: errs.append('en 要有 Constraints:')
    if not (0.9 * len(src) <= len(cn) <= 2.5 * len(src) + 200): errs.append('cn 长度和原文差太多')
    return errs

if __name__ == '__main__':
    items = []
    for a in sys.argv[1:]: items += json.load(open(a, encoding='utf-8'))
    ok = 0
    for it in items:
        f = os.path.join(HERE, 'stmt_fix', it['id'] + '.json')
        if not os.path.exists(f): print('✗', it['id'], '没有文件'); continue
        errs = check(it['id'], json.load(open(f, encoding='utf-8')))
        if errs: print('✗', it['id'], '；'.join(errs[:6]))
        else: ok += 1
    print('通过 %d / %d' % (ok, len(items)))
