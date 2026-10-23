"""Batches for the explanations of 🆕 新知识点 (tiyi/kp_ex): every Python 写法 (kp_syntax.SYNTAX) and every method/use/trick
(kp_taxonomy.json, plus kp_new.json once the taggers' new ones are merged) that has no explanation yet.
python make_kpex_batches.py [prefix] [batches] → tiyi/in/<prefix>_N.json + .txt (default kpex, 8)."""
import json, os, sys
IN_DIR = os.environ.get('TIYI_IN') or os.path.join(os.path.dirname(os.path.abspath(__file__)), 'in')   # batches of one list can go elsewhere
os.makedirs(IN_DIR, exist_ok=True)
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from kp_syntax import SYNTAX                                   # noqa: E402

def all_points():
    pts = [{'key': k, 'group': 'Python 写法', 'name': n, 'tip': ''} for k, n in SYNTAX.items()]
    pts += json.load(open(os.path.join(HERE, 'kp_taxonomy.json'), encoding='utf-8'))
    f = os.path.join(HERE, 'kp_new.json')
    if os.path.exists(f): pts += json.load(open(f, encoding='utf-8'))
    return list({p['key']: p for p in pts}.values())             # a key in two lists ('grid') is one point; the later one names it

if __name__ == '__main__':
    prefix = sys.argv[1] if len(sys.argv) > 1 else 'kpex'
    nb = int(sys.argv[2]) if len(sys.argv) > 2 else 8
    todo = [p for p in all_points() if not os.path.exists(os.path.join(HERE, 'kp_ex', p['key'] + '.json'))]
    size = -(-len(todo) // nb)
    for b in range(nb):
        part = todo[b * size:(b + 1) * size]
        if not part: break
        json.dump([{'key': p['key']} for p in part], open(os.path.join(IN_DIR, '%s_%d.json' % (prefix, b + 1)), 'w'))
        lines = []
        for p in part:
            lines.append('=== key: %s' % p['key'])
            lines.append('类别：%s' % p['group'])
            lines.append('中文名：%s' % p['name'])
            if p['tip']: lines.append('说明：%s' % p['tip'])
            lines.append('')
        open(os.path.join(IN_DIR, '%s_%d.txt' % (prefix, b + 1)), 'w', encoding='utf-8').write('\n'.join(lines))
    print('to write', len(todo), '| batches', min(nb, -(-len(todo) // size) if size else 0), 'of', size)
