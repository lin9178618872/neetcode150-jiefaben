"""v194 verify_hk_bb2.py in_hk/<name>.json — the rewritten ② 宝宝题 2 of a 困难题 (tiyi/bb2/<id>.json): the card checks of
verify_step2 (except 「longer than the baby」), at most max_lines, similarity to the original < 0.5 and to the ① 宝宝题 < 0.5, not the
①'s line, a NEW fn, not the old card, PLUS it practises its target ★ key line (hk_common) with okey in in_hk/<name>_okey.json, and
its 逻辑清单 line in bb2_logic/redo_<name>.json. Prints 通过 X / X."""
import difflib, json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import verify_step2 as vs
from hk_common import target_errs, load_okey
TAGS = {'count', 'loop', 'dict', 'best', 'table', 'stack', 'heap', 'split', 'back', 'case', 'ptr', 'rec', 'find'}
def lines(c): return [l.strip() for l in (c or '').split('\n') if l.strip() and not l.strip().startswith('#') and not l.strip().startswith('class ')]
sq = lambda s: re.sub(r'\s+', '', s)
body = lambda x: [l for l in lines(x) if not l.startswith('def ')]
if __name__ == '__main__':
    path = sys.argv[1]; name = os.path.splitext(os.path.basename(path))[0]
    items = json.load(open(path, encoding='utf-8'))
    lf = os.path.join(HERE, 'bb2_logic', 'redo_' + name + '.json')
    logic = json.load(open(lf, encoding='utf-8')) if os.path.exists(lf) else {}
    okey = load_okey(os.path.join(HERE, 'in_hk', name + '_okey.json'))
    ok = 0
    for it in items:
        try: e = json.load(open(os.path.join(HERE, 'bb2', it['id'] + '.json'), encoding='utf-8'))
        except Exception as x: print('✗', it['id'], x); continue
        errs = [x for x in vs.check(it, 'bb2', e, it['brg_code']) if not x.startswith('要比宝宝题多一步')]
        c = lines(e.get('code')); n = len(c)
        if n > it['max_lines']: errs.append('太长：最多 %d 行，现在 %d 行' % (it['max_lines'], n))
        sim = difflib.SequenceMatcher(None, '\n'.join(c), '\n'.join(lines(it['sol']))).ratio()
        if sim >= 0.5: errs.append('和原题的代码太像（相似度 %.2f，要小于 0.5）' % sim)
        if e.get('fn') == it['old_fn']: errs.append('函数名要换一个新的（不能再叫 %s）' % it['old_fn'])
        if vs.norm(e.get('code')) == vs.norm(it['old_code']): errs.append('还是旧的那张卡')
        bb = json.load(open(os.path.join(HERE, 'baby2', it['id'] + '.json'), encoding='utf-8'))
        sb = difflib.SequenceMatcher(None, '\n'.join(body(e.get('code'))), '\n'.join(body(bb.get('code')))).ratio()
        if sb >= 0.5: errs.append('和 🍼 宝宝题的代码太像（相似度 %.2f，要小于 0.5）——要练另一句关键句' % sb)
        sl = it['sol'].split('\n')
        lt = lambda x: {sl[i - 1].strip() for i in ((x.get('link') or {}).get('lines') or []) if 0 < i <= len(sl)}
        if lt(e) and lt(e) == lt(bb): errs.append('link.lines 和 🍼 宝宝题练的是原题同一行——要练另一行')
        errs += target_errs(it, e, okey)
        if it.get('avoid') and set((e.get('link') or {}).get('lines') or []) & set(it['avoid']):
            errs.append('link.lines 不要包含 ① 宝宝题已经练的原题第 %s 行' % '、'.join(map(str, it['avoid'])))
        v = logic.get(it['id'])
        if not (isinstance(v, list) and len(v) == 2 and v[0] in TAGS and isinstance(v[1], str) and 12 <= len(v[1]) <= 95 and v[1].endswith('。') and v[1].count('`') % 2 == 0):
            errs.append('逻辑清单 bb2_logic/redo_%s.json 里没有合格的 [种类, 一句话]' % name)
        else:
            for sn in re.findall(r'`([^`]+)`', v[1]):
                if sq(sn) not in sq(e.get('code') or ''): errs.append('逻辑清单那句话里的 `%s` 不在代码里' % sn); break
        if errs: print('✗', it['id'], '；'.join(errs[:8]))
        else: ok += 1; print('✓ %s %d 行 原题相似 %.2f 宝宝题相似 %.2f' % (it['id'], n, sim, sb))
    print('通过 %d / %d' % (ok, len(items)))
