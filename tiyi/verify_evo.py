"""Check 从热身小题到原题 of one batch: python verify_evo.py tiyi/in/evo_N.json  (a list of {id, code, mini_code})"""
import json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from evo_common import need_lines
CJK = re.compile(r'[一-鿿]')
KEYS = {'id', 'start', 'base', 'steps', 'end'}
SKEYS = {'title', 'why', 'how', 'lines'}
EN = re.compile(r'[A-Za-z]{2,}(?:[\s,]+[A-Za-z]{2,}){2,}')        # three English words in a row: an English sentence

def text(name, s, lo, hi, codes, need_zh, bad):
    if not isinstance(s, str):
        bad.append('%s 不是字符串' % name); return
    if '\n' in s: bad.append('%s 里不要换行' % name)
    if not (lo <= len(s) <= hi): bad.append('%s 要 %d–%d 字（现在 %d）' % (name, lo, hi, len(s)))
    if s.count('`') % 2: bad.append('%s 的反引号没有成对' % name); return
    spans = re.findall(r'`([^`]*)`', s)
    if any(not x.strip() for x in spans): bad.append('%s 里有空的反引号' % name)
    miss = [x for x in spans if x.strip() and not any(x in c for c in codes)]
    if miss: bad.append('%s 反引号里的 %s 在小题答案和原题解法里都找不到（反引号里只写代码里原样出现的东西）' % (name, miss[:3]))
    plain = re.sub(r'`[^`]*`', '', s)
    if len(CJK.findall(plain)) < need_zh: bad.append('%s 要用中文写（现在中文太少）' % name)
    if EN.search(plain): bad.append('%s 里不要写英文句子：「%s」' % (name, EN.search(plain).group(0)[:30]))

def nums(name, v, n, bad):
    if not isinstance(v, list) or not v or not all(isinstance(x, int) and not isinstance(x, bool) for x in v):
        bad.append('%s 要是一串行号（至少 1 个整数）' % name); return []
    out = [x for x in v if 1 <= x <= n]
    if len(out) != len(v): bad.append('%s 里有超出 1–%d 的行号' % (name, n))
    if len(set(v)) != len(v): bad.append('%s 里有重复的行号' % name)
    return out

batch = json.load(open(sys.argv[1], encoding='utf-8'))
ok = 0
for b in batch:
    pid, code, mini = b['id'], b['code'], b['mini_code']
    lines = code.split('\n')
    f = os.path.join(HERE, 'evo', pid + '.json')
    bad = []
    try:
        j = json.load(open(f, encoding='utf-8'))
    except FileNotFoundError:
        print('✗ %s: 缺少 tiyi/evo/%s.json' % (pid, pid)); continue
    except Exception as e:
        print('✗ %s: JSON 读不出来 %s' % (pid, e)); continue
    if not isinstance(j, dict) or set(j) != KEYS: bad.append('字段要正好是 %s' % sorted(KEYS))
    if j.get('id') != pid: bad.append('id 应该是 %s' % pid)
    codes = [code, mini]
    text('start', j.get('start'), 20, 150, codes, 10, bad)
    text('end', j.get('end'), 20, 150, codes, 10, bad)
    used = {}
    for x in nums('base', j.get('base'), len(lines), bad): used.setdefault(x, []).append('base')
    steps = j.get('steps')
    if not isinstance(steps, list) or not (2 <= len(steps) <= 6): bad.append('steps 要 2–6 步')
    else:
        for k, st in enumerate(steps):
            nm = '第 %d 步' % (k + 1)
            if not isinstance(st, dict) or set(st) != SKEYS: bad.append('%s 的字段要正好是 %s' % (nm, sorted(SKEYS))); continue
            text(nm + '的 title', st.get('title'), 3, 20, codes, 2, bad)
            text(nm + '的 why', st.get('why'), 12, 130, codes, 6, bad)
            text(nm + '的 how', st.get('how'), 12, 160, codes, 6, bad)
            for x in nums(nm + '的 lines', st.get('lines'), len(lines), bad): used.setdefault(x, []).append(nm)
    blank = [x for x in used if not lines[x - 1].strip()]
    if blank: bad.append('行 %s 是空行，不要分' % sorted(blank)[:5])
    twice = sorted(x for x, w in used.items() if len(w) > 1)
    if twice: bad.append('这些行分了不止一次：%s' % ', '.join('%d（%s）' % (x, '、'.join(used[x])) for x in twice[:5]))
    miss = [x for x in need_lines(code) if x not in used]
    if miss: bad.append('这些行还没分：%s' % ', '.join(str(x) for x in miss[:12]))
    if bad: print('✗ %s: %s' % (pid, '；'.join(dict.fromkeys(bad))))
    else: ok += 1
print('通过 %d / %d' % (ok, len(batch)))
sys.exit(0 if ok == len(batch) else 1)
