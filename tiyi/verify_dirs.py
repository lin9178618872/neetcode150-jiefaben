"""Check v128 🧭 变形方向 of one batch: python verify_dirs.py tiyi/in_dirs/dirs_N.json   (or ids)
tiyi/dirs/<id>.json = {id, tip, dirs: [{name, how, fix, hard, cards, site}]} — see tiyi/README_dirs.md."""
import json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
CJK = re.compile(r'[一-鿿]')
LVS = {'v0', 'v1', 'v2', 'v3', 'v4', 'v5'}
SITE = {l.split(' | ')[0] for l in open(os.path.join(HERE, 'sim_site.txt'), encoding='utf-8') if l.strip()}
ENG = re.compile(r'\b[A-Za-z]{3,}(?:\s+[A-Za-z]{2,}){3,}\b')   # four English words in a row = an English sentence

def zh(s, lo, hi, what, bad):
    if not isinstance(s, str) or not (lo <= len(s) <= hi) or len(CJK.findall(s)) < lo // 2:
        bad.append('%s 要 %d–%d 字中文（现在 %s 字）' % (what, lo, hi, len(s) if isinstance(s, str) else '不是文字')); return
    t = re.sub(r'`[^`]*`', '', s)
    if ENG.search(t): bad.append('%s 里有英文句子：「%s」' % (what, ENG.search(t).group(0)))
    if s.count('`') % 2: bad.append('%s 的反引号没配对' % what)

def check(pid):
    try: j = json.load(open(os.path.join(HERE, 'dirs', pid + '.json'), encoding='utf-8'))
    except FileNotFoundError: return ['缺少文件 tiyi/dirs/%s.json' % pid]
    except Exception as e: return ['文件读不出来：%s' % e]
    if not isinstance(j, dict) or j.get('id') != pid or set(j) != {'id', 'tip', 'dirs'}: return ['要是 {"id": "%s", "tip": …, "dirs": […]}' % pid]
    bad = []
    zh(j['tip'], 15, 90, 'tip', bad)
    ds = j['dirs']
    if not isinstance(ds, list) or not (5 <= len(ds) <= 8): return bad + ['dirs 要 5–8 个方向']
    used, names, nocard = [], set(), 0
    for k, d in enumerate(ds, 1):
        w = '方向 %d' % k
        if not isinstance(d, dict) or set(d) != {'name', 'how', 'fix', 'hard', 'cards', 'site'}:
            bad.append('%s 要正好有 name / how / fix / hard / cards / site' % w); continue
        zh(d['name'], 4, 16, w + ' 的 name', bad)
        if d['name'] in names: bad.append('%s 的 name 和前面重复了' % w)
        names.add(d['name'])
        zh(d['how'], 20, 110, w + ' 的 how', bad)
        zh(d['fix'], 20, 160, w + ' 的 fix', bad)
        if d['hard'] not in (1, 2, 3, 4): bad.append('%s 的 hard 要是 1 / 2 / 3 / 4' % w)
        cs = d['cards']
        if not isinstance(cs, list) or any(c not in LVS for c in cs) or len(set(cs)) != len(cs): bad.append('%s 的 cards 要是 v0–v5 里的几个（不重复，可以是 []）' % w); cs = []
        used += cs
        if not cs: nocard += 1
        ss = d['site']
        if not isinstance(ss, list) or len(ss) > 3 or len(set(ss)) != len(ss): bad.append('%s 的 site 要是 0–3 个不重复的题号' % w); continue
        for s in ss:
            if s not in SITE: bad.append('%s 的 site：「%s」不是网站上的题（看 tiyi/sim_site.txt 第一列）' % (w, s))
            if s == pid: bad.append('%s 的 site 不能写这道题自己' % w)
    miss = LVS - set(used)
    if miss: bad.append('已有的卡 %s 没放进任何一个方向的 cards' % '、'.join(sorted(miss)))
    dup = sorted({c for c in used if used.count(c) > 1})
    if dup: bad.append('卡 %s 放进了不止一个方向（每张卡只放进最贴切的那一个）' % '、'.join(dup))
    if nocard < 2: bad.append('至少要有 2 个方向是已有的卡没写过的（cards 为 []），现在 %d 个' % nocard)
    return bad

if __name__ == '__main__':
    batch = []
    for a in sys.argv[1:]: batch += json.load(open(a, encoding='utf-8')) if a.endswith('.json') else [{'id': a}]
    ok = 0
    for b in batch:
        e = check(b['id'])
        if e: print('✗ %s: %s' % (b['id'], '；'.join(dict.fromkeys(e))))
        else: ok += 1
    print('通过 %d / %d' % (ok, len(batch)))
    sys.exit(0 if ok == len(batch) else 1)
