"""v154 🤔 代码为什么这样写 (the user: 「给我前面三个主题的所有题目都加上一个原因为什么这些代码要这样写来对应解决这道题目」): for the
solution 「我的解法」 opens on (evo_common.shown_sol: the newest), each requirement of the problem paired with the lines that meet it and why that way works.
tiyi/why/<id>.json = {id, intro, points: [{need, code, lines, why}], end}. python verify_why.py tiyi/in_why/<name>.json → 通过 X / X"""
import json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from common import page_data
from evo_common import need_lines, shown_sol

CJK = re.compile(r'[一-鿿]')
_P = None

def prob(pid):
    global _P
    if _P is None: _P = {p['id']: p for p in page_data()}
    return _P[pid]

def text(errs, name, v, lo, hi, codes=None):
    if not isinstance(v, str) or not (lo <= len(v) <= hi): errs.append('%s 要 %d–%d 字（现在 %s）' % (name, lo, hi, len(v) if isinstance(v, str) else '没写')); return
    if len(CJK.findall(re.sub(r'`[^`]*`', '', v))) < min(6, lo // 2): errs.append('%s 要用中文写' % name)
    if v.count('`') % 2: errs.append('%s 的反引号没有成对' % name)

def check(pid, e):
    errs = []
    if set(e) != {'id', 'intro', 'points', 'end'}: return ['字段要正好是 id、intro、points、end']
    if e['id'] != pid: errs.append('id 不对')
    code = shown_sol(prob(pid))['c']
    lines = code.split('\n'); need = need_lines(code)
    text(errs, 'intro', e['intro'], 20, 160); text(errs, 'end', e['end'], 20, 160)
    pts = e['points']
    if not isinstance(pts, list) or not (3 <= len(pts) <= 7): return errs + ['points 要 3–7 条']
    used = set()
    norm = lambda s: re.sub(r'\s+', '', s)
    for k, pt in enumerate(pts):
        nm = '第 %d 条' % (k + 1)
        if not isinstance(pt, dict) or set(pt) != {'need', 'code', 'lines', 'why'}: errs.append('%s 要正好有 need、code、lines、why' % nm); continue
        text(errs, nm + ' need', pt['need'], 6, 80); text(errs, nm + ' why', pt['why'], 15, 220)
        ls = pt['lines']
        if not isinstance(ls, list) or not ls or not all(isinstance(x, int) and x in need for x in ls):
            errs.append('%s lines 要是解法里有代码的行号（%s）' % (nm, need[:3] + ['…'])); continue
        used |= set(ls)
        qs = re.findall(r'`([^`]+)`', pt['code'] if isinstance(pt['code'], str) else '')
        if not qs: errs.append('%s code 要用反引号原样引用那几行的代码' % nm)
        elif not all(any(norm(q) in norm(lines[x - 1]) for x in ls) for q in qs):
            errs.append('%s code 里反引号的代码要在 lines 那几行里原样找得到' % nm)
    body = [x for x in need if not re.match(r'\s*(class|def)\s', lines[x - 1])]
    if body and len(used & set(body)) < 0.5 * len(body): errs.append('这些条一共只讲到 %d / %d 行代码，至少要讲到一半' % (len(used & set(body)), len(body)))
    return errs

if __name__ == '__main__':
    items = []
    for a in sys.argv[1:]: items += json.load(open(a, encoding='utf-8'))
    ok = 0
    for it in items:
        f = os.path.join(HERE, 'why', it['id'] + '.json')
        if not os.path.exists(f): print('✗', it['id'], '没有文件'); continue
        try: e = json.load(open(f, encoding='utf-8'))
        except Exception as x: print('✗', it['id'], 'JSON 错', x); continue
        errs = check(it['id'], e)
        if errs: print('✗', it['id'], '；'.join(errs[:6]))
        else: ok += 1
    print('通过 %d / %d' % (ok, len(items)))
