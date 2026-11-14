"""verify_redo_ztbaby.py in_redo_zt/rz_1.json — the rewritten 🍼 宝宝题 of a 🏢 大厂真题 problem (tiyi/baby/<id>.json) passes verify_baby.check
(runs the tests, explanations) AND is small: ≤ max_lines (50% of the original, at least 2), similarity to the original < 0.5, a NEW fn,
not the old card. Its parts are redone for the new code: en baby (verify_en.check), exwhy baby (one kid-level walk per first-2 tests,
25–260 chars, 「所以答案是 `<out>`」, no code words), sum2 b2m (60–220 chars, plain), vnick baby (a 1–6 汉字 nickname for every name the new
code assigns or takes), b2m rows (verify_b2m.check against the new baby and the 热身小题, one row with both b and m), kp cards.baby
({k in kp_taxonomy, lines in the code}); everything else in those files unchanged. Prints 通过 X / X."""
import ast, difflib, json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import verify_baby, verify_en, verify_b2m
from exwhy_common import pyrepr
TAX = {x['key'] for x in json.load(open(os.path.join(HERE, 'kp_taxonomy.json'), encoding='utf-8'))}
CJK = re.compile(r'[一-鿿]')
def lines(c): return [l.strip() for l in (c or '').split('\n') if l.strip() and not l.strip().startswith('#') and not l.strip().startswith('class ')]
norm = lambda s: re.sub(r'\s+', '', s or '')
J = lambda f: json.load(open(os.path.join(HERE, f), encoding='utf-8'))
def names(code):
    out = set()
    for n in ast.walk(ast.parse(code)):
        if isinstance(n, ast.arg): out.add(n.arg)
        elif isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store): out.add(n.id)
    return out
def plain_text(errs, where, s, lo, hi):
    if not isinstance(s, str) or not (lo <= len(s) <= hi): errs.append('%s 长度要 %d–%d（现在 %s）' % (where, lo, hi, len(s) if isinstance(s, str) else '没写')); return
    if '```' in s or re.search(r'\bdef |\bself\b|\breturn\b', s): errs.append(where + '：不要出现代码块 / def / self / return')
    if not CJK.search(s): errs.append(where + '：要用中文写')
