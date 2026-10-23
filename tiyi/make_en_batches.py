"""Batches for the English versions of the created problems (tiyi/en): for each problem, its five cards (🍼 宝宝题, 🧩 热身小题,
🔀 变式 1 / 2, 🏢 大厂面试追问) with the Chinese fields to translate and the card's code (the names in `backticks` come from it).
Writes tiyi/in/en_N.json (for verify_en.py) and tiyi/in/en_N.txt (for the translator); batches hold about the same amount of text."""
import json, os, sys
IN_DIR = os.environ.get('TIYI_IN') or os.path.join(os.path.dirname(os.path.abspath(__file__)), 'in')   # batches of one list can go elsewhere
os.makedirs(IN_DIR, exist_ok=True)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import HERE, page_data                            # noqa: E402
from verify_en import FIELDS, cards                           # noqa: E402
from make_b2m_batches import LIST                             # noqa: E402

NB = int(os.environ.get('TIYI_NB', 56))
SEEDS = {'two-integer-sum', 'duplicate-integer'}               # the examples in README_en.md
NAMES = {'baby': '🍼 宝宝题 → "baby"', 'mini': '🧩 热身小题 → "mini"', 'v0': '🔀 变式 1 → "vary"[0]', 'v1': '🔀 变式 2 → "vary"[1]', 'v2': '🏢 大厂面试追问 → "vary"[2]'}

def block(p):
    cs = cards(p['id'])
    out, n = ['=== ID: %s' % p['id'], '原题：%s · %s（%s）' % (LIST[p['src']], p['name'], p.get('cn') or '')], 0
    for name, keys in FIELDS.items():
        c = cs[name]
        out.append('[%s]' % NAMES[name])
        for k in keys:
            out.append('  %s: %s' % (k, c[k])); n += len(c[k])
        out.append('  code（只给你看，不用翻译）:')
        out += ['    ' + ln for ln in c['code'].split('\n')]
    out.append('')
    return out, n

if __name__ == '__main__':
    probs = [p for p in page_data() if p['id'] not in SEEDS]
    blocks = [block(p) for p in probs]
    total = sum(n for _, n in blocks)
    target, cur, part, parts = total / NB, 0, [], []
    for p, (txt, n) in zip(probs, blocks):
        part.append((p, txt)); cur += n
        if cur >= target * (len(parts) + 1) and len(parts) < NB - 1: parts.append(part); part = []
    if part: parts.append(part)
    for k, part in enumerate(parts):
        json.dump([{'id': p['id']} for p, _ in part], open(os.path.join(IN_DIR, 'en_%d.json' % (k + 1)), 'w', encoding='utf-8'))
        open(os.path.join(IN_DIR, 'en_%d.txt' % (k + 1)), 'w', encoding='utf-8').write('\n'.join(x for _, txt in part for x in txt))
    print('problems', len(probs), '| Chinese characters', total, '| batches', len(parts), '| problems per batch', min(len(x) for x in parts), '–', max(len(x) for x in parts))
