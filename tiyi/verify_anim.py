"""Check the 题意动画 scripts of one batch: python verify_anim.py tiyi/in/anim_N.json
Each script: tiyi/anim/<id>.json = {"id", "steps": [{"say", "items"?, "ans"?}, …]}"""
import json, os, re, sys, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import HERE

TOK = re.compile(r'"(?:[^"\\]|\\.)*"|\'(?:[^\'\\]|\\.)*\'|(?<![A-Za-z_\d.])-?\d+(?:\.\d+)?(?![A-Za-z_\d])|\b(?:true|false|True|False|null|None)\b')

def tokens(s):
    """like common.tokens, but the digits inside a name (words1, nums2) are not numbers"""
    vals, strs = [], set()
    for m in TOK.finditer(s or ''):
        x = m.group(0)
        if x[0] in '"\'':
            strs.add(x[1:-1])
        elif x in ('null', 'None'):
            continue
        elif x in ('true', 'True', 'false', 'False'):
            vals.append(x.lower())
        else:
            f = float(x)
            vals.append(str(int(f)) if f == int(f) and abs(f) < 1e15 else repr(f))
    return sorted(vals), strs

C = collections.Counter
CJK = re.compile(r'[一-鿿]')
TYPES = {'arr', 'str', 'grid', 'tree', 'list', 'graph', 'iv', 'num', 'text'}
STYLES = {'pick', 'ok', 'bad', 'dim', 'new', 'c1', 'c2', 'c3', 'c4'}
ITEM_KEYS = {'name', 't', 'v', 'hl', 'hle', 'tag', 'note', 'bars', 'add', 'dir', 'cyc', 'idx'}
SPOIL = ['哈希', '双指针', '快慢指针', '滑动窗口', '动态规划', '回溯', '贪心', '前缀和', '单调栈', '单调队列', 'DFS', 'BFS', 'dfs', 'bfs',
         '深搜', '广搜', '深度优先', '广度优先', '记忆化', '二分', '并查集', '优先队列', '最小堆', '最大堆', '拓扑排序', '位运算', '异或']
SCALAR = (int, float, str, bool, type(None))

def scal(x): return isinstance(x, SCALAR)

