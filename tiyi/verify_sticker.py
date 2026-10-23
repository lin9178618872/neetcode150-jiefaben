"""Check the 记忆贴纸 of one batch: python verify_sticker.py tiyi/in/stk_N.json"""
import json, os, re, sys, unicodedata
HERE = os.path.dirname(os.path.abspath(__file__))
FX = {'meet', 'twins', 'swap', 'flip', 'rain', 'climb', 'grow', 'shrink', 'stack', 'march', 'orbit', 'spin', 'split', 'scan', 'spread',
      'chain', 'branch', 'window', 'zigzag', 'pulse', 'balance', 'door', 'jump', 'sort', 'bits'}
SPOIL = ['哈希', '双指针', '快慢指针', '滑动窗口', '动态规划', '回溯', '贪心', '前缀和', '单调栈', '单调队列', 'DFS', 'BFS', '深搜', '广搜',
         '二分', '并查集', '优先队列', '堆', '递归', '排序后', '记忆化', '拓扑']
CJK = re.compile(r'[一-鿿]')

def is_emoji(s):
    if not isinstance(s, str) or not (1 <= len(s) <= 8): return False
    if re.search(r'[A-Za-z0-9]', s.replace('⃣', '')) and '⃣' not in s: return False   # keycaps like 3️⃣ are fine
    if any('\U0001F1E6' <= ch <= '\U0001F1FF' for ch in s): return False                         # no flags
    if any('\U0001F3FB' <= ch <= '\U0001F3FF' for ch in s): return False                         # no skin tones
    return any(unicodedata.category(ch) == 'So' or ch == '⃣' for ch in s)

batch = json.load(open(sys.argv[1], encoding='utf-8'))
ok, seen = 0, {}
for b in batch:
    pid = b['id']
    f = os.path.join(HERE, 'sticker', pid + '.json')
    bad = []
    try:
        j = json.load(open(f, encoding='utf-8'))
    except FileNotFoundError:
        print('✗ %s: 缺少 tiyi/sticker/%s.json' % (pid, pid)); continue
    except Exception as e:
        print('✗ %s: JSON 读不出来 %s' % (pid, e)); continue
    if not isinstance(j, dict) or set(j) != {'id', 'sym', 'fx', 'cap'}: bad.append('字段要正好是 id、sym、fx、cap')
    if j.get('id') != pid: bad.append('id 应该是 %s' % pid)
    sym = j.get('sym')
    if not isinstance(sym, list) or not (1 <= len(sym) <= 3) or not all(is_emoji(x) for x in sym): bad.append('sym 要是 1–3 个 emoji（不要字母数字、国旗、肤色）')
    if j.get('fx') not in FX: bad.append('fx 要是这些之一：%s' % ' '.join(sorted(FX)))
    cap = j.get('cap')
    if not isinstance(cap, str) or not (2 <= len(cap) <= 12) or len(CJK.findall(cap)) < 2: bad.append('cap 要 2–12 个字的中文口诀')
    else:
        for w in SPOIL:
            if w in cap and w not in b['name']: bad.append('口诀里「%s」是做法，会剧透' % w)
    if isinstance(sym, list) and sym:
        key = ''.join(sym[:2])
        if key in seen: bad.append('前两个 emoji %s 和 %s 一样了，换一个分开它们' % (key, seen[key]))
        else: seen[key] = pid
    if bad: print('✗ %s: %s' % (pid, '；'.join(bad)))
    else: ok += 1
print('通过 %d / %d' % (ok, len(batch)))
sys.exit(0 if ok == len(batch) else 1)
