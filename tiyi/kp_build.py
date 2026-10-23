"""🆕 新知识点, put together: walk each 题单 (NeetCode 150, 代码随想录, 接着刷 — each its own course, in the order the page lists
it) and, problem by problem, card by card (🍼 baby → 🧩 mini → 📘 sol → 🔀 v0 → v1 → 🏢 v2), find which knowledge points each card
uses — the Python 写法 read off its code (kp_syntax.py) and the methods/uses/tricks the taggers marked (tiyi/kp) — and which of
them the course has not shown before.
Writes tiyi/kp_out/<id>.json = {card: {"n": [[key, [lines]], …] (new here), "o": [key, …] (seen before)}} and tiyi/kp_dict.json =
{"pts": {key: {name, group, what, code, out, why}}, "first": {src: {key: [problem id, card]}}} for the page."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from common import page_data                                    # noqa: E402
from kp_syntax import SYNTAX, features                          # noqa: E402
from verify_kp import codes                                     # noqa: E402

CARDS = ['baby', 'mini', 'sol', 'v0', 'v1', 'v2']

def points():
    pts = {k: {'name': n, 'group': 'Python 写法'} for k, n in SYNTAX.items()}
    for f in ('kp_taxonomy.json', 'kp_new.json'):
        p = os.path.join(HERE, f)
        if os.path.exists(p):
            for x in json.load(open(p, encoding='utf-8')): pts[x['key']] = {'name': x['name'], 'group': x['group']}
    for k, v in pts.items():
        e = os.path.join(HERE, 'kp_ex', k + '.json')
        if os.path.exists(e):
            j = json.load(open(e, encoding='utf-8'))
            v.update({x: j[x] for x in ('what', 'code', 'out', 'why')})
    return pts

def course(data, src):
    cats, order = {}, []
    for p in data:
        if p['src'] != src: continue
        if p['cat'] not in cats: cats[p['cat']] = []; order.append(p['cat'])
        cats[p['cat']].append(p)
    return [p for c in order for p in cats[c]]

# KP_RELEASED=1 (before a release build): count only the 大厂真题 batches in zt/release.json, so 「第一次出现」 is right for
# the published page; run kp_build.py again without it afterwards for the work build
RELEASED = None
if os.environ.get('KP_RELEASED'):
    _root = os.path.dirname(HERE)
    RELEASED = set()
    for _b in json.load(open(os.path.join(_root, 'zt', 'release.json'), encoding='utf-8'))['batches']:
        RELEASED |= set(json.load(open(os.path.join(_root, 'zt', 'ids_%d.json' % _b), encoding='utf-8')))

def main():
    data, pts = page_data(), points()
    renames = {}
    f = os.path.join(HERE, 'kp_renames.json')                     # taggers' new keys merged into the list's own ones
    if os.path.exists(f): renames = json.load(open(f, encoding='utf-8'))
    os.makedirs(os.path.join(HERE, 'kp_out'), exist_ok=True)
    first, missing, stats = {}, set(), {}
    for src in ('nc', 'carl', 'ext', 'zt'):
        seen, first[src], nnew = set(), {}, []
        for p in course(data, src):
            f = os.path.join(HERE, 'kp', p['id'] + '.json')
            if src == 'zt' and not os.path.exists(f): continue     # a 大厂真题 batch whose cards are not all made yet
            if src == 'zt' and RELEASED is not None and p['id'] not in RELEASED: continue   # KP_RELEASED=1: only published batches
            tags = json.load(open(f, encoding='utf-8'))['cards'] if os.path.exists(f) else {}
            out = {}
            for card, code in codes(p['id']).items():
                use = []                                        # [key, lines] — the methods first, then the 写法
                for t in tags.get(card, []):
                    k = renames.get(t['k'], t['k'])
                    if k not in pts: missing.add(k); continue
                    if k not in [u[0] for u in use]: use.append([k, t['lines']])
                fs = features(code)                             # 'grid' is in both lists: one point, the tagger's lines win
                use += [[k, fs[k]] for k in SYNTAX if k in fs and k not in [u[0] for u in use]]
                new = [u for u in use if u[0] not in seen]
                out[card] = {'n': new, 'o': [u[0] for u in use if u[0] in seen]}
                for k, _ in new: first[src][k] = [p['id'], card]
                seen.update(u[0] for u in use)
                nnew.append(len(new))
            json.dump(out, open(os.path.join(HERE, 'kp_out', p['id'] + '.json'), 'w', encoding='utf-8'), ensure_ascii=False)
        stats[src] = (len(seen), sum(1 for x in nnew if x), len(nnew))
    used = {k for s in first.values() for k in s}
    json.dump({'pts': {k: v for k, v in pts.items() if k in used}, 'first': first},
              open(os.path.join(HERE, 'kp_dict.json'), 'w', encoding='utf-8'), ensure_ascii=False)
    for src, (n, withnew, cards) in stats.items():
        print('%-4s %d knowledge points | cards with something new: %d of %d' % (src, n, withnew, cards))
    noex = sorted(k for k in used if 'what' not in pts[k])
    print('points used: %d | without an explanation yet: %d %s' % (len(used), len(noex), noex[:12]))
    if missing: print('tags not in the list (merge them):', sorted(missing)[:20])

if __name__ == '__main__':
    main()
