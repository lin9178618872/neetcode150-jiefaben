"""print some 🔍 热身小题 → 原题 comparisons as text: python show_m2s.py id [id …]"""
import json, sys, os
from verify_m2s import kind, sol_of
HERE = os.path.dirname(os.path.abspath(__file__))
TAG = {'same': '一样', 'chg': '改了', 'new': '新加', 'gone': '拿掉'}
for pid in sys.argv[1:]:
    j = json.load(open(os.path.join(HERE, 'm2s', pid + '.json'), encoding='utf-8'))
    bl = json.load(open(os.path.join(HERE, 'mini', pid + '.json'), encoding='utf-8'))['code'].split('\n')
    ml = sol_of(pid)['c'].split('\n')
    print('=====', pid)
    for r in j['rows']:
        k = kind(r, bl, ml)
        print('[%s] %s' % (TAG[k], r.get('why', '')))
        for n in r['m']: print('     🧩%2d | %s' % (n, bl[n - 1]))
        for n in r['s']: print('     📘%2d | %s' % (n, ml[n - 1]))
