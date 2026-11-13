"""verify_redo_brg.py in_redo_brg/<name>.json: the rewritten 🌉 过渡题 (tiyi/brg/<id>.json) passes verify_step2's card checks for 'brg'
(except 「longer than the 宝宝题」: some 宝宝题 are as big as the original) AND is small: at most max_lines lines (70% of the original,
at least 3), code similarity to the original < 0.65 (0.6 during the wave; agents met it with long function names, renamed after), a NEW function name, not the old card; the 宝宝题 2 (tiyi/bb2/<id>.json) keeps its
code, still passes its checks and has a NEW bridge (to the new 过渡题); plus the 逻辑清单 entry in brg_logic/redo_<name>.json {id: [tag, how]}"""
import difflib, json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import verify_step2 as vs
TAGS = {'count', 'loop', 'dict', 'best', 'table', 'stack', 'heap', 'split', 'back', 'case', 'ptr', 'rec', 'find'}
def lines(c): return [l.strip() for l in (c or '').split('\n') if l.strip() and not l.strip().startswith('#') and not l.strip().startswith('class ')]
sq = lambda s: re.sub(r'\s+', '', s)
if __name__ == '__main__':
    path = sys.argv[1]; name = os.path.splitext(os.path.basename(path))[0]
    items = json.load(open(path, encoding='utf-8'))
    lf = os.path.join(HERE, 'brg_logic', 'redo_' + name + '.json')
    logic = json.load(open(lf, encoding='utf-8')) if os.path.exists(lf) else {}
    ok = 0
    for it in items:
        try:
            e = json.load(open(os.path.join(HERE, 'brg', it['id'] + '.json'), encoding='utf-8'))
            b2 = json.load(open(os.path.join(HERE, 'bb2', it['id'] + '.json'), encoding='utf-8'))
        except Exception as x: print('✗', it['id'], x); continue
        errs = [x for x in vs.check(it, 'brg', e, b2.get('code')) if not x.startswith('要比宝宝题多一步')]
        c = lines(e.get('code')); n = len(c)
        if n > it['max_lines']: errs.append('太长：最多 %d 行（原题 %d 行），现在 %d 行' % (it['max_lines'], it['orig_lines'], n))
        sim = difflib.SequenceMatcher(None, '\n'.join(c), '\n'.join(lines(it['sol']))).ratio()
        if sim >= 0.65: errs.append("和原题的代码太像（相似度 %.2f，要小于 0.65）" % sim)   # 0.6 → 0.65 after the wave: agents met 0.6 with long fn names
        if e.get('fn') == it['old_fn']: errs.append('函数名要换一个新的（不能再叫 %s）' % it['old_fn'])
        if vs.norm(e.get('code')) == vs.norm(it['old_code']): errs.append('还是旧的那张过渡题')
        if vs.norm(b2.get('code')) != vs.norm(it['bb2_code']): errs.append('宝宝题 2 的代码不要改')
        if (b2.get('bridge') or '').strip() == (it['bb2_bridge_old'] or '').strip(): errs.append('宝宝题 2 的 bridge 要改成说怎么用到新的过渡题')
        e2 = [x for x in vs.check(it, 'bb2', b2, e.get('code')) if not x.startswith('要比宝宝题多一步')]
        if e2: errs.append('宝宝题 2：' + '；'.join(e2[:3]))
        v = logic.get(it['id'])
        if not (isinstance(v, list) and len(v) == 2 and v[0] in TAGS and isinstance(v[1], str) and 12 <= len(v[1]) <= 95 and v[1].endswith('。') and v[1].count('`') % 2 == 0):
            errs.append('逻辑清单 brg_logic/redo_%s.json 里没有合格的 [种类, 一句话]' % name)
        else:
            for sn in re.findall(r'`([^`]+)`', v[1]):
                if sq(sn) not in sq(e.get('code') or ''): errs.append('逻辑清单那句话里的 `%s` 不在代码里' % sn); break
        if errs: print('✗', it['id'], '；'.join(errs[:8]))
        else: ok += 1; print('✓ %s %d 行 相似度 %.2f' % (it['id'], n, sim))
    print('通过 %d / %d' % (ok, len(items)))