def check_item(it, where, bad):
    if not isinstance(it, dict): bad.append('%s 要是一个对象' % where); return
    extra = set(it) - ITEM_KEYS
    if extra: bad.append('%s 多了字段 %s' % (where, sorted(extra)))
    nm, t, v = it.get('name'), it.get('t'), it.get('v')
    if not isinstance(nm, str) or not (1 <= len(nm) <= 24): bad.append('%s 的 name 要 1–24 字' % where)
    if t not in TYPES: bad.append('%s 的 t 要是 %s 之一' % (where, '/'.join(sorted(TYPES)))); return
    keys = None                          # the keys hl / tag may use
    if t == 'arr':
        if not isinstance(v, list) or len(v) > 40 or not all(scal(x) for x in v): bad.append('%s：arr 的 v 要是最多 40 个数/字符串的列表' % where); return
        keys = {str(i) for i in range(len(v))}
    elif t == 'str':
        if not isinstance(v, str) or len(v) > 40: bad.append('%s：str 的 v 要是最多 40 个字的字符串' % where); return
        keys = {str(i) for i in range(len(v))}
    elif t == 'grid':
        if not isinstance(v, list) or not v or not all(isinstance(r, list) for r in v) or len(v) > 12 or len({len(r) for r in v}) != 1 or len(v[0]) > 12 or not all(scal(x) for r in v for x in r):
            bad.append('%s：grid 的 v 要是每行一样长的二维列表（最多 12×12）' % where); return
        keys = {'%d,%d' % (r, c) for r in range(len(v)) for c in range(len(v[0]))}
    elif t == 'tree':
        if not isinstance(v, list) or len(v) > 31 or not all(scal(x) for x in v): bad.append('%s：tree 的 v 要是按层写的列表（最多 31 项，空位写 null）' % where); return
        keys = {str(i) for i, x in enumerate(v) if x is not None}
    elif t == 'list':
        if not isinstance(v, list) or len(v) > 16 or not all(scal(x) for x in v): bad.append('%s：list 的 v 要是最多 16 个值的列表' % where); return
        keys = {str(i) for i in range(len(v))}
        if 'cyc' in it and not (isinstance(it['cyc'], int) and 0 <= it['cyc'] < len(v)): bad.append('%s：cyc 要是链表里的一个位置' % where)
    elif t == 'graph':
        if not isinstance(v, dict) or not (('n' in v) ^ ('nodes' in v)) or set(v) - {'n', 'nodes', 'edges'}:
            bad.append('%s：graph 的 v 要像 {"n": 4, "edges": [[0,1]]} 或 {"nodes": ["A","B"], "edges": [["A","B"]]}' % where); return
        nodes = [str(i) for i in range(v['n'])] if isinstance(v.get('n'), int) else [str(x) for x in (v.get('nodes') or [])]
        if not (1 <= len(nodes) <= 12): bad.append('%s：graph 最多 12 个点' % where)
        edges = v.get('edges') or []
        if not isinstance(edges, list) or len(edges) > 30 or not all(isinstance(e, list) and len(e) in (2, 3) and str(e[0]) in nodes and str(e[1]) in nodes for e in edges):
            bad.append('%s：graph 的 edges 要是 [a,b] 或 [a,b,权重]，a、b 都是已有的点（最多 30 条）' % where)
        keys = set(nodes)
        ek = {'%s-%s' % (e[0], e[1]) for e in edges if isinstance(e, list) and len(e) >= 2}
        if not it.get('dir'): ek |= {'%s-%s' % (e[1], e[0]) for e in edges if isinstance(e, list) and len(e) >= 2}
        for k, st in (it.get('hle') or {}).items():
            if k not in ek: bad.append('%s：hle 的 "%s" 不是一条已有的边' % (where, k))
            if st not in STYLES: bad.append('%s：样式 "%s" 不认识' % (where, st))
    elif t == 'iv':
        if not isinstance(v, list) or len(v) > 12 or not all(isinstance(p, list) and len(p) == 2 and all(isinstance(x, (int, float)) for x in p) and p[0] <= p[1] for p in v):
            bad.append('%s：iv 的 v 要是 [起点,终点] 的列表（起点 ≤ 终点，最多 12 段）' % where); return
        keys = {str(i) for i in range(len(v))}
    elif t == 'num':
        if not scal(v): bad.append('%s：num 的 v 要是一个数、字符串或 true/false' % where)
    elif t == 'text':
        if not isinstance(v, str) or not (1 <= len(v) <= 60): bad.append('%s：text 的 v 要是 1–60 字的字符串' % where)
    if t in ('num', 'text'):
        if 'hl' in it and it['hl'] not in STYLES: bad.append('%s：num/text 的 hl 要是一个样式名' % where)
        if 'tag' in it: bad.append('%s：num/text 不用 tag' % where)
    else:
        for fld in ('hl', 'tag'):
            m = it.get(fld)
            if m is None: continue
            if not isinstance(m, dict): bad.append('%s：%s 要是对象' % (where, fld)); continue
            for k, x in m.items():
                if keys is not None and k not in keys: bad.append('%s：%s 的键 "%s" 不在这个东西里' % (where, fld, k))
                if fld == 'hl' and x not in STYLES: bad.append('%s：样式 "%s" 不认识（只能用 %s）' % (where, x, '/'.join(sorted(STYLES))))
                if fld == 'tag' and (not scal(x) or len(str(x)) > 8): bad.append('%s：tag 要很短（最多 8 字）' % where)
    if 'add' in it and not (t == 'arr' and it.get('bars') and isinstance(it['add'], dict) and all(k in keys and isinstance(x, (int, float)) and x >= 0 for k, x in it['add'].items())):
        bad.append('%s：add 只用在 bars 的 arr 上，形如 {"2": 1}' % where)
    if 'note' in it and (not isinstance(it['note'], str) or len(it['note']) > 30): bad.append('%s：note 最多 30 字' % where)

def item_text(it):
    """everything an item shows, as text for the example check"""
    v = it.get('v')
    if it.get('t') == 'graph' and isinstance(v, dict):
        return json.dumps(v.get('nodes') if 'nodes' in v else list(range(v.get('n') or 0)), ensure_ascii=False) + ' ' + json.dumps(v.get('edges') or [], ensure_ascii=False)
    return json.dumps(v, ensure_ascii=False)

def shown_strings(items):
    out = set()
    for it in items:
        v = it.get('v')
        if isinstance(v, str): out.add(v)
        if isinstance(v, list):
            flat = [x for r in v for x in (r if isinstance(r, list) else [r])]
            out |= {x for x in flat if isinstance(x, str)}
            if all(isinstance(x, str) and len(x) == 1 for x in flat) and flat: out.add(''.join(flat))
            if it.get('t') == 'grid': out |= {''.join(r) for r in v if all(isinstance(x, str) for x in r)}
        if isinstance(v, dict): out |= {str(x) for x in (v.get('nodes') or [])}
    return out

