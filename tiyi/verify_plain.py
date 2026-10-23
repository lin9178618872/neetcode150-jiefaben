"""Check v125 📖 大白话题意 of one batch: python verify_plain.py tiyi/in_plain/plain_N.json   (or ids)
tiyi/plain/<id>.json = {id, cards: {lv: {one, story, give, want, k, walk, watch}}} — one entry for every card the NeetCode 150 problem
has (baby, mini, mid, v0–v5). Lengths, Chinese only, every parameter in give, a jargon word explained the first time it is used,
walk = numbered steps on example k ending in 「所以答案是 …」 with that example's answer, backticks only around names / values of the card."""
import json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from make_plain_batches import LV, card, params, call
from verify_vary import forms, pyrepr
CJK = re.compile(r'[一-鿿]')
JARGON = ['子数组', '子序列', '子串', '字典序', '前缀', '后缀', '回文', '异或', '二进制', '拓扑', '质数', '取余', '哈希', '递归', '动态规划',
          '贪心', '二叉搜索树', '链表', '位运算', '复杂度', '中位数', '连通', '区间']
LIM = {'one': (10, 45), 'story': (15, 100), 'want': (6, 60), 'walk': (30, 260)}

def text_ok(name, s, lo, hi, bad):
    if not isinstance(s, str) or not s.strip(): bad.append('%s 不能是空的' % name); return False
    n = len(re.sub(r'`[^`]*`', 'x', s))
    if not lo <= n <= hi: bad.append('%s 要 %d–%d 字（现在 %d）' % (name, lo, hi, n))
    if len(CJK.findall(s)) < min(lo, 6) * 0.6: bad.append('%s 要用中文写' % name)
    if re.search(r'(?:\b[A-Za-z]{2,}\b[ ,.]+){4,}', re.sub(r'`[^`]*`|\b(?:True|False|None)\b|"[^"]*"', ' ', s)): bad.append('%s 里不要写英文句子' % name)
    return True

def check(pid, data):
    try: j = json.load(open(os.path.join(HERE, 'plain', pid + '.json'), encoding='utf-8'))
    except FileNotFoundError: return ['缺少文件 tiyi/plain/%s.json' % pid]
    except Exception as e: return ['文件读不出来：%s' % e]
    p = data[pid]; bad = []
    want_lv = [lv for lv, _ in LV if card(p, lv)]
    if not isinstance(j, dict) or j.get('id') != pid or not isinstance(j.get('cards'), dict): return ['要是 {"id": "%s", "cards": {…}}' % pid]
    if sorted(j['cards']) != sorted(want_lv): return ['cards 要正好是 %s（现在 %s）' % ('、'.join(want_lv), '、'.join(j['cards']))]
    for lv in want_lv:
        c, m, tag = j['cards'][lv], card(p, lv), '卡 ' + lv
        if not isinstance(c, dict) or set(c) != {'one', 'story', 'give', 'want', 'k', 'walk', 'watch'}:
            bad.append('%s 要正好有 one、story、give、want、k、walk、watch' % tag); continue
        for f, (lo, hi) in LIM.items(): text_ok('%s 的 %s' % (tag, f), c[f], lo, hi, bad)
        g, w = c['give'], c['watch']
        if not (isinstance(g, list) and 1 <= len(g) <= 6): bad.append('%s 的 give 要 1–6 条' % tag); g = []
        if not (isinstance(w, list) and 1 <= len(w) <= 3): bad.append('%s 的 watch 要 1–3 条' % tag); w = []
        for x in g: text_ok('%s 的 give「%s」' % (tag, str(x)[:12]), x, 4, 60, bad)
        for x in w: text_ok('%s 的 watch「%s」' % (tag, str(x)[:12]), x, 6, 50, bad)
        ps = [a for a in params(m) if not a.startswith('（')]
        miss = [a for a in ps if not any('`%s`' % a in str(x) for x in g)]
        if miss: bad.append('%s 的 give 少了参数 %s（写成 `名字`：…）' % (tag, '、'.join(miss)))
        tests = m.get('tests') or []
        if c['k'] not in range(min(2, len(tests))): bad.append('%s 的 k 要是 0 或 1' % tag); continue
        t = tests[c['k']]; walk = c['walk'] if isinstance(c['walk'], str) else ''
        if len(re.findall(r'(?m)^\s*\d+[.、．]', walk)) < 2: bad.append('%s 的 walk 要一步一步写（1. … 2. …，至少 2 步，每步一行）' % tag)
        if '所以' not in walk: bad.append('%s 的 walk 最后要写「所以答案是 …」' % tag)
        else:
            tail = walk[walk.rfind('所以'):].replace('`', '')
            if len(json.dumps(t.get('out'))) < 60 and not any(f in tail for f in forms(t.get('out'))):
                bad.append('%s 的 walk 最后的答案要和例子 %d 的答案 %s 一样' % (tag, c['k'], pyrepr(t.get('out'))[:40]))
        allt = ' '.join([c['one'], c['story'], c['want'], walk] + [str(x) for x in g + w])
        src = ' '.join([m.get('ask') or '', m.get('code') or '', m.get('fn') or ''] + [call(m, x) + ' ' + pyrepr(x.get('out')) for x in tests])
        for b in re.findall(r'`([^`]+)`', allt):
            if b.strip() not in src and not re.fullmatch(r'[\d\s\-\[\],.()]+|True|False|None', b.strip()): bad.append('%s：反引号里的「%s」不在这张卡的题目、代码或例子里' % (tag, b[:20]))
        flat = '\n'.join([c['one'], c['story']] + [str(x) for x in g] + [c['want'], walk] + [str(x) for x in w])
        for word in JARGON:
            i = flat.find(word)
            if i >= 0 and not re.match(r'[^\n]{0,2}[（(]', flat[i + len(word):]): bad.append('%s：「%s」第一次出现时要马上用括号解释，比如「%s（……）」' % (tag, word, word))
    return bad

if __name__ == '__main__':
    from common import page_data
    data = {p['id']: p for p in page_data()}
    batch = []
    for a in sys.argv[1:]: batch += json.load(open(a, encoding='utf-8')) if a.endswith('.json') else [{'id': a}]
    ok = 0
    for b in batch:
        e = check(b['id'], data)
        if e: print('✗ %s: %s' % (b['id'], '；'.join(dict.fromkeys(e))))
        else: ok += 1
    print('通过 %d / %d' % (ok, len(batch)))
    sys.exit(0 if ok == len(batch) else 1)
