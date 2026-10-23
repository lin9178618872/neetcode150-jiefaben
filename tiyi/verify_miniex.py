"""Check the 答案解析 of one batch of 热身小题: python verify_miniex.py tiyi/in/miniex_N.json  (a list of {id, code})"""
import json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
CJK = re.compile(r'[一-鿿]')
KEYS = {'id', 'idea', 'ex'}
EN = re.compile(r'[A-Za-z]{2,}(?:[\s,]+[A-Za-z]{2,}){2,}')        # three English words in a row: an English sentence

def check_text(name, s, lo, hi, code, need_zh, bad):
    if not isinstance(s, str):
        bad.append('%s 不是字符串' % name); return
    if '\n' in s: bad.append('%s 里不要换行' % name)
    if not (lo <= len(s) <= hi): bad.append('%s 要 %d–%d 字（现在 %d）' % (name, lo, hi, len(s)))
    if s.count('`') % 2: bad.append('%s 的反引号没有成对' % name); return
    spans = re.findall(r'`([^`]*)`', s)
    if any(not x.strip() for x in spans): bad.append('%s 里有空的反引号' % name)
    miss = [x for x in spans if x.strip() and x not in code]
    if miss: bad.append('%s 反引号里的 %s 在代码里找不到（反引号里只写代码里原样出现的东西）' % (name, miss[:3]))
    plain = re.sub(r'`[^`]*`', '', s)
    if len(CJK.findall(plain)) < need_zh: bad.append('%s 要用中文写（现在中文太少）' % name)
    if EN.search(plain): bad.append('%s 里不要写英文句子：「%s」' % (name, EN.search(plain).group(0)[:30]))

batch = json.load(open(sys.argv[1], encoding='utf-8'))
ok = 0
for b in batch:
    pid, code = b['id'], b['code']
    lines = code.split('\n')
    f = os.path.join(HERE, 'mini_ex', pid + '.json')
    bad = []
    try:
        j = json.load(open(f, encoding='utf-8'))
    except FileNotFoundError:
        print('✗ %s: 缺少 tiyi/mini_ex/%s.json' % (pid, pid)); continue
    except Exception as e:
        print('✗ %s: JSON 读不出来 %s' % (pid, e)); continue
    if not isinstance(j, dict) or set(j) != KEYS: bad.append('字段要正好是 %s' % sorted(KEYS))
    if j.get('id') != pid: bad.append('id 应该是 %s' % pid)
    check_text('idea', j.get('idea'), 40, 180, code, 20, bad)
    if isinstance(j.get('idea'), str) and '例子' not in j['idea']: bad.append('idea 最后要用例子说出答案（写「例子里……」）')
    ex = j.get('ex')
    if not isinstance(ex, list): bad.append('ex 要是一个列表')
    elif len(ex) != len(lines): bad.append('ex 要正好 %d 句（代码有 %d 行，空行写 ""），现在 %d 句' % (len(lines), len(lines), len(ex)))
    else:
        for k, (ln, e) in enumerate(zip(lines, ex)):
            if not ln.strip():
                if e != '': bad.append('第 %d 行是空行，ex[%d] 要写 ""' % (k + 1, k))
                continue
            if not isinstance(e, str) or not e.strip(): bad.append('第 %d 行 `%s` 还没有解析' % (k + 1, ln.strip()[:30])); continue
            check_text('第 %d 行的解析' % (k + 1), e, 6, 320 if ln.startswith('def ') else 120, code, 4, bad)
    if bad: print('✗ %s: %s' % (pid, '；'.join(dict.fromkeys(bad))))
    else: ok += 1
print('通过 %d / %d' % (ok, len(batch)))
sys.exit(0 if ok == len(batch) else 1)
