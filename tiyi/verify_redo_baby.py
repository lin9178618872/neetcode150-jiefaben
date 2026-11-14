"""verify_redo_baby.py in_redo_baby/<name>.json — the rewritten 🍼 宝宝题 (tiyi/baby2/<id>.json) passes verify_baby2.check AND is small:
at most max_lines (50% of the original, at least 2), difflib similarity to the original < 0.5, a NEW fn, not the old card, not the 宝宝题 2;
with it: mini2/<id>.json — code unchanged, b2m rows valid against the NEW baby (verify_b2m.check, and one row keeps/changes a baby line),
baby_s2 rewritten; bb2/<id>.json — code unchanged, baby_bridge rewritten; cwhy cards.baby valid against the new code (verify_cwhy.check),
the other cwhy/canim cards unchanged; canim cards.baby valid for the new card's example (verify_anim.check_steps); the 逻辑清单 line in
baby_logic/redo_<name>.json {id: [tag, how]}. Prints 通过 X / X."""
import difflib, json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import verify_baby2, verify_b2m, verify_cwhy
from verify_baby2 import zh
from verify_anim import check_steps
from make_canim_batches import block as canim_block
from verify_why import prob
TAGS = {'count', 'loop', 'dict', 'best', 'table', 'stack', 'heap', 'split', 'back', 'case', 'ptr', 'rec', 'find'}
def lines(c): return [l.strip() for l in (c or '').split('\n') if l.strip() and not l.strip().startswith('#') and not l.strip().startswith('class ')]
norm = lambda s: re.sub(r'\s+', '', s or '')
J = lambda f: json.load(open(os.path.join(HERE, f), encoding='utf-8'))
if __name__ == '__main__':
    path = sys.argv[1]; name = os.path.splitext(os.path.basename(path))[0]
    lf = os.path.join(HERE, 'baby_logic', 'redo_' + name + '.json')
    logic = json.load(open(lf, encoding='utf-8')) if os.path.exists(lf) else {}
    ok = 0; items = json.load(open(path, encoding='utf-8'))
    for it in items:
        pid = it['id']
        try: e, m2, b2, cw, ca = J('baby2/%s.json' % pid), J('mini2/%s.json' % pid), J('bb2/%s.json' % pid), J('cwhy/%s.json' % pid), J('canim/%s.json' % pid)
        except Exception as x: print('✗', pid, x); continue
        errs = verify_baby2.check(it, e)
        c = lines(e.get('code')); n = len(c)
        if n > it['max_lines']: errs.append('太长：最多 %d 行（原题 %d 行），现在 %d 行' % (it['max_lines'], it['orig_lines'], n))
        sim = difflib.SequenceMatcher(None, '\n'.join(c), '\n'.join(lines(it['sol']))).ratio()
        if sim >= 0.5: errs.append('和原题的代码太像（相似度 %.2f，要小于 0.5）' % sim)
        if e.get('fn') == it['old_fn']: errs.append('函数名要换一个新的（不能再叫 %s）' % it['old_fn'])
        if norm(e.get('code')) == norm(it['old_code']): errs.append('还是旧的那张宝宝题')
        if norm(e.get('code')) == norm(it['bb2_code']): errs.append('和宝宝题 2 一模一样')
        body = lambda x: [l for l in lines(x) if not l.startswith('def ')]
        sb = difflib.SequenceMatcher(None, '\n'.join(body(e.get('code'))), '\n'.join(body(it['bb2_code']))).ratio()
        if sb >= 0.5: errs.append('和 🍼 宝宝题 2 的代码太像（相似度 %.2f，要小于 0.5）——两张卡要练不同的本事' % sb)   # v181
        # 🧩 mini2: code kept, b2m against the new baby, baby_s2 new
        old_m2 = J(it.get('bak', 'baby_old_v176') + '/mini2__%s.json' % pid)
        if {k: v for k, v in m2.items() if k not in ('b2m', 'baby_s2')} != {k: v for k, v in old_m2.items() if k not in ('b2m', 'baby_s2')}:
            errs.append('mini2 里只能改 b2m 和 baby_s2')
        rows = (m2.get('b2m') or {}).get('rows')
        errs += ['b2m：' + x for x in verify_b2m.check(pid, j={'id': pid, 'rows': rows}, b=e, m=m2)][:3]
        if not any(isinstance(r, dict) and r.get('b') and r.get('m') for r in rows or []): errs.append('b2m 里至少要有一行把宝宝题的代码留下来或改一改（b 和 m 都有行号）')
        zh(errs, 'mini2 baby_s2', m2.get('baby_s2'), 20, 260)
        if (m2.get('baby_s2') or '').strip() == it['s2_old'].strip(): errs.append('mini2 的 baby_s2（总结）要改成从新宝宝题讲起')
        # 🍼 2: code kept, baby_bridge new
        if norm(b2.get('code')) != norm(it['bb2_code']): errs.append('宝宝题 2 的代码不要改')
        zh(errs, 'bb2 baby_bridge', b2.get('baby_bridge'), 15, 220)
        if (b2.get('baby_bridge') or '').strip() == it['bb2_bb_old'].strip(): errs.append('宝宝题 2 的 baby_bridge 要改成从新宝宝题讲起')
        # 🤔 cwhy baby against the new code; other cards untouched
        old_cw, old_ca = J(it.get('bak', 'baby_old_v176') + '/cwhy__%s.json' % pid), J(it.get('bak', 'baby_old_v176') + '/canim__%s.json' % pid)
        verify_cwhy.card = lambda p, lv, _e=e: _e if lv == 'baby' else None
        cwb = (cw.get('cards') or {}).get('baby')
        errs += ['🤔：' + x for x in verify_cwhy.check(pid, 'baby', cwb)][:3]
        if cwb == old_cw['cards'].get('baby'): errs.append('🤔 cwhy 的 baby 还是旧的')
        if {k: v for k, v in cw['cards'].items() if k != 'baby'} != {k: v for k, v in old_cw['cards'].items() if k != 'baby'}: errs.append('🤔 cwhy 只能改 baby')
        # 🎬 canim baby for the new card's example
        steps = (ca.get('cards') or {}).get('baby'); bad = []
        if not isinstance(steps, list) or not (3 <= len(steps) <= 10): bad.append('要是 3–10 步的列表')
        else: check_steps(steps, canim_block(prob(pid), 'baby', '宝宝题', e)[1], bad)
        errs += ['🎬：' + x for x in dict.fromkeys(bad)][:3]
        if steps == old_ca['cards'].get('baby'): errs.append('🎬 canim 的 baby 还是旧的')
        if {k: v for k, v in ca['cards'].items() if k != 'baby'} != {k: v for k, v in old_ca['cards'].items() if k != 'baby'}: errs.append('🎬 canim 只能改 baby')
        v = logic.get(pid)
        if not (isinstance(v, list) and len(v) == 2 and v[0] in TAGS and isinstance(v[1], str) and 12 <= len(v[1]) <= 95 and v[1].endswith('。') and v[1].count('`') % 2 == 0):
            errs.append('逻辑清单 baby_logic/redo_%s.json 里没有合格的 [种类, 一句话]' % name)
        else:
            for sn in re.findall(r'`([^`]+)`', v[1]):
                if norm(sn) not in norm(e.get('code')): errs.append('逻辑清单那句话里的 `%s` 不在代码里' % sn); break
        if errs: print('✗', pid, '；'.join(errs[:10]))
        else: ok += 1; print('✓ %s %d 行 相似度 %.2f' % (pid, n, sim))
    print('通过 %d / %d' % (ok, len(items)))