def check_steps(steps, b, bad):
    """the checks of one animation (3–10 steps already known) against its card b = {ex_in, ex_out, text}; appends to bad"""
    types, all_items, says = {}, [], []
    for si, st in enumerate(steps, 1):
        w = '第 %d 步' % si
        if not isinstance(st, dict): bad.append('%s 要是对象' % w); continue
        if set(st) - {'say', 'items', 'ans'}: bad.append('%s 多了字段 %s' % (w, sorted(set(st) - {'say', 'items', 'ans'})))
        say = st.get('say')
        if not isinstance(say, str) or not (6 <= len(say) <= 90) or len(CJK.findall(say)) < 3 or '\n' in say: bad.append('%s 的 say 要 6–90 字的中文、不换行' % w)
        else: says.append(say)
        if si == 1 and not st.get('items'): bad.append('第 1 步一定要有 items')
        if 'items' in st:
            its = st['items']
            if not isinstance(its, list) or not (1 <= len(its) <= 6): bad.append('%s 的 items 要 1–6 个' % w); continue
            names = [it.get('name') for it in its if isinstance(it, dict)]
            if len(set(names)) != len(names): bad.append('%s 里有重名的东西' % w)
            for k, it in enumerate(its, 1):
                check_item(it, '%s 第 %d 个东西' % (w, k), bad)
                if isinstance(it, dict) and it.get('name') in types and types[it['name']] != it.get('t'): bad.append('%s：「%s」前后类型不一样' % (w, it.get('name')))
                if isinstance(it, dict): types.setdefault(it.get('name'), it.get('t')); all_items.append(it)
        if 'ans' in st and (not isinstance(st['ans'], str) or not (1 <= len(st['ans']) <= 160)): bad.append('%s 的 ans 要是 1–160 字的字符串' % w)
    last = steps[-1] if isinstance(steps[-1], dict) else {}
    ex_in, ex_out = b['ex_in'], b['ex_out']
    if not isinstance(last.get('ans'), str) or not last['ans'].strip():
        bad.append('最后一步要有 ans（照抄卡片的输出：%s）' % ex_out[:80])
    else:
        ao, aos = tokens(last['ans']); so, sos = tokens(ex_out); si_, sis = tokens(ex_in)
        cut = '…' in ex_out or '...' in ex_out
        if (C(ao) - C(so) - C(si_)) or (not cut and (C(so) - C(ao))):
            bad.append('最后一步的 ans 要和卡片的输出对得上（卡片：%s）' % ex_out[:100])
        if (aos - sos - sis) or (not cut and (sos - aos)):
            bad.append('ans 里的字符串要和卡片的输出一致（卡片：%s；字符串用英文双引号）' % ex_out[:100])
    # the animation must act out the card's own example
    if '…' not in ex_in and '...' not in ex_in:
        si_, sis = tokens(ex_in)
        first = [it for st in steps[:2] if isinstance(st, dict) and isinstance(st.get('items'), list) for it in st['items'] if isinstance(it, dict)]
        shown = set(tokens(' '.join(item_text(it) for it in first))[0])
        miss = sorted(set(si_) - shown)
        if miss: bad.append('前两步要把卡片例子的输入摆出来，现在缺数 %s（例子：%s）' % (miss[:6], ex_in[:80]))
        strs = shown_strings(first)
        if len(sis) <= 12:
            ms = sorted(s for s in sis if len(s) <= 40 and s not in strs and not any(s in x for x in strs))
            if ms: bad.append('前两步要把卡片例子里的字符串 %s 摆出来' % ms[:4])
    text = ' '.join(says)
    for w in ('O(', '复杂度'):
        if w in text: bad.append('旁白里不要写「%s」' % w)
    for w in SPOIL:
        if w in text and w not in b['text']: bad.append('「%s」是做法，会剧透' % w)

if __name__ == '__main__':
    batch = json.load(open(sys.argv[1], encoding='utf-8'))
    ok = 0
    for b in batch:
        pid = b['id']
        f = os.path.join(HERE, 'anim', pid + '.json')
        bad = []
        try:
            j = json.load(open(f, encoding='utf-8'))
        except FileNotFoundError:
            print('✗ %s: 缺少 tiyi/anim/%s.json' % (pid, pid)); continue
        except Exception as e:
            print('✗ %s: JSON 读不出来 %s' % (pid, e)); continue
        if not isinstance(j, dict) or set(j) != {'id', 'steps'}: bad.append('文件要正好是 {"id", "steps"}')
        if j.get('id') != pid: bad.append('id 应该是 %s' % pid)
        steps = j.get('steps') if isinstance(j, dict) else None
        if not isinstance(steps, list) or not (3 <= len(steps) <= 10):
            print('✗ %s: steps 要是 3–10 步的列表' % pid); continue
        check_steps(steps, b, bad)
        if bad: print('✗ %s: %s' % (pid, '；'.join(dict.fromkeys(bad))))
        else: ok += 1
    print('通过 %d / %d' % (ok, len(batch)))
    sys.exit(0 if ok == len(batch) else 1)
