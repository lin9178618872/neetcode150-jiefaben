"""🆕 新知识点: merge the taggers' own new points (the "new" lists in tiyi/kp/*.json). Each tagger only saw its own batch, so the
same idea can come back under several keys. kp_renames.json ({new_key: key it is the same as}, written by hand) folds them
together — into another new key, a key of the list (kp_taxonomy.json) or a Python 写法 (kp_syntax.SYNTAX). Every new key
left over becomes one entry of kp_new.json [{key, group, name, tip}], named by the tagger who used it most (or by FIX below).
python kp_merge.py → writes kp_new.json, flattens kp_renames.json, prints what is left and how often each one is used."""
import collections, glob, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from kp_syntax import SYNTAX                                   # noqa: E402

GROUPS = ('数据结构的用法', '解题方法', '小技巧')
FIX = {                                                        # key: {name/tip/group} to use instead of the tagger's words
    'new_partition_cut': {'name': '两个有序数组一起切一刀'},      # not to be mixed up with new_cut_point 在每个位置切一刀
    'new_split_words': {'group': '小技巧'},
}

def main():
    defs, uses = collections.defaultdict(list), collections.Counter()
    for f in sorted(glob.glob(os.path.join(HERE, 'kp', '*.json'))):
        j = json.load(open(f, encoding='utf-8'))
        for x in j.get('new', []): defs[x['key']].append(x)
        for tags in j['cards'].values():
            for t in tags: uses[t['k']] += 1
    known = set(SYNTAX) | {x['key'] for x in json.load(open(os.path.join(HERE, 'kp_taxonomy.json'), encoding='utf-8'))}
    rf = os.path.join(HERE, 'kp_renames.json')
    ren = json.load(open(rf, encoding='utf-8')) if os.path.exists(rf) else {}
    def end(k, seen=()):
        if k in seen: sys.exit('a rename goes round in a circle: %s' % ' → '.join(seen + (k,)))
        return end(ren[k], seen + (k,)) if k in ren else k
    ren = {k: end(k) for k in ren}
    bad = {k: v for k, v in ren.items() if v not in known and (v not in defs or v in ren)}
    if bad: sys.exit('renamed to a key that is not a point: %s' % bad)
    unknown = sorted(k for k in uses if k not in known and k not in defs)
    if unknown: print('tags with no entry anywhere (fix by hand):', unknown)
    out = []
    for k, xs in defs.items():
        if k in ren or k in known: continue
        x = collections.Counter(json.dumps({f: y[f] for f in ('group', 'name', 'tip')}, ensure_ascii=False) for y in xs).most_common(1)[0][0]
        x = dict(json.loads(x), **FIX.get(k, {}))
        if x['group'] not in GROUPS: sys.exit('%s: group %s' % (k, x['group']))
        out.append(dict(key=k, **x))
    json.dump(out, open(os.path.join(HERE, 'kp_new.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    json.dump(dict(sorted(ren.items())), open(rf, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('taggers\' new keys: %d | folded into another: %d | new points kept: %d' % (len(defs), len(ren), len(out)))
    for x in sorted(out, key=lambda x: -uses[x['key']] - sum(uses[r] for r, v in ren.items() if v == x['key'])):
        n = uses[x['key']] + sum(uses[r] for r, v in ren.items() if v == x['key'])
        print('%-24s x%-3d %s | %s | %s' % (x['key'], n, x['group'][:2], x['name'], x['tip'][:44]))

if __name__ == '__main__':
    main()
