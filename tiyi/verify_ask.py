"""v153: check the rewritten 题目 (ask, en.ask) of the 🍼 and 🧩 cards of one batch: python verify_ask.py tiyi/in_ask/<name>.json
Each ask stands on its own: no 「沿用原题」/「原题的…」, every parameter named in backticks with plain words in front of it (「一排数
`nums`」, 「目标数 `target`」) or right after it in brackets; the English the same; and NOTHING else in the file changed (compared
with the committed version, git HEAD). Prints 通过 X / X (one per problem: both cards)."""
import json, os, re, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
CJK = re.compile(r'[一-鿿]')
LIM = {'baby2': 280, 'mini2': 300}

def head(path):
    r = subprocess.run(['git', 'show', 'HEAD:tiyi/' + path], cwd=os.path.dirname(HERE), capture_output=True, text=True)
    return json.loads(r.stdout) if r.returncode == 0 else None

def check_card(kind, pid):
    errs, path = [], '%s/%s.json' % (kind, pid)
    tag = {'baby2': '宝宝题', 'mini2': '热身小题'}[kind]
    try: e = json.load(open(os.path.join(HERE, path), encoding='utf-8'))
    except Exception as x: return ['%s 读不出来：%s' % (tag, x)]
    old = head(path)
    if old is not None:
        a, b = dict(old), dict(e)
        for d in (a, b):
            d.pop('ask', None); d['en'] = {k: v for k, v in (d.get('en') or {}).items() if k != 'ask'}
        if a != b: errs.append('%s：除了 ask 和 en.ask，别的地方不能改' % tag)
    ask, en = e.get('ask') or '', (e.get('en') or {}).get('ask') or ''
    if not (20 <= len(ask) <= LIM[kind]): errs.append('%s ask 长度要 20–%d（现在 %d）' % (tag, LIM[kind], len(ask)))
    if '原题' in ask: errs.append('%s ask 里不要提「原题」，直接讲清楚：%s' % (tag, ask[max(0, ask.find('原题') - 6):ask.find('原题') + 12]))
    for x in e.get('args', []):
        k = ask.find('`%s`' % x)
        if k < 0: errs.append('%s ask 里要用反引号写出参数 `%s`' % (tag, x)); continue
        before, after = ask[max(0, k - 14):k], ask[k + len(x) + 2:k + len(x) + 4]
        if not (CJK.search(before) or after[:1] in '（('): errs.append('%s ask 里第一次出现 `%s` 时，前面要先说它是什么（比如「一排数 `nums`」）' % (tag, x))
    if not en or CJK.search(en): errs.append('%s en.ask 要用英文写' % tag)
    for x in e.get('args', []):
        if en and '`%s`' % x not in en: errs.append('%s en.ask 里也要写出 `%s`' % (tag, x))
    if re.search(r'(?i)\b(the )?original(\'s)?\b', en): errs.append('%s en.ask 里不要提 original' % tag)
    return errs

if __name__ == '__main__':
    items = []
    for a in sys.argv[1:]: items += json.load(open(a, encoding='utf-8'))
    ok = 0
    for it in items:
        errs = check_card('baby2', it['id']) + check_card('mini2', it['id'])
        if errs: print('✗', it['id'], '；'.join(errs[:6]))
        else: ok += 1
    print('通过 %d / %d' % (ok, len(items)))
