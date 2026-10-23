"""print some 🔍 comparisons as text: python show_b2m.py id [id …]"""
import json, sys, os
from verify_b2m import kind
HERE = os.path.dirname(os.path.abspath(__file__))
TAG = {'same': '一样', 'chg': '改了', 'new': '新加', 'gone': '拿掉'}
for pid in sys.argv[1:]:
    j = json.load(open(os.path.join(HERE, 'b2m', pid + '.json'), encoding='utf-8'))
    bl = json.load(open(os.path.join(HERE, 'baby', pid + '.json'), encoding='utf-8'))['code'].split('\n')
    ml = json.load(open(os.path.join(HERE, 'mini', pid + '.json'), encoding='utf-8'))['code'].split('\n')
    print('=====', pid)
    for r in j['rows']:
        k = kind(r, bl, ml)
        print('[%s] %s' % (TAG[k], r.get('why', '')))
        for n in r['b']: print('     🍼%2d | %s' % (n, bl[n - 1]))
        for n in r['m']: print('     🧩%2d | %s' % (n, ml[n - 1]))
