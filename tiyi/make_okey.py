"""v189 ⭐ 原题关键句 on the cards (the user: 「请你把宝宝题，过渡题刚好那一句是原题的关键句高亮标记出来」). For every 🍼 宝宝题 / 🍼 宝宝题 2 /
🌉 过渡题 whose link.lines include a ★ key line of the shown solution (make_step2_batches.stars), the card answer line(s) that ARE that
key sentence. Lines whose text matches the ★ line (difflib ≥ 0.8, spaces ignored) are taken at once (tiyi/okey_auto.json); the rest
(other names: root[1] for root.left …) go to agents: tiyi/in_okey/k_N.txt + k_N.json → k_N_out.json {id: {lv: [card lines]}}.
python make_okey.py            → okey_auto.json + batches
python make_okey.py merge      → tiyi/okey.json {id: {lv: {l: [card lines], o: [★ lines of the original]}}} (build.rb puts it on the card)"""
import difflib, glob, json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from common import page_data
from make_step2_batches import shown_sol, stars

LVS = {'baby': '🍼 宝宝题', 'bb2': '🍼 宝宝题 2', 'brg': '🌉 过渡题'}
nz = lambda l: re.sub(r'\s+', '', l)

def card(p, lv):
    if lv == 'baby': return p.get('baby')
    f = os.path.join(HERE, lv, p['id'] + '.json')
    return json.load(open(f, encoding='utf-8')) if os.path.exists(f) else None

def cards():
    for p in page_data():
        if p['src'] not in ('nc', 'carl', 'ext'): continue
        s = shown_sol(p)['c']; star = stars(p, s)
        for lv in LVS:
            m = card(p, lv)
            if not m or not m.get('code'): continue
            ks = [x for x in ((m.get('link') or {}).get('lines') or []) if x in star]
            if ks: yield p, lv, m, s, star, ks

def ok_line(code, i):
    ls = code.split('\n')
    return isinstance(i, int) and 1 <= i <= len(ls) and ls[i - 1].strip() and not ls[i - 1].strip().startswith('def ')

def mini_cards():
    """🧩 热身小题 (v190): every ★ line of the solution the warm-up's 🔍 热身小题 ↔ 原题 table (m2s) maps some warm-up line to"""
    from evo_common import main_sol
    for p in page_data():
        if p['src'] not in ('nc', 'carl', 'ext'): continue
        m = p.get('mini') or {}
        f = os.path.join(HERE, 'mini2', p['id'] + '.json')
        if not m.get('code') or not os.path.exists(f): continue
        ms = main_sol(p)['c']
        if ms != shown_sol(p)['c']: continue          # the note quotes 我的解法's first tab
        star = stars(p, ms)
        rows = (json.load(open(f, encoding='utf-8')).get('m2s') or {}).get('rows') or []
        cand = {s: [r for r in rows if s in (r.get('s') or []) and r.get('m')] for s in star}
        cand = {s: v for s, v in cand.items() if v}
        if cand: yield p, m, ms, star, cand

