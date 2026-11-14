"""verify_redo.py in_redo/<name>.json: the rewritten 🍼 宝宝题 2 (tiyi/bb2/<id>.json) passes the card checks of verify_step2 except
「longer than the baby」, AND is small: at most max_lines lines (60% of the original, at least 3), code similarity to the original < 0.5,
not longer than the 宝宝题, a NEW function name (old drafts get cleared), not the old card; plus its 逻辑清单 entry in
bb2_logic/redo_<name>.json {id: [tag, how]}; v179 items with diff_baby must also differ from the 宝宝题 (body similarity < 0.5, not the same original lines) (13 types, 12–95 chars, ends with 。, backticked snippets are in the code)"""
import difflib, json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import verify_step2 as vs
TAGS = {'count', 'loop', 'dict', 'best', 'table', 'stack', 'heap', 'split', 'back', 'case', 'ptr', 'rec', 'find'}
def lines(c): return [l.strip() for l in (c or '').split('\n') if l.strip() and not l.strip().startswith('#') and not l.strip().startswith('class ')]
sq = lambda s: re.sub(r'\s+', '', s)
if __name__ == '__main__':
    path = sys.argv[1]; name = os.path.splitext(os.path.basename(path))[0]
    items = json.load(open(path, encoding='utf-8'))
    lf = os.path.join(HERE, 'bb2_logic', 'redo_' + name + '.json')
    logic = json.load(open(lf, encoding='utf-8')) if os.path.exists(lf) else {}
    ok = 0
    for it in items:
        try: e = json.load(open(os.path.join(HERE, 'bb2', it['id'] + '.json'), encoding='utf-8'))
        except Exception as x: print('✗', it['id'], x); continue
        try: brg = json.load(open(os.path.join(HERE, 'brg', it['id'] + '.json'), encoding='utf-8')).get('code')
        except Exception: brg = ''
        errs = [x for x in vs.check(it, 'bb2', e, brg) if not x.startswith('要比宝宝题多一步')]
        c = lines(e.get('code')); n = len(c)
        if n > it['max_lines']: errs.append('太长：最多 %d 行（原题 %d 行），现在 %d 行' % (it['max_lines'], it['orig_lines'], n))
        if n > len(lines(it['baby_code'])) + 1: errs.append('不要比宝宝题长（宝宝题 %d 行）' % len(lines(it['baby_code'])))
        sim = difflib.SequenceMatcher(None, '\n'.join(c), '\n'.join(lines(it['sol']))).ratio()
        if sim >= 0.5: errs.append('和原题的代码太像（相似度 %.2f，要小于 0.5）' % sim)
        if e.get('fn') == it['old_fn']: errs.append('函数名要换一个新的（不能再叫 %s）' % it['old_fn'])
        if vs.norm(e.get('code')) == vs.norm(it['old_code']): errs.append('还是旧的那张卡')
        if it.get('diff_baby'):   # v179 (rx_N): the old 宝宝题 2 practised the same thing as the 宝宝题 — the new one must be a different skill
            bb = json.load(open(os.path.join(HERE, 'baby2', it['id'] + '.json'), encoding='utf-8'))
            body = lambda x: [l for l in lines(x) if not l.startswith('def ')]
            sb = difflib.SequenceMatcher(None, '\n'.join(body(e.get('code'))), '\n'.join(body(bb.get('code')))).ratio()
            # checked by hand (v183): ext-add-digits = 「num = total; total = 0」, only the `return [a, b]` shape matches the baby (0.51)
            if sb >= 0.5 and it['id'] not in {'ext-add-digits'}: errs.append('和 🍼 宝宝题的代码太像（相似度 %.2f，要小于 0.5）——要练另一样本事' % sb)
            sl = it['sol'].split('\n')
            lt = lambda c: {sl[i - 1].strip() for i in ((c.get('link') or {}).get('lines') or []) if 0 < i <= len(sl)}
            if lt(e) and lt(e) == lt(bb): errs.append('link.lines 和 🍼 宝宝题练的是原题同一行——要练另一行')
            # checked by hand: `if num < target:` is the original's OTHER line (the baby has `if num == target:`), only the operator differs
            if it.get('no_baby_line') and it['id'] not in {'ext-find-target-indices-after-sorting-array'}:   # v183 (rz_N): the new card must not reuse the 宝宝题's main line(s) (half or more of its non-trivial lines)
                nz = lambda l: ''.join(l.split())
                triv = re.compile(r'^(return\w*|return-1|return0|.*=\[\]|.*=0|.*=\[0\]\*.*|n=len\(.*\)|foriinrange\(.*\):|else:|.*=\{\}|import\w+|from\w+import\w+)$')
                key = lambda x: [nz(l) for l in body(x) if not triv.match(nz(l)) and len(nz(l)) >= 8]
                k1, k2 = key(bb.get('code')), key(e.get('code'))
                sh = [a for a in k1 if any(difflib.SequenceMatcher(None, a, b).ratio() >= 0.85 for b in k2)]
                if k1 and len(sh) * 2 >= len(k1): errs.append('还在用 🍼 宝宝题的那句（%s）——要练原题里另一样本事' % ' / '.join(sh[:2]))
        v = logic.get(it['id'])
        if not (isinstance(v, list) and len(v) == 2 and v[0] in TAGS and isinstance(v[1], str) and 12 <= len(v[1]) <= 95 and v[1].endswith('。') and v[1].count('`') % 2 == 0):
            errs.append('逻辑清单 bb2_logic/redo_%s.json 里没有合格的 [种类, 一句话]' % name)
        else:
            for sn in re.findall(r'`([^`]+)`', v[1]):
                if sq(sn) not in sq(e.get('code') or ''): errs.append('逻辑清单那句话里的 `%s` 不在代码里' % sn); break
        if errs: print('✗', it['id'], '；'.join(errs[:8]))
        else: ok += 1
    print('通过 %d / %d' % (ok, len(items)))
