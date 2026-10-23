"""Check v127 🔗 网站上相似的题 of one batch: python verify_sim.py tiyi/in_sim/sim_N.json   (or ids)
tiyi/sim/<id>.json = {id, cards: {v0…v5: [{id: a site problem id, why}]}}: 0–3 per card, real site ids, not the problem itself,
no repeats in a card, at least 3 different ones over the six cards, why = 6–40 字 of Chinese."""
import json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
CJK = re.compile(r'[一-鿿]')
LVS = ['v0', 'v1', 'v2', 'v3', 'v4', 'v5']
SITE = {l.split(' | ')[0] for l in open(os.path.join(HERE, 'sim_site.txt'), encoding='utf-8') if l.strip()}

def new_lvs(pid):
    """v129: the 🧭 方向练习 cards a NeetCode 150 problem has (tiyi/vary6/<id>.json, skipped directions get none): v6, v7, …"""
    f = os.path.join(HERE, 'vary6', pid + '.json')
    n = sum(1 for v in json.load(open(f, encoding='utf-8'))['vars'] if 'skip' not in v) if os.path.exists(f) else 0
    u = os.path.join(HERE, 'up', pid + '.json')         # v136: and the ⬆️ 升级追问 cards (tiyi/up/<id>.json): u0, u1
    m = sum(1 for v in json.load(open(u, encoding='utf-8'))['ups'] if 'skip' not in v) if os.path.exists(u) else 0
    return ['v%d' % (6 + k) for k in range(n)] + ['u%d' % k for k in range(m)]

def check(pid):
    try: j = json.load(open(os.path.join(HERE, 'sim', pid + '.json'), encoding='utf-8'))
    except FileNotFoundError: return ['缺少文件 tiyi/sim/%s.json' % pid]
    except Exception as e: return ['文件读不出来：%s' % e]
    if not isinstance(j, dict) or j.get('id') != pid or not isinstance(j.get('cards'), dict): return ['要是 {"id": "%s", "cards": {…}}' % pid]
    want = LVS + new_lvs(pid)
    if sorted(j['cards']) != sorted(want): return ['cards 要正好是 %s（现在 %s）' % ('、'.join(want), '、'.join(sorted(j['cards'])))]
    bad, allids = [], set()
    for lv in want:
        xs = j['cards'][lv]
        if not isinstance(xs, list) or len(xs) > 3: bad.append('卡 %s 要是 0–3 道题的列表' % lv); continue
        seen = set()
        for x in xs:
            if not isinstance(x, dict) or set(x) != {'id', 'why'}: bad.append('卡 %s 的每一项要是 {"id", "why"}' % lv); continue
            i, w = x['id'], x['why']
            if i not in SITE: bad.append('卡 %s：「%s」不是网站上的题（看 tiyi/sim_site.txt 第一列）' % (lv, i))
            if i == pid: bad.append('卡 %s：不能写这道题自己' % lv)
            if i in seen: bad.append('卡 %s：「%s」重复了' % (lv, i))
            seen.add(i); allids.add(i)
            if not (isinstance(w, str) and 6 <= len(w) <= 40 and len(CJK.findall(w)) >= 5): bad.append('卡 %s：「%s」的 why 要 6–40 字中文' % (lv, i))
    if len(allids) < 3: bad.append('这些卡加起来至少要有 3 道不同的相似题（现在 %d 道）' % len(allids))
    return bad

if __name__ == '__main__':
    batch = []
    for a in sys.argv[1:]: batch += json.load(open(a, encoding='utf-8')) if a.endswith('.json') else [{'id': a}]
    ok = 0
    for b in batch:
        e = check(b['id'])
        if e: print('✗ %s: %s' % (b['id'], '；'.join(dict.fromkeys(e))))
        else: ok += 1
    print('通过 %d / %d' % (ok, len(batch)))
    sys.exit(0 if ok == len(batch) else 1)
