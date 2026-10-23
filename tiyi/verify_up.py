"""Check v136 ⬆️ 升级追问 of one batch: python verify_up.py tiyi/in_up/up_N.json   (or ids)
tiyi/up/<id>.json = {id, ups: [{from: "vN", q, talk, why, s2, en, nick, + every field of a 🔀 variant} | {from, skip}]}, one per ⭐ card
that is not a 🏢 one (make_up_batches.parents), in that order; tiyi/up_check/<id>.json = {id, ups: [{brute, gen} | {nocheck} |
{skip: true}]}. Each card is checked exactly like a 🧭 方向练习 card (verify_vary6.card), against every card the problem has."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import verify_vary as V                                     # noqa: E402
from verify_vary6 import card, CJK                          # noqa: E402
from make_up_batches import parents                         # noqa: E402
MAX_SKIP = 1

def check(pid, data):
    try:
        j = json.load(open(os.path.join(HERE, 'up', pid + '.json'), encoding='utf-8'))
        c = json.load(open(os.path.join(HERE, 'up_check', pid + '.json'), encoding='utf-8'))
    except FileNotFoundError as e: return ['缺少文件 %s' % os.path.relpath(e.filename, HERE)]
    except Exception as e: return ['文件读不出来：%s' % e]
    p = data[pid]; want = ['v%d' % k for k, _ in parents(p)]
    if not isinstance(j, dict) or set(j) != {'id', 'ups'} or j.get('id') != pid or not isinstance(j['ups'], list):
        return ['tiyi/up/%s.json 要是 {"id": "%s", "ups": […]}' % (pid, pid)]
    got = [v.get('from') if isinstance(v, dict) else None for v in j['ups']]
    if got != want: return ['ups 要正好按顺序写 %s 各一张（现在是 %s）' % (want, got)]
    if not isinstance(c, dict) or c.get('id') != pid or not isinstance(c.get('ups'), list) or len(c['ups']) != len(want):
        return ['tiyi/up_check/%s.json 要是 {"id": "%s", "ups": [每张卡一个对拍]}' % (pid, pid)]
    s = V.main_solution(p); java = s['l'] != 'py'
    cards = [x for x in [p.get('baby'), p.get('mini'), p.get('mid')] + (p.get('vary') or []) if x]
    bad, skips = [], 0
    for v0, chk in zip(j['ups'], c['ups']):
        tag = '从 %s 升级的卡' % v0.get('from')
        if set(v0) == {'from', 'skip'}:
            skips += 1
            if not (isinstance(v0['skip'], str) and len(CJK.findall(v0['skip'])) >= 10): bad.append('%s 的 skip 要写清楚为什么出不成一道能运行、能判对错的题（至少 10 个字）' % tag)
            if chk != {'skip': True}: bad.append('%s 跳过了，up_check 里对应的要写 {"skip": true}' % tag)
            continue
        if not isinstance(chk, dict): bad.append('%s 的对拍要是一个对象' % tag); continue
        v1 = dict(v0); v1.pop('from', None)
        cards.append(card(pid, p, s, java, v1, chk, tag, cards, bad))
    if skips > MAX_SKIP: bad.append('最多跳过 %d 张（现在 %d 张）：想办法出成一道能运行的题' % (MAX_SKIP, skips))
    return bad

if __name__ == '__main__':
    from common import page_data
    data = {p['id']: p for p in page_data()}
    batch = []
    for a in sys.argv[1:]: batch += json.load(open(a, encoding='utf-8')) if a.endswith('.json') else [{'id': a}]
    ok = 0
    for b in batch:
        e = check(b['id'], data)
        if e: print('✗ %s: %s' % (b['id'], '；'.join(dict.fromkeys(e))))
        else: ok += 1
    print('通过 %d / %d' % (ok, len(batch)))
    sys.exit(0 if ok == len(batch) else 1)