def mini_main():
    """python make_okey.py mini → tiyi/okey_mini_auto.json + in_okey/n_N batches; mini check N; mini merge (into okey.json, lv mini)"""
    od = os.path.join(HERE, 'in_okey')
    if sys.argv[2:3] == ['check']:
        meta = json.load(open(os.path.join(od, 'n_%s.json' % sys.argv[3]), encoding='utf-8'))
        try: out = json.load(open(os.path.join(od, 'n_%s_out.json' % sys.argv[3]), encoding='utf-8'))
        except Exception as e: print('✗ 输出文件读不出来：', e); sys.exit(1)
        ok = 0
        for it in meta:
            v = out.get(it['id'])
            bad = [] if isinstance(v, dict) else ['没有写']
            for s in it['stars']:
                ls = (v or {}).get(str(s))
                if not isinstance(ls, list): bad.append('原题第 %d 行没有写（要一个行号列表，可以是 []）' % s)
                elif len(ls) > 3 or not all(ok_line(it['code'], i) for i in ls): bad.append('原题第 %d 行：行号不对或超过 3 行 %s' % (s, ls))
            if bad: print('✗', it['id'], '；'.join(bad[:4]))
            else: ok += 1
        print('通过 %d / %d' % (ok, len(meta))); sys.exit()
    if sys.argv[2:3] == ['merge']:
        auto = json.load(open(os.path.join(HERE, 'okey_mini_auto.json'), encoding='utf-8'))
        ag = {}
        for f in sorted(glob.glob(os.path.join(od, 'n_*_out.json'))): ag.update(json.load(open(f, encoding='utf-8')))
        okey = json.load(open(os.path.join(HERE, 'okey.json'), encoding='utf-8'))
        n = 0
        for p, m, ms, star, cand in mini_cards():
            got = {}
            for s, ls in (auto.get(p['id']) or {}).items(): got[int(s)] = ls
            for s, ls in (ag.get(p['id']) or {}).items(): got.setdefault(int(s), ls)
            got = {s: [i for i in ls if ok_line(m['code'], i)] for s, ls in got.items()}
            l = sorted({i for ls in got.values() for i in ls}); o = sorted(s for s, ls in got.items() if ls)
            okey.setdefault(p['id'], {}).pop('mini', None)
            if l: okey[p['id']]['mini'] = {'l': l, 'o': o}; n += 1
        json.dump(okey, open(os.path.join(HERE, 'okey.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
        print('okey.json: %d warm-ups marked' % n); sys.exit()
    auto, todo = {}, []
    for p, m, ms, star, cand in mini_cards():
        msl, ml = ms.split('\n'), m['code'].split('\n'); need = []
        for s in cand:
            t = nz(msl[s - 1])
            hits = [i for i, l in enumerate(ml, 1) if ok_line(m['code'], i) and difflib.SequenceMatcher(None, t, nz(l)).ratio() >= 0.8]
            if hits: auto.setdefault(p['id'], {})[str(s)] = hits
            else: need.append(s)
        if need: todo.append((p, m, msl, star, cand, need))
    json.dump(auto, open(os.path.join(HERE, 'okey_mini_auto.json'), 'w', encoding='utf-8'), ensure_ascii=False)
    num = lambda code: '\n'.join('%2d | %s' % (j, l) for j, l in enumerate(code.split('\n'), 1))
    per = int(os.environ.get('PER', 56)); k = 0
    for k, i in enumerate(range(0, len(todo), per), 1):
        txt, meta = [], []
        for p, m, msl, star, cand, need in todo[i:i + per]:
            txt.append('=== %s（🧩 热身小题「%s」）\n热身小题答案（行号）：\n```\n%s\n```\n要找的原题 ⭐ 关键句：\n%s\n\n' % (p['id'], m.get('title', ''), num(m['code']),
                '\n'.join('  原题第 %d 行：%s    （为什么关键：%s）\n    对照表说它对应热身小题第 %s 行（%s）' % (s, msl[s - 1].strip(), star[s],
                    '、'.join(str(x) for r in cand[s] for x in r['m']), '；'.join(r.get('why') or '一样' for r in cand[s])) for s in need)))
            meta.append({'id': p['id'], 'code': m['code'], 'stars': need})
        open(os.path.join(od, 'n_%d.txt' % k), 'w', encoding='utf-8').write(''.join(txt))
        json.dump(meta, open(os.path.join(od, 'n_%d.json' % k), 'w', encoding='utf-8'), ensure_ascii=False)
    print('auto star lines', sum(len(v) for v in auto.values()), '| agent batches', k, 'cards', len(todo), 'star lines', sum(len(x[5]) for x in todo))

if __name__ == '__main__':
    if sys.argv[1:2] == ['mini']: mini_main(); sys.exit()
    if sys.argv[1:2] == ['check']:          # python make_okey.py check N: the agent's k_N_out.json covers every card of k_N, valid lines
        meta = json.load(open(os.path.join(HERE, 'in_okey', 'k_%s.json' % sys.argv[2]), encoding='utf-8'))
        try: out = json.load(open(os.path.join(HERE, 'in_okey', 'k_%s_out.json' % sys.argv[2]), encoding='utf-8'))
        except Exception as e: print('✗ 输出文件读不出来：', e); sys.exit(1)
        ok = 0
        for it in meta:
            v = (out.get(it['id']) or {}).get(it['lv'])
            if not isinstance(v, list): print('✗', it['id'], it['lv'], '没有写（要写一个行号列表，可以是 []）'); continue
            badl = [i for i in v if not ok_line(it['code'], i)]
            if badl: print('✗', it['id'], it['lv'], '这些不是卡片答案里有代码的行（也不能是 def 那行）：', badl); continue
            if len(v) > 3: print('✗', it['id'], it['lv'], '最多 3 行'); continue
            ok += 1
        print('通过 %d / %d' % (ok, len(meta))); sys.exit()
    if sys.argv[1:] == ['merge']:
        auto = json.load(open(os.path.join(HERE, 'okey_auto.json'), encoding='utf-8'))
        ag = {}
        for f in sorted(glob.glob(os.path.join(HERE, 'in_okey', 'k_*_out.json'))):
            for pid, v in json.load(open(f, encoding='utf-8')).items(): ag.setdefault(pid, {}).update(v)
        out, n, bad = {}, 0, []
        for p, lv, m, s, star, ks in cards():
            ls = (auto.get(p['id']) or {}).get(lv)
            if ls is None: ls = (ag.get(p['id']) or {}).get(lv)
            if ls is None: bad.append('%s %s 没有结果' % (p['id'], lv)); continue
            if not all(ok_line(m['code'], i) for i in ls): bad.append('%s %s 行号不对 %s' % (p['id'], lv, ls)); continue
            if ls: out.setdefault(p['id'], {})[lv] = {'l': sorted(set(ls)), 'o': ks}; n += 1
        json.dump(out, open(os.path.join(HERE, 'okey.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
        print('okey.json: %d cards marked' % n, '| problems:', len(bad)); print('\n'.join(bad[:20]))
        sys.exit()
    auto, todo = {}, []
    for p, lv, m, s, star, ks in cards():
        sl, cl = s.split('\n'), m['code'].split('\n'); hits = set()
        for x in ks:
            t = nz(sl[x - 1])
            for i, c in enumerate(cl, 1):
                if ok_line(m['code'], i) and difflib.SequenceMatcher(None, t, nz(c)).ratio() >= 0.8: hits.add(i)
        if hits: auto.setdefault(p['id'], {})[lv] = sorted(hits)
        else: todo.append((p, lv, m, s, star, ks))
    json.dump(auto, open(os.path.join(HERE, 'okey_auto.json'), 'w', encoding='utf-8'), ensure_ascii=False)
    od = os.path.join(HERE, 'in_okey'); os.makedirs(od, exist_ok=True)
    per = int(os.environ.get('PER', 68)); k = 0
    num = lambda code: '\n'.join('%2d | %s' % (j, l) for j, l in enumerate(code.split('\n'), 1))
    for k, i in enumerate(range(0, len(todo), per), 1):
        txt, meta = [], []
        for p, lv, m, s, star, ks in todo[i:i + per]:
            sl = s.split('\n')
            txt.append('=== %s %s（%s「%s」）\n原题的 ⭐ 关键句：\n%s\n这张卡说它练原题哪一句：%s\n卡片答案（行号）：\n```\n%s\n```\n\n' % (
                p['id'], lv, LVS[lv], m.get('title', ''),
                '\n'.join('  原题第 %d 行：%s    （为什么关键：%s）' % (x, sl[x - 1].strip(), star[x]) for x in ks),
                (m.get('link') or {}).get('text', ''), num(m['code'])))
            meta.append({'id': p['id'], 'lv': lv, 'code': m['code'], 'o': ks})
        open(os.path.join(od, 'k_%d.txt' % k), 'w', encoding='utf-8').write(''.join(txt))
        json.dump(meta, open(os.path.join(od, 'k_%d.json' % k), 'w', encoding='utf-8'), ensure_ascii=False)
    print('auto', sum(len(v) for v in auto.values()), '| agent batches', k, 'cards', len(todo))
