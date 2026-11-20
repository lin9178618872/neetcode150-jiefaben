"""v194 the extra checks of the 困难题 key-line wave: the card practises its TARGET ★ line (link.lines has it) and the okey file
names the card line(s) that are that key sentence (tiyi/okey.json later: {id: {lv: {l: card lines, o: [target line]}}})."""
import difflib, json, os, re
nz = lambda s: re.sub(r'\s+', '', s or '')
def target_errs(it, e, okey):
    k, t = it['target']; errs = []
    from make_simp_batches import bad_kinds          # STANDING: no one-line tricks on the ladder cards
    bk = bad_kinds(e.get('code') or '')
    if bk: errs.append('不要用一行塞好几件事的写法（%s）——拆成普通的 for / if / append 几行' % '、'.join(bk))
    if k not in ((e.get('link') or {}).get('lines') or []): errs.append('link.lines 要包含原题第 %d 行（要练的关键句 `%s`）' % (k, t))
    cl = (e.get('code') or '').split('\n')
    ls = okey.get(it['id']) if isinstance(okey, dict) else None
    if not (isinstance(ls, list) and ls and all(isinstance(x, int) and 1 < x <= len(cl) and cl[x - 1].strip() for x in ls)):
        errs.append('okey 文件里要写 "%s": [卡片代码里就是关键句的那一行的行号，def 那行算第 1 行]' % it['id'])
    else:
        best = max(difflib.SequenceMatcher(None, nz(cl[x - 1]), nz(t)).ratio() for x in ls)
        if best < 0.35: errs.append('okey 写的那一行（%s）看不出是原题的关键句 `%s`——卡片要真的练这一句' % (' / '.join(cl[x - 1].strip() for x in ls), t))
    return errs
def load_okey(path):
    try: return json.load(open(path, encoding='utf-8'))
    except Exception: return {}
