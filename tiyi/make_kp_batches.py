"""Batches for 🆕 新知识点 tagging (tiyi/kp): every problem's six cards (🍼 宝宝题, 🧩 热身小题, 原题解法, 🔀 变式 1 / 2, 🏢 面试追问)
with their code and line numbers. Writes tiyi/in/kp_N.json (for verify_kp.py) and tiyi/in/kp_N.txt (for the tagger)."""
import json, os, sys
IN_DIR = os.environ.get('TIYI_IN') or os.path.join(os.path.dirname(os.path.abspath(__file__)), 'in')   # batches of one list can go elsewhere
os.makedirs(IN_DIR, exist_ok=True)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import HERE, page_data                            # noqa: E402
from verify_kp import codes                                   # noqa: E402
from verify_en import cards as zh_cards                       # noqa: E402
from make_b2m_batches import LIST                             # noqa: E402

NB = int(os.environ.get('TIYI_NB', 40))
SEEDS = {'two-integer-sum', 'duplicate-integer'}
NAMES = {'baby': '🍼 宝宝题', 'mini': '🧩 热身小题', 'sol': '📘 原题解法', 'v0': '🔀 变式 1', 'v1': '🔀 变式 2', 'v2': '🏢 大厂面试追问'}

if __name__ == '__main__':
    probs = [p for p in page_data() if p['id'] not in SEEDS]
    size = -(-len(probs) // NB)
    for b in range(NB):
        part = probs[b * size:(b + 1) * size]
        json.dump([{'id': p['id']} for p in part], open(os.path.join(IN_DIR, 'kp_%d.json' % (b + 1)), 'w'))
        out = []
        for p in part:
            cs, z = codes(p['id']), zh_cards(p['id'])
            out += ['=== ID: %s' % p['id'], '原题：%s · %s（%s）' % (LIST[p['src']], p['name'], p.get('cn') or '')]
            for name, code in cs.items():
                title = '' if name == 'sol' else '「%s」' % z[name]['title']
                out.append('[%s → "%s"] %s' % (NAMES[name], name, title))
                out += ['%4d | %s' % (i + 1, ln) for i, ln in enumerate(code.split('\n'))]
            out.append('')
        open(os.path.join(IN_DIR, 'kp_%d.txt' % (b + 1)), 'w', encoding='utf-8').write('\n'.join(out))
    print('problems', len(probs), '| batches', NB, 'of', size)
