"""Batches for 🔍 宝宝题 → 热身小题 (tiyi/b2m): both answers with line numbers, and a first draft of the rows made by
comparing the text of the lines (it often pairs the wrong lines: the writer checks and fixes it, then writes the notes).
Writes tiyi/in/b2m_N.json (for verify_b2m.py) and tiyi/in/b2m_N.txt (for the writer). Also b2m_draft(baby_code, mini_code)."""
import difflib, json, os, re, sys
IN_DIR = os.environ.get('TIYI_IN') or os.path.join(os.path.dirname(os.path.abspath(__file__)), 'in')   # batches of one list can go elsewhere
os.makedirs(IN_DIR, exist_ok=True)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import HERE, page_data                            # noqa: E402

NB = int(os.environ.get('TIYI_NB', 40))
LIST = {'nc': 'NeetCode 150', 'carl': '代码随想录', 'ext': '接着刷', 'zt': '大厂真题'}
SEEDS = {'duplicate-integer', 'two-integer-sum', 'count-number-of-islands'}     # the examples in README_b2m.md
TOK = re.compile(r'\w+|[^\w\s]')

def alike(a, b):
    return difflib.SequenceMatcher(None, TOK.findall(a), TOK.findall(b), autojunk=False).ratio()

def b2m_draft(bcode, mcode, bfn, mfn):
    """rows [{b, m}] in the order of the 热身小题 answer: equal lines side by side, the most alike lines paired as changed,
    the rest new (热身小题) or gone (宝宝题)"""
    bl, ml = bcode.split('\n'), mcode.split('\n')
    bi = [i + 1 for i, l in enumerate(bl) if l.strip()]
    mi = [i + 1 for i, l in enumerate(ml) if l.strip()]
    pair = {}                                                # mini line → baby line
    sm = difflib.SequenceMatcher(None, [bl[n - 1].strip() for n in bi], [ml[n - 1].strip() for n in mi], autojunk=False)
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == 'equal':
            for k in range(i2 - i1): pair[mi[j1 + k]] = bi[i1 + k]
            continue
        at = i1
        for j in range(j1, j2):
            best, score = None, 0.5
            for i in range(at, i2):
                r = alike(bl[bi[i] - 1].strip(), ml[mi[j] - 1].strip())
                if r > score: best, score = i, r
            if best is not None: pair[mi[j]] = bi[best]; at = best + 1
    bdef = next((n for n in bi if re.match(r'def\s+' + re.escape(bfn) + r'\s*\(', bl[n - 1])), None)
    mdef = next((n for n in mi if re.match(r'def\s+' + re.escape(mfn) + r'\s*\(', ml[n - 1])), None)
    if bdef and mdef:
        for k in [k for k, v in pair.items() if v == bdef]: del pair[k]
        pair[mdef] = bdef
    rows = []
    for n in mi:
        if n in pair: rows.append({'b': [pair[n]], 'm': [n]})
        elif rows and not rows[-1]['b'] and rows[-1]['m'] and len(rows[-1]['m']) < 4: rows[-1]['m'].append(n)
        else: rows.append({'b': [], 'm': [n]})
    used = set(pair.values())
    for g in [n for n in bi if n not in used]:              # a line the 热身小题 does not keep: after the row of the baby line before it
        at = 0
        for k, r in enumerate(rows):
            if r['b'] and max(r['b']) < g: at = k + 1
        rows.insert(at, {'b': [g], 'm': []})
    return rows

if __name__ == '__main__':
    rows = []
    for p in page_data():
        if p['id'] in SEEDS: continue
        rows.append(p)
    size = -(-len(rows) // NB)
    for b in range(NB):
        part = rows[b * size:(b + 1) * size]
        json.dump([{'id': p['id']} for p in part], open(os.path.join(IN_DIR, 'b2m_%d.json' % (b + 1)), 'w', encoding='utf-8'))
        out = []
        for p in part:
            bb = json.load(open(os.path.join(HERE, 'baby', p['id'] + '.json'), encoding='utf-8'))
            m = json.load(open(os.path.join(HERE, 'mini', p['id'] + '.json'), encoding='utf-8'))
            out += ['=== ID: %s' % p['id'], '原题：%s · %s（%s）' % (LIST[p['src']], p['name'], p.get('cn') or ''),
                    '🍼 宝宝题「%s」：%s' % (bb['title'], bb['ask']),
                    '🧩 热身小题「%s」：%s' % (m['title'], m['ask']),
                    '页面上已有的一句话「宝宝题怎么用到热身小题」：' + bb['bridge'],
                    '宝宝题的答案（%d 行）：' % len(bb['code'].split('\n'))]
            out += ['%3d | %s' % (i + 1, ln) for i, ln in enumerate(bb['code'].split('\n'))]
            out.append('热身小题的答案（%d 行）：' % len(m['code'].split('\n')))
            out += ['%3d | %s' % (i + 1, ln) for i, ln in enumerate(m['code'].split('\n'))]
            out.append('自动配的草稿（只是看字像不像配出来的，常常配错，要你自己检查改正，再写 why）：')
            out.append(json.dumps(b2m_draft(bb['code'], m['code'], bb['fn'], m['fn']), ensure_ascii=False))
            out.append('')
        open(os.path.join(IN_DIR, 'b2m_%d.txt' % (b + 1)), 'w', encoding='utf-8').write('\n'.join(out))
    print('problems', len(rows), '| batches', NB, 'of', size)
