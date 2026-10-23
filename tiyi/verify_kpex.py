"""Check the explanations of 🆕 新知识点 (tiyi/kp_ex/<key>.json): python verify_kpex.py tiyi/in/kpex_N.json  (a list of {key})
{"key", "what": 大白话讲它是什么, "code": a tiny example that prints, "out": exactly what it prints, "why": 什么时候用}
The example is run; what it prints must be "out"."""
import json, os, re, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
CJK = re.compile(r'[一-鿿]')
EN = re.compile(r'[A-Za-z]{2,}(?:[\s,]+[A-Za-z]{2,}){3,}')
OK_IMPORT = re.compile(r'^\s*(from\s+(collections|heapq|math|bisect|itertools|functools|string|random)\s+import\s+[\w, *]+|import\s+(collections|heapq|math|bisect|itertools|functools|string|random)(\s*,\s*\w+)*)\s*$')

def text(name, s, lo, hi, code, bad):
    if not isinstance(s, str): bad.append('%s 不是字符串' % name); return
    if '\n' in s: bad.append('%s 里不要换行' % name)
    if not (lo <= len(s) <= hi): bad.append('%s 要 %d–%d 字（现在 %d）' % (name, lo, hi, len(s)))
    if s.count('`') % 2: bad.append('%s 的反引号没有成对' % name); return
    miss = [x for x in re.findall(r'`([^`]*)`', s) if x.strip() and x not in code]
    if miss: bad.append('%s 反引号里的 %s 在例子代码里找不到（反引号里只写例子里原样出现的东西）' % (name, miss[:3]))
    plain = re.sub(r'`[^`]*`', '', s)
    if len(CJK.findall(plain)) < 6: bad.append('%s 要用中文写' % name)
    if EN.search(plain): bad.append('%s 里不要写英文句子：「%s」' % (name, EN.search(plain).group(0)[:30]))

def check(key):
    bad = []
    try:
        j = json.load(open(os.path.join(HERE, 'kp_ex', key + '.json'), encoding='utf-8'))
    except FileNotFoundError:
        return ['缺少 tiyi/kp_ex/%s.json' % key]
    except Exception as e:
        return ['JSON 读不出来 %s' % e]
    if not isinstance(j, dict) or set(j) != {'key', 'what', 'code', 'out', 'why'}: return ['字段要正好是 key、what、code、out、why']
    if j['key'] != key: bad.append('key 应该是 %s' % key)
    code, out = j['code'], j['out']
    if not isinstance(code, str) or not (1 <= len([l for l in code.split('\n') if l.strip()]) <= 8): bad.append('code 要 1–8 行'); code = code if isinstance(code, str) else ''
    if any(re.match(r'^\s*(import|from)\s', l) and not OK_IMPORT.match(l) for l in code.split('\n')): bad.append('code 里只能 import collections、heapq、math、bisect、itertools、functools、string、random')
    if 'print(' not in code: bad.append('code 要用 print 打出结果')
    if not isinstance(out, str) or not out.strip() or len(out) > 200: bad.append('out 要写 print 打出来的东西（不超过 200 字）')
    text('what', j['what'], 15, 160, code, bad)
    text('why', j['why'], 10, 100, code, bad)
    if not bad:
        try:
            r = subprocess.run([sys.executable, '-c', code], capture_output=True, text=True, timeout=5)
            got = r.stdout.rstrip()
            if r.returncode: bad.append('code 运行出错：%s' % (r.stderr.strip().split('\n')[-1][:120]))
            elif got != out.rstrip(): bad.append('out 和运行结果不一样：运行打出来的是 %r' % got[:120])
        except subprocess.TimeoutExpired:
            bad.append('code 跑太久了')
    return bad

if __name__ == '__main__':
    batch = json.load(open(sys.argv[1], encoding='utf-8'))
    ok = 0
    for x in batch:
        bad = check(x['key'])
        if bad: print('✗ %s: %s' % (x['key'], '；'.join(dict.fromkeys(bad))))
        else: ok += 1
    print('通过 %d / %d' % (ok, len(batch)))
    sys.exit(0 if ok == len(batch) else 1)
