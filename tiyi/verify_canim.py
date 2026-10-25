"""v162 🎬 题目动画 on the cards (tiyi/make_canim_batches.py): tiyi/canim/<id>.json = {id, cards: {lv: [step, …]}}, each card's
steps checked exactly like a problem's 题意动画 (verify_anim.check_steps: format, the card's own example in the first two steps,
the answer = the card's output, no method spoilers). python verify_canim.py tiyi/in_canim/<name>.json → 通过 X / X (cards)"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from verify_anim import check_steps

if __name__ == '__main__':
    rows = []
    for a in sys.argv[1:]: rows += json.load(open(a, encoding='utf-8'))
    ok, files = 0, {}
    for b in rows:
        pid, lv = b['id'], b['lv']
        if pid not in files:
            f = os.path.join(HERE, 'canim', pid + '.json')
            try: files[pid] = json.load(open(f, encoding='utf-8'))
            except FileNotFoundError: files[pid] = None
            except Exception as e: files[pid] = 'JSON 读不出来 %s' % e
        j = files[pid]
        if j is None: print('✗ %s %s: 缺少 tiyi/canim/%s.json' % (pid, lv, pid)); continue
        if isinstance(j, str): print('✗ %s %s: %s' % (pid, lv, j)); continue
        if not isinstance(j, dict) or j.get('id') != pid or not isinstance(j.get('cards'), dict): print('✗ %s: 文件要是 {"id": "%s", "cards": {卡: [步骤…]}}' % (pid, pid)); continue
        steps = j['cards'].get(lv)
        if steps is None: print('✗ %s %s: 这张卡没写' % (pid, lv)); continue
        if not isinstance(steps, list) or not (3 <= len(steps) <= 10): print('✗ %s %s: 要是 3–10 步的列表' % (pid, lv)); continue
        bad = []
        check_steps(steps, b, bad)
        if bad: print('✗ %s %s: %s' % (pid, lv, '；'.join(dict.fromkeys(bad))))
        else: ok += 1
    want = {}
    for b in rows: want.setdefault(b['id'], set()).add(b['lv'])
    for pid, j in files.items():
        if isinstance(j, dict) and isinstance(j.get('cards'), dict):
            from make_canim_batches import cards
            from verify_why import prob
            extra = set(j['cards']) - {c[0] for c in cards(prob(pid))}
            if extra: print('✗ %s: 多了不要的卡 %s' % (pid, sorted(extra))); ok -= len(extra)
    print('通过 %d / %d' % (ok, len(rows)))