if __name__ == '__main__':
    ok = 0; items = json.load(open(sys.argv[1], encoding='utf-8'))
    for it in items:
        pid = it['id']; errs = []
        try: e, en, ew, s2, vn, bm, kp, mi = [J('%s/%s.json' % (d, pid)) for d in ('baby', 'en', 'exwhy', 'sum2', 'vnick', 'b2m', 'kp', 'mini')]
        except Exception as x: print('✗', pid, x); continue
        old = {d: J('baby_old_v180z/%s__%s.json' % (d, pid)) for d in ('baby', 'en', 'exwhy', 'sum2', 'vnick', 'b2m', 'kp')}
        errs += verify_baby.check(pid)
        c = lines(e.get('code')); n = len(c)
        if n > it['max_lines']: errs.append('太长：最多 %d 行（原题 %d 行），现在 %d 行' % (it['max_lines'], it['orig_lines'], n))
        sim = difflib.SequenceMatcher(None, '\n'.join(c), '\n'.join(lines(it['sol']))).ratio()
        if sim >= 0.5: errs.append('和原题的代码太像（相似度 %.2f，要小于 0.5）' % sim)
        if e.get('fn') == it['old_fn']: errs.append('函数名要换一个新的（不能再叫 %s）' % it['old_fn'])
        if norm(e.get('code')) == norm(it['old_code']): errs.append('还是旧的那张宝宝题')
        # 🌐 en
        errs += ['en：' + x for x in verify_en.check(pid)][:3]
        if en.get('baby') == old['en'].get('baby'): errs.append('en 的 baby 还是旧的')
        if {k: v for k, v in en.items() if k != 'baby'} != {k: v for k, v in old['en'].items() if k != 'baby'}: errs.append('en 只能改 baby')
        # 🤔 exwhy: one walk per first-2 tests
        exs = (e.get('tests') or [])[:2]; got = ew.get('baby')
        if not isinstance(got, list) or len(got) != len(exs): errs.append('exwhy 的 baby 要是 %d 段讲解的列表' % len(exs))
        else:
            for k, (t, s) in enumerate(zip(exs, got)):
                ans = pyrepr(t['out']); plain_text(errs, 'exwhy 例子 %d' % (k + 1), s, 25, 260 + (len(ans) if len(ans) > 40 else 0))
                if isinstance(s, str) and len(ans) <= 120 and ('所以答案是 `%s`' % ans) not in s: errs.append('exwhy 例子 %d：要有「所以答案是 `%s`」' % (k + 1, ans))
        if {k: v for k, v in ew.items() if k != 'baby'} != {k: v for k, v in old['exwhy'].items() if k != 'baby'}: errs.append('exwhy 只能改 baby')
        # 📝 sum2 b2m
        plain_text(errs, 'sum2 b2m', s2.get('b2m'), 60, 220)
        if isinstance(s2.get('b2m'), str) and ('\n' in s2['b2m'] or re.search(r'第\s*\d+\s*行', s2['b2m'])): errs.append('sum2 b2m：不要换行、不要写「第 N 行」')
        if s2.get('b2m') == old['sum2'].get('b2m'): errs.append('sum2 的 b2m（总结）要改成从新宝宝题讲起')
        if {k: v for k, v in s2.items() if k != 'b2m'} != {k: v for k, v in old['sum2'].items() if k != 'b2m'}: errs.append('sum2 只能改 b2m')
        # 🧒 vnick
        vb = vn.get('baby')
        try: need = names(e.get('code') or '')
        except Exception: need = set()
        if not isinstance(vb, dict): errs.append('vnick 的 baby 要是 {名字: 小名}')
        else:
            miss = sorted(need - set(vb)); bad = [k for k, v in vb.items() if not (isinstance(v, str) and 1 <= len(v) <= 6 and CJK.search(v))]
            if miss: errs.append('vnick 的 baby 少了 %s' % ', '.join(miss))
            if bad: errs.append('vnick 小名要 1–6 个汉字：%s' % ', '.join(bad))
        if {k: v for k, v in vn.items() if k != 'baby'} != {k: v for k, v in old['vnick'].items() if k != 'baby'}: errs.append('vnick 只能改 baby')
        # 🔍 b2m
        errs += ['b2m：' + x for x in verify_b2m.check(pid, j=bm, b=e, m=mi)][:3]
        if not any(isinstance(r, dict) and r.get('b') and r.get('m') for r in bm.get('rows') or []): errs.append('b2m 里至少要有一行 b 和 m 都有')
        if bm == old['b2m']: errs.append('b2m 还是旧的')
        # 🆕 kp
        kb = (kp.get('cards') or {}).get('baby'); nl = len((e.get('code') or '').split('\n'))
        if not isinstance(kb, list) or not all(isinstance(x, dict) and x.get('k') in TAX and x.get('lines') and all(isinstance(l, int) and 1 <= l <= nl for l in x['lines']) for x in kb):
            errs.append('kp 的 cards.baby 要是 [{k: kp_taxonomy 里的点, lines: 新代码的行号}]（可以是空列表）')
        if {k: v for k, v in (kp.get('cards') or {}).items() if k != 'baby'} != {k: v for k, v in old['kp']['cards'].items() if k != 'baby'} or kp.get('new') != old['kp'].get('new'):
            errs.append('kp 只能改 cards.baby')
        if errs: print('✗', pid, '；'.join(errs[:10]))
        else: ok += 1; print('✓ %s %d 行 相似度 %.2f' % (pid, n, sim))
    print('通过 %d / %d' % (ok, len(items)))
