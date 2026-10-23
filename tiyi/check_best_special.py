"""v145: 🏆 answers no generic runner can compare, each checked on 300 random inputs by what the answer must be:
next pointers (116 / 117), the intersection node (160, same object), deep copies (138 random list, 133 clone graph),
round trips (297 serialize, 271 encode / decode), and 5 longest palindromic substring (a palindrome as long as the reference's)."""
import json, os, random, sys
from collections import deque
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(HERE), 'pyrun'))
import harness

class N:   # LeetCode's Node for the next-pointer, random-list and graph problems
    def __init__(self, val=0, left=None, right=None, next=None, random=None, neighbors=None):
        self.val, self.left, self.right, self.next, self.random = val, left, right, next, random
        self.neighbors = neighbors if neighbors is not None else []

def load(pid):
    e = json.load(open(os.path.join(HERE, 'best', pid + '.json'), encoding='utf-8'))
    ns = harness.namespace(); ns['Node'] = N
    exec(compile(e['code'], '<best>', 'exec'), ns)
    return e, ns

def tree(vals, cls):
    if not vals or vals[0] is None: return None
    root = cls(vals[0]); q, i = deque([root]), 1
    while q and i < len(vals):
        n = q.popleft()
        for side in ('left', 'right'):
            if i < len(vals):
                if vals[i] is not None: c = cls(vals[i]); setattr(n, side, c); q.append(c)
                i += 1
    return root

def rand_tree(rng, perfect=False):
    if perfect:
        d = rng.randint(0, 4); return [rng.randint(-50, 50) for _ in range(2 ** d - 1)] if d else []
    n = rng.randint(0, 15); return [rng.randint(-50, 50) if rng.random() < .8 or i == 0 else None for i in range(n)]

def check_next(pid, perfect, rng):
    e, ns = load(pid)
    vals = rand_tree(rng, perfect); root = tree(vals, N)
    out = ns['Solution']().connect(root)
    q, lvl = ([root] if root else []), []
    while q:   # every level linked left to right, the last one to None
        for a, b in zip(q, q[1:] + [None]):
            if a.next is not b: return 'level %s wrong' % [x.val for x in q]
        q = [c for x in q for c in (x.left, x.right) if c]
    return None if out is root else 'did not return root'

def check_intersect(rng):
    e, ns = load('carl-intersection-of-two-linked-lists')
    a = [harness.ListNode(rng.randint(1, 9)) for _ in range(rng.randint(0, 6))]
    b = [harness.ListNode(rng.randint(1, 9)) for _ in range(rng.randint(0, 6))]
    c = [harness.ListNode(rng.randint(1, 9)) for _ in range(rng.randint(0, 5))]
    for lst in (a + c, b + c):
        for x, y in zip(lst, lst[1:]): x.next = y
    if a and c: a[-1].next = c[0]
    if b and c: b[-1].next = c[0]
    ha, hb = (a + c or [None])[0], (b + c or [None])[0]
    got = ns['Solution']().getIntersectionNode(ha, hb)
    want = c[0] if c and ha and hb else None
    return None if got is want else 'got %s want %s' % (getattr(got, 'val', None), getattr(want, 'val', None))

def check_random_list(rng):
    e, ns = load('copy-linked-list-with-random-pointer')
    n = rng.randint(0, 8); nodes = [N(rng.randint(-9, 9)) for _ in range(n)]
    for i, x in enumerate(nodes):
        x.next = nodes[i + 1] if i + 1 < n else None
        x.random = rng.choice(nodes + [None]) if n else None
    head = nodes[0] if n else None
    cp = ns['Solution']().copyRandomList(head)
    olds, news, x = nodes, [], cp
    while x: news.append(x); x = x.next
    if len(news) != n: return 'length'
    for o, c in zip(olds, news):
        if c is o or c.val != o.val: return 'not a copy'
        if (o.random is None) != (c.random is None) or (o.random and news[olds.index(o.random)] is not c.random): return 'random wrong'
    return None

def check_graph(rng):
    e, ns = load('clone-graph')
    n = rng.randint(0, 7)
    if not n: return None if ns['Solution']().cloneGraph(None) is None else 'empty'
    nodes = [N(i + 1) for i in range(n)]
    for i in range(n):
        for j in range(i + 1, n):
            if rng.random() < .4 or j == i + 1: nodes[i].neighbors.append(nodes[j]); nodes[j].neighbors.append(nodes[i])
    cp = ns['Solution']().cloneGraph(nodes[0]); seen, q = {}, [cp]
    while q:
        x = q.pop()
        if x.val in seen: continue
        if any(x is o for o in nodes): return 'shares a node'
        seen[x.val] = sorted(y.val for y in x.neighbors); q += x.neighbors
    want = {o.val: sorted(y.val for y in o.neighbors) for o in nodes}
    return None if seen == want else 'shape differs'

def check_codec(rng):
    e, ns = load('serialize-and-deserialize-binary-tree')
    vals = rand_tree(rng); root = tree(vals, harness.TreeNode)
    c = ns['Codec']()
    back = c.deserialize(c.serialize(root))
    return None if harness.norm(back) == harness.norm(root) else 'round trip %s → %s' % (vals, harness.norm(back))

def check_strings(rng):
    e, ns = load('string-encode-and-decode')
    alpha = 'ab#1:,;\\ 中😀'
    strs = [''.join(rng.choice(alpha) for _ in range(rng.randint(0, 6))) for _ in range(rng.randint(0, 6))]
    s = ns['Solution'](); back = s.decode(s.encode(strs))
    return None if back == strs else 'round trip %r → %r' % (strs, back)

def check_palindrome(rng):
    e, ns = load('longest-palindromic-substring')
    s = ''.join(rng.choice('aab') for _ in range(rng.randint(1, 14)))
    got = ns['Solution']().longestPalindrome(s)
    best = max((s[i:j] for i in range(len(s)) for j in range(i + 1, len(s) + 1) if s[i:j] == s[i:j][::-1]), key=len)
    return None if got in s and got == got[::-1] and len(got) == len(best) else '%r → %r' % (s, got)

CHECKS = [('carl-populating-next-right-pointers-in-each-node', lambda r: check_next('carl-populating-next-right-pointers-in-each-node', True, r)),
          ('ext-populating-next-right-pointers-in-each-node-ii', lambda r: check_next('ext-populating-next-right-pointers-in-each-node-ii', False, r)),
          ('carl-intersection-of-two-linked-lists', check_intersect), ('copy-linked-list-with-random-pointer', check_random_list),
          ('clone-graph', check_graph), ('serialize-and-deserialize-binary-tree', check_codec),
          ('string-encode-and-decode', check_strings), ('longest-palindromic-substring', check_palindrome)]

if __name__ == '__main__':
    ok = 0
    for pid, f in CHECKS:
        bad = None
        for seed in range(300):
            try: bad = f(random.Random(seed))
            except Exception as x: bad = '%s: %s' % (type(x).__name__, x)
            if bad: bad = 'seed %d: %s' % (seed, bad); break
        print('✗' if bad else '✓', pid, bad or '300 组都对')
        ok += not bad
    print('ok %d / %d' % (ok, len(CHECKS)))
