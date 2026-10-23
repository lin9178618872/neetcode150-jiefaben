#!/usr/bin/env python3
# 校验 secmap/<module>.json：JSON 合法、小节下标存在、题号在题库内。
import json, sys, os

BASE = os.path.dirname(os.path.abspath(__file__))

def pool():
    ns = set()
    with open(os.path.join(BASE, 'problems_index.txt'), encoding='utf-8') as f:
        for line in f:
            line = line.rstrip('\n')
            if not line.strip():
                continue
            ns.add(line.split('\t')[0].strip())
    return ns

def check(mod, ns):
    errs = []
    mp = os.path.join(BASE, 'basics', mod + '.json')
    sp = os.path.join(BASE, 'secmap', mod + '.json')
    if not os.path.exists(sp):
        return ['%s: 缺少 secmap/%s.json' % (mod, mod)], 0
    try:
        mod_data = json.load(open(mp, encoding='utf-8'))
        data = json.load(open(sp, encoding='utf-8'))
    except Exception as e:
        return ['%s: JSON 解析失败 %s' % (mod, e)], 0
    n_sec = len(mod_data.get('sections', []))
    if data.get('id') != mod:
        errs.append('%s: id 字段应为 %s，实际 %r' % (mod, mod, data.get('id')))
    secs = data.get('sections')
    if not isinstance(secs, dict):
        return ['%s: sections 必须是对象' % mod], 0
    for k, items in secs.items():
        if not k.isdigit() or not (0 <= int(k) < n_sec):
            errs.append('%s: 小节下标 %r 不存在（共 %d 节）' % (mod, k, n_sec))
        if not isinstance(items, list) or not (1 <= len(items) <= 3):
            errs.append('%s: 第 %s 节需要 1-3 个题目' % (mod, k))
            continue
        seen = set()
        for it in items:
            n = it.get('n')
            why = it.get('why', '')
            if str(n) not in ns:
                errs.append('%s: 第 %s 节题号 %r 不在题库' % (mod, k, n))
            if n in seen:
                errs.append('%s: 第 %s 节题号 %r 重复' % (mod, k, n))
            seen.add(n)
            if not why or len(why) > 40:
                errs.append('%s: 第 %s 节题 %r 的 why 长度 %d 不合规' % (mod, k, n, len(why)))
            if '"' in why:
                errs.append('%s: 第 %s 节题 %r 的 why 含 ASCII 双引号' % (mod, k, n))
            if '\n' in why:
                errs.append('%s: 第 %s 节题 %r 的 why 含换行' % (mod, k, n))
    return errs, len(secs)

def main():
    mods = sys.argv[1:]
    ns = pool()
    ok = 0
    for m in mods:
        errs, cnt = check(m, ns)
        if errs:
            for e in errs:
                print('✗', e)
        else:
            ok += 1
            print('✓ %s：映射 %d 个小节' % (m, cnt))
    print('通过 %d / %d' % (ok, len(mods)))
    return 0 if ok == len(mods) else 1

if __name__ == '__main__':
    sys.exit(main())
