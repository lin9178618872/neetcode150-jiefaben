"""v152: check the translated statements of one batch: python verify_stmt.py tiyi/in_stmt/<name>.json
tiyi/stmt/<id>.json = {"id", "en": "…"} (from the Chinese) or {"id", "cn": "…"} (from NeetCode's English). The translation must
be in the right language, keep every number of the original, keep every example's input / output value verbatim, keep the
example / constraint structure, and not be much shorter or longer. Prints 通过 X / X."""
import json, os, re, sys
from collections import Counter
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from common import page_data, statement

CJK = re.compile(r'[一-鿿]')
_P = None

def prob(pid):
    global _P
    if _P is None: _P = {p['id']: p for p in page_data()}
    return _P[pid]

def values(text):
    """the value after every 输入 / 输出 / Input / Output label (examples), without markdown"""
    out = []
    for m in re.finditer(r'(?:输入|输出|Input|Output)\s*[:：]\s*(.+)', text):
        v = re.sub(r'[`*]', '', m.group(1)).strip()
        if v: out.append(v)
    return out

def norm(s):
    return re.sub(r'[\s`*]', '', s)

def check(it, e):
    errs, pid, to = [], it['id'], it['to']
    _, src = statement(prob(pid))
    if set(e) != {'id', to}: return ['字段要正好是 id 和 %s' % to]
    if e['id'] != pid: errs.append('id 不对')
    t = e[to]
    if not isinstance(t, str) or not t.strip(): return errs + ['%s 是空的' % to]
    if to == 'en':
        bad = CJK.findall(t)
        if bad: errs.append('英文里还有中文：%s' % ''.join(bad[:12]))
        if not (0.8 * len(src) <= len(t) <= 4.5 * len(src)): errs.append('长度不对劲：中文 %d 字，英文 %d 字' % (len(src), len(t)))
        if '示例' in src and 'Example' not in t: errs.append('示例要写成 Example')
        if '提示' in src and 'Constraints' not in t: errs.append('提示（数据范围）要写成 Constraints:')
    else:
        if len(CJK.findall(t)) < 0.15 * len(src.split()) + 10: errs.append('中文太少')
        if 'Example' in src and '示例' not in t: errs.append('Example 要写成 示例')
    nt = norm(t)
    for v in values(src):
        if CJK.search(v) or (to == 'cn' and re.search(r'[A-Za-z]{3,}\s+[A-Za-z]{3,}', v)): continue     # a sentence, not a value: translated
        if norm(v) not in nt: errs.append('例子的值要原样留着：%s' % v[:60])
    need = Counter(re.findall(r'\d+', src)); have = Counter(re.findall(r'\d+', t))
    miss = [n for n, c in need.items() if have[n] < c]
    if miss: errs.append('这些数字少了：%s' % ' '.join(miss[:10]))
    return errs

if __name__ == '__main__':
    items = []
    for a in sys.argv[1:]: items += json.load(open(a, encoding='utf-8'))
    ok = 0
    for it in items:
        f = os.path.join(HERE, 'stmt', it['id'] + '.json')
        if not os.path.exists(f): print('✗', it['id'], '没有文件'); continue
        try: e = json.load(open(f, encoding='utf-8'))
        except Exception as x: print('✗', it['id'], 'JSON 错', x); continue
        errs = check(it, e)
        if errs: print('✗', it['id'], '；'.join(errs[:6]))
        else: ok += 1
    print('通过 %d / %d' % (ok, len(items)))
