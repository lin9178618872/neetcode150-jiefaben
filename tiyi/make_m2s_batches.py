"""Batches for 🔍 热身小题 → 原题 (tiyi/m2s): the 热身小题 answer and the original solution with line numbers (and the page's
explanation of every solution line), the page's 🪜 steps for context, and a first draft of the rows made by comparing the
text of the lines (it often pairs the wrong lines: the writer checks and fixes it, then writes the notes).
Writes tiyi/in/m2s_N.json (for verify_m2s.py) and tiyi/in/m2s_N.txt (for the writer); batches hold about the same number of lines."""
import difflib, json, os, re, sys
IN_DIR = os.environ.get('TIYI_IN') or os.path.join(os.path.dirname(os.path.abspath(__file__)), 'in')   # batches of one list can go elsewhere
os.makedirs(IN_DIR, exist_ok=True)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import HERE, page_data                            # noqa: E402
from evo_common import main_sol, need_lines                   # noqa: E402
from make_b2m_batches import alike, LIST                      # noqa: E402

NB = int(os.environ.get('TIYI_NB', 48))
SEEDS = {'duplicate-integer', 'two-integer-sum', 'count-number-of-islands'}     # the examples in README_m2s.md

def m2s_draft(mcode, scode, mfn):
    """rows [{m, s}] in the order of the solution's lines that count: equal lines side by side, the most alike lines paired as
    changed, the rest new (原题) or gone (热身小题)"""
    ml, sl = mcode.split('\n'), scode.split('\n')
    mi = [i + 1 for i, l in enumerate(ml) if l.strip()]
    si = need_lines(scode)
    pair = {}                                                # solution line → mini line
    sm = difflib.SequenceMatcher(None, [ml[n - 1].strip() for n in mi], [sl[n - 1].strip() for n in si], autojunk=False)
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == 'equal':
            for k in range(i2 - i1): pair[si[j1 + k]] = mi[i1 + k]
            continue
        at = i1
        for j in range(j1, j2):
            best, score = None, 0.5
            for i in range(at, i2):
                r = alike(ml[mi[i] - 1].strip(), sl[si[j] - 1].strip())
                if r > score: best, score = i, r
            if best is not None: pair[si[j]] = mi[best]; at = best + 1
    mdef = next((n for n in mi if re.match(r'def\s+' + re.escape(mfn) + r'\s*\(', ml[n - 1])), None)
    if mdef and mdef not in pair.values():
        defs = [n for n in si if sl[n - 1].strip().startswith(('def ', 'public ', 'private '))]
        free = [n for n in defs if n not in pair] or defs
        if free: pair[max(free, key=lambda n: alike(ml[mdef - 1].strip(), sl[n - 1].strip()))] = mdef
    rows = []
    for n in si:
        if n in pair: rows.append({'m': [pair[n]], 's': [n]})
        elif rows and not rows[-1]['m'] and rows[-1]['s'] and len(rows[-1]['s']) < 4: rows[-1]['s'].append(n)
        else: rows.append({'m': [], 's': [n]})
    used = set(pair.values())
    for g in [n for n in mi if n not in used]:              # a 热身小题 line the solution does not keep: after the row of the line before it
        at = 0
        for k, r in enumerate(rows):
            if r['m'] and max(r['m']) < g: at = k + 1
        rows.insert(at, {'m': [g], 's': []})
    return rows

def block(p):
    m = json.load(open(os.path.join(HERE, 'mini', p['id'] + '.json'), encoding='utf-8'))
    card = json.load(open(os.path.join(HERE, 'out', p['id'] + '.json'), encoding='utf-8'))
    s = main_sol(p)
    lines, ex = s['c'].split('\n'), s.get('ex') or []
    out = ['=== ID: %s' % p['id'], '原题：%s · %s（%s）' % (LIST[p['src']], p['name'], p.get('cn') or ''), '原题题意：' + card['one'],
           '🧩 热身小题「%s」：%s' % (m['title'], m['ask']), '页面上已有的一句话「怎么用到原题」：' + m['bridge'],
           '热身小题的答案（%d 行）：' % len(m['code'].split('\n'))]
    out += ['%3d | %s' % (i + 1, ln) for i, ln in enumerate(m['code'].split('\n'))]
    out.append('原题解法（%s，%d 行；「⟶」后面是页面上这一行的解析）：' % ('Python' if s['l'] == 'py' else 'Java', len(lines)))
    out += ['%3d | %s%s' % (i + 1, ln, ('    ⟶ ' + ex[i]) if i < len(ex) and ex[i] else '') for i, ln in enumerate(lines)]
    out.append('要分的行（每行正好分一次，按顺序）：' + ', '.join(str(x) for x in need_lines(s['c'])))
    e = os.path.join(HERE, 'evo', p['id'] + '.json')
    if os.path.exists(e):
        ev = json.load(open(e, encoding='utf-8'))
        out.append('页面上已有的 🪜「从热身小题一步一步变成原题」（参考它，你写的要和它说的对得上）：')
        out.append('  起点（和热身小题做的事一样的行 %s）：%s' % (ev['base'], ev['start']))
        for k, st in enumerate(ev['steps']):
            out.append('  第 %d 步「%s」（长出第 %s 行）：%s %s' % (k + 1, st['title'], st['lines'], st['why'], st['how']))
    out.append('自动配的草稿（只是看字像不像配出来的，常常配错，要你自己检查改正，再写 why）：')
    out.append(json.dumps(m2s_draft(m['code'], s['c'], m['fn']), ensure_ascii=False))
    out.append('')
    return out, len(need_lines(s['c']))

if __name__ == '__main__':
    probs = [p for p in page_data() if p['id'] not in SEEDS]
    blocks = [block(p) for p in probs]
    total = sum(n for _, n in blocks)
    target, b, cur, part, parts = total / NB, 0, 0, [], []
    for p, (txt, n) in zip(probs, blocks):
        part.append((p, txt)); cur += n
        if cur >= target * (len(parts) + 1) and len(parts) < NB - 1: parts.append(part); part = []
    if part: parts.append(part)
    for k, part in enumerate(parts):
        json.dump([{'id': p['id']} for p, _ in part], open(os.path.join(IN_DIR, 'm2s_%d.json' % (k + 1)), 'w', encoding='utf-8'))
        open(os.path.join(IN_DIR, 'm2s_%d.txt' % (k + 1)), 'w', encoding='utf-8').write('\n'.join(x for _, txt in part for x in txt))
    print('problems', len(probs), '| lines', total, '| batches', len(parts), '| problems per batch', min(len(x) for x in parts), '–', max(len(x) for x in parts))
