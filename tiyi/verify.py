"""Check the 题意 cards of one batch: python verify.py tiyi/in/batch_N.json
Each card: tiyi/out/<id>.json = {"id","one","story","give":[..],"want","ex":{"src","in","out","why"},"watch":[..]}"""
import json, os, re, sys, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import HERE, tokens

C = collections.Counter
CJK = re.compile(r'[一-鿿]')
SPOIL = ['哈希', '双指针', '快慢指针', '滑动窗口', '动态规划', '回溯', '贪心', '前缀和', '单调栈', '单调队列', 'DFS', 'BFS', 'dfs', 'bfs',
         '深搜', '广搜', '深度优先', '广度优先', '记忆化', '二分', '并查集', '优先队列', '最小堆', '最大堆', '拓扑排序', '位运算', '异或']
NEVER = ['O(', '复杂度']
TERMS = ['子序列', '子数组', '子串', '下标', '索引', '回文', '异位词', '字典序', '非递减', '非递增', '严格递增', '严格递减', '二叉搜索树',
         '连通', '质数', '素数', '排列', '子集', '前缀', '后缀', '叶子', '祖先', '链表', '二叉树', '节点', '矩阵', '区间', '整数', '字符串']
KEYS = {'id', 'one', 'story', 'give', 'want', 'ex', 'watch'}

def lens(name, s, lo, hi, bad):
    if not isinstance(s, str) or not (lo <= len(s) <= hi):
        bad.append('%s 要 %d–%d 字（现在 %s）' % (name, lo, hi, len(s) if isinstance(s, str) else '不是字符串'))

batch = json.load(open(sys.argv[1], encoding='utf-8'))
ok = 0
for it in batch:
    pid = it['id']
    f = os.path.join(HERE, 'out', pid + '.json')
    bad = []
    try:
        j = json.load(open(f, encoding='utf-8'))
    except FileNotFoundError:
        print('✗ %s: 缺少 tiyi/out/%s.json' % (pid, pid)); continue
    except Exception as e:
        print('✗ %s: JSON 读不出来 %s' % (pid, e)); continue
    if not isinstance(j, dict):
        print('✗ %s: 要是一个 JSON 对象' % pid); continue
    if j.get('id') != pid: bad.append('id 应该是 %s' % pid)
    if set(j) != KEYS: bad.append('字段要正好是 %s（多了 %s，少了 %s）' % (sorted(KEYS), sorted(set(j) - KEYS), sorted(KEYS - set(j))))
    lens('one', j.get('one'), 12, 60, bad)
    lens('story', j.get('story'), 30, 160, bad)
    lens('want', j.get('want'), 6, 90, bad)
    give, watch, ex = j.get('give'), j.get('watch'), j.get('ex')
    if not isinstance(give, list) or not (1 <= len(give) <= 5): bad.append('give 要 1–5 条'); give = []
    for i, g in enumerate(give):
        lens('give[%d]' % i, g, 4, 80, bad)
        if isinstance(g, str) and not re.match(r'^`[^`]+`', g): bad.append('give[%d] 要用反引号包住的参数名开头，比如「`nums`：……」' % i)
    if not isinstance(watch, list) or len(watch) > 3: bad.append('watch 要 0–3 条（没有就写 []）'); watch = []
    for i, w in enumerate(watch): lens('watch[%d]' % i, w, 6, 70, bad)
    if not isinstance(ex, dict) or set(ex) != {'src', 'in', 'out', 'why'}:
        bad.append('ex 要正好有 src、in、out、why 四项'); ex = {}
    src = it['srcs'].get(ex.get('src')) if ex else None
    if ex and not src:
        bad.append('ex.src 要是这几个之一：%s' % '、'.join(it['srcs']))
    if ex:
        lens('ex.in', ex.get('in'), 1, 320, bad)
        lens('ex.out', ex.get('out'), 1, 220, bad)
        lens('ex.why', ex.get('why'), 15, 200, bad)
    if src and all(isinstance(ex.get(k), str) for k in ('in', 'out')):
        ai, ais = tokens(ex['in']); si, sis = tokens(src['in'])
        ao, aos = tokens(ex['out']); so, sos = tokens(src['out']); se, ses = tokens(src['extra'])
        cut_in = '…' in ex['in'] or '...' in ex['in']
        cut_out = '…' in ex['out'] or '...' in ex['out']
        if (C(ai) - C(si)) or (not cut_in and ai != si):
            bad.append('ex.in 的数字要和「%s」的输入一模一样（照抄：%s）' % (ex['src'], src['in'][:120]))
        if ais - sis:
            bad.append('ex.in 里的字符串 %s 在「%s」的输入里没有' % (sorted(ais - sis)[:3], ex['src']))
        if (C(ao) - C(so) - C(se) - C(si)) or (not cut_out and (C(so) - C(ao))):
            bad.append('ex.out 要包含「%s」输出里的全部数字/true/false，而且不能多出别的（照抄：%s）' % (ex['src'], src['out'][:120]))
        if (aos - sos - ses - sis) or (not cut_out and (sos - aos)):
            bad.append('ex.out 里的字符串要和「%s」的输出一致（照抄：%s；字符串保留英文引号）' % (ex['src'], src['out'][:120]))
    parts = [j.get('one'), j.get('story'), j.get('want'), ex.get('why') if ex else ''] + list(give) + list(watch)
    text = ' '.join(x for x in parts if isinstance(x, str))
    if any('\n' in x for x in parts if isinstance(x, str)) or (ex and any('\n' in str(ex.get(k, '')) for k in ('in', 'out'))):
        bad.append('不要换行')
    for w in NEVER:
        if w in text: bad.append('不要写「%s」' % w)
    for w in SPOIL:
        if w in text and w not in it['text']: bad.append('「%s」是做法，会剧透，只讲题意' % w)
    for t in TERMS:
        if t in text and t not in ('整数', '字符串', '节点', '矩阵', '区间') and not re.search(re.escape(t) + r'[一-鿿]{0,3}[」"”]?[（(]', text):
            bad.append('「%s」第一次出现时要用括号跟一句大白话，比如「%s（……）」' % (t, t))
    if len(CJK.findall(text)) < 50: bad.append('要用中文写（现在中文太少）')
    if bad: print('✗ %s: %s' % (pid, '；'.join(bad)))
    else: ok += 1
print('通过 %d / %d' % (ok, len(batch)))
sys.exit(0 if ok == len(batch) else 1)
