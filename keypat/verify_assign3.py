"""Checks keypat/out3/bN.json (+ new_N.json): every line of batch N gets a pattern id that exists (old, or new in any new_*.json).
usage: python verify_assign2.py N"""
import glob, json, re, sys
n = sys.argv[1]
keys = json.load(open('keypat/in3/b%s.json' % n))
old = json.load(open('keypat/patterns.json', encoding='utf-8'))
new = {}
for f in glob.glob('keypat/out3/new_*.json'):
    try: new.update(json.load(open(f, encoding='utf-8')))
    except Exception as e: print('✗ %s 读不了：%s' % (f, e)); sys.exit()
bad = []
for pid, v in new.items():
    if not re.fullmatch(r'[a-z0-9]+(-[a-z0-9]+)*', pid): bad.append('新招式 id 只能用英文小写、数字和 -：%s' % pid)
    if pid in old: bad.append('新招式 %s 和已有的重名' % pid)
    if not isinstance(v, dict) or not 4 <= len(v.get('name', '')) <= 20 or not 12 <= len(v.get('desc', '')) <= 70: bad.append('新招式 %s 的 name（4～20 字）/ desc（12～70 字）不对' % pid)
try: a = json.load(open('keypat/out3/b%s.json' % n, encoding='utf-8'))
except Exception as e: print('✗ keypat/out3/b%s.json 读不了：%s' % (n, e)); sys.exit()
miss = [k for k in keys if k not in a]
if miss: bad.append('还有 %d 行没归：%s …' % (len(miss), miss[:3]))
unk = sorted({v for k, v in a.items() if v not in old and v not in new})
if unk: bad.append('这些招式 id 不存在：%s' % unk[:8])
print('\n'.join('✗ ' + b for b in bad[:12]) if bad else '通过（%d 行）' % len(keys))
