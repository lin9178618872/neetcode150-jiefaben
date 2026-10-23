"""Check tiyi/vnick/<id>.json for a batch: every card of the batch file is there, every name to nickname has one, and each
nickname is 1–6 plain Chinese characters (digits allowed after the first), not the code name, not a code word.
usage: python verify_vnick.py tiyi/in_vnick/vnick_N.json   (or several)"""
import json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
OK = re.compile(r'^[一-鿿][一-鿿0-9]{0,5}$')
BAD = ('变量', '列表', '字典', '集合', '元组', '整数', '字符串', '数组', '指针', '索引', '下标', '函数', '参数', '对象', '布尔')

def batch_cards(txt_path):
    """{id: {card: [names]}} read back from the batch .txt"""
    out, pid, card = {}, None, None
    for line in open(txt_path, encoding='utf-8'):
        line = line.rstrip('\n')
        if line.startswith('=== ID: '): pid = line[8:].strip(); out[pid] = {}
        elif line.startswith('--- 卡片 '): card = line[len('--- 卡片 '):].split('：')[0].strip()
        elif line.startswith('  要起小名：'): out[pid][card] = [x for x in line[len('  要起小名：'):].split('、') if x]
    return out

def check(pid, want):
    f = os.path.join(HERE, 'vnick', pid + '.json')
    if not os.path.exists(f): return ['没有文件 tiyi/vnick/%s.json' % pid]
    try: j = json.load(open(f, encoding='utf-8'))
    except Exception as e: return ['不是合法 JSON：%s' % e]
    errs = []
    if j.get('id') != pid: errs.append('"id" 应该是 %s' % pid)
    for card, names in want.items():
        got = j.get(card)
        if not isinstance(got, dict): errs.append('少了卡片 %s' % card); continue
        for n in names:
            v = got.get(n)
            if not isinstance(v, str) or not v: errs.append('%s 少了 %s 的小名' % (card, n)); continue
            if not OK.match(v): errs.append('%s.%s = 「%s」：要 1～6 个汉字（第一个必须是汉字，不要英文、空格、标点）' % (card, n, v))
            elif any(b in v for b in BAD): errs.append('%s.%s = 「%s」：别用「%s」这种编程词，说它装的是什么' % (card, n, v, next(b for b in BAD if b in v)))
        extra = [k for k in got if k not in names]
        if extra: errs.append('%s 多了 %s（批次文件里没让起）' % (card, '、'.join(extra)))
    extra = [k for k in j if k != 'id' and k not in want]
    if extra: errs.append('多了卡片 %s' % '、'.join(extra))
    return errs

if __name__ == '__main__':
    total = bad = 0
    for jf in sys.argv[1:]:
        want = batch_cards(jf[:-5] + '.txt')
        for pid in json.load(open(jf, encoding='utf-8')):
            total += 1
            e = check(pid, want.get(pid, {}))
            if e: bad += 1; print('✗', pid); [print('   ', x) for x in e[:12]]
    print('通过 %d / %d' % (total - bad, total))
