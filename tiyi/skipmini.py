"""v184 💡 「热身小题要不要做」 (the user: 「好，加上热身小题可以跳过的提示吧」). For every problem with a ③ 🌉 过渡题: which lines of the
original (evo_common/make_step2_batches.shown_sol, no def / class / blank / comment lines, ≥ 4 characters) appear in the 过渡题 and
in the 🧩 热身小题 (difflib ratio ≥ 0.75 against any card line, spaces ignored). add = lines only the 热身小题 practises.
  tier 'skip'  add < 10 % of the original's lines → 可以跳过，直接写原题
  tier 'try'   10–30 %                               → 先试原题，卡住再做
  tier 'do'    ≥ 30 %                                → 建议先做
python skipmini.py → tiyi/skipmini.json {id: [tier, add, n]} (n = the original's counted lines); patch_skiphint.py reads it."""
import difflib, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from common import page_data
from make_step2_batches import shown_sol
from lenscan import lines, ld

def norm(l): return ''.join(l.split())

def real(code):
    return [norm(l) for l in lines(code) if not l.strip().startswith('def ') and len(norm(l)) >= 4]

def covered(card, orig):
    cl = real(card)
    return {i for i, o in enumerate(orig) if any(difflib.SequenceMatcher(None, o, c).ratio() >= 0.75 for c in cl)}

if __name__ == '__main__':
    out, tiers = {}, {}
    for p in page_data():
        brg = ld('brg', p['id']).get('code'); mini = (p.get('mini') or {}).get('code')
        if not (brg and mini): continue
        orig = real(shown_sol(p)['c']); n = len(orig)
        if not n: continue
        add = len(covered(mini, orig) - covered(brg, orig))
        f = add / n
        tier = 'skip' if f < 0.10 else 'try' if f < 0.30 else 'do'
        out[p['id']] = [tier, add, n]; tiers[tier] = tiers.get(tier, 0) + 1
    json.dump(out, open(os.path.join(HERE, 'skipmini.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    print('skipmini.json', len(out), tiers)
