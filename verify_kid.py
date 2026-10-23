"""usage: python3.12 verify_kid.py kid_in/batch_3.json
Checks explain_kid/<id>.json = {"id", "idea", "lines": {"<line>": "..."}} for every problem in the batch."""
import json, sys, os

BANNED = ['O(', '复杂度', '哈希']
batch = json.load(open(sys.argv[1], encoding='utf-8'))
ok = 0
for it in batch:
    pid, lines = it['id'], it['code'].split('\n')
    need = {str(k + 1) for k, l in enumerate(lines) if l.strip()}
    f = os.path.join('explain_kid', pid + '.json')
    errs = []
    try:
        j = json.load(open(f, encoding='utf-8'))
    except FileNotFoundError:
        print('✗ %s: 缺少 %s' % (pid, f)); continue
    except Exception as e:
        print('✗ %s: JSON 解析失败 %s' % (pid, e)); continue
    if j.get('id') != pid:
        errs.append('id 应为 %s' % pid)
    idea = j.get('idea', '')
    if not isinstance(idea, str) or not (20 <= len(idea) <= 260) or '\n' in idea:
        errs.append('idea 长度 %d（要 20~260 字，不能换行）' % len(idea or ''))
    got = j.get('lines') or {}
    if not isinstance(got, dict):
        errs.append('lines 必须是对象'); got = {}
    miss = sorted(need - set(got), key=int)
    extra = sorted(set(got) - need, key=lambda x: int(x) if x.isdigit() else 0)
    if miss:
        errs.append('缺这些行：' + ','.join(miss))
    if extra:
        errs.append('多出空行或不存在的行：' + ','.join(extra))
    same = 0
    for k, v in got.items():
        if k not in need:
            continue
        if not isinstance(v, str) or not v.strip():
            errs.append('第 %s 行是空的' % k); continue
        if len(v) > 130:
            errs.append('第 %s 行 %d 字，太长（最多 130）' % (k, len(v)))
        if '\n' in v:
            errs.append('第 %s 行有换行' % k)
        old = it['old'][int(k) - 1] if int(k) - 1 < len(it['old']) else ''
        if old and v.strip() == old.strip():
            same += 1
    for w in BANNED:
        hits = [k for k, v in got.items() if isinstance(v, str) and w in v] + (['idea'] if w in idea else [])
        if hits:
            errs.append('用了「%s」（小学生看不懂，换成大白话）：%s' % (w, ','.join(hits[:8])))
    if need and same > len(need) * 0.3:
        errs.append('%d 行和原来一字不差，要用小学生能懂的话重写' % same)
    if errs:
        print('✗ %s: %s' % (pid, '；'.join(errs)))
    else:
        ok += 1
print('通过 %d / %d' % (ok, len(batch)))
sys.exit(0 if ok == len(batch) else 1)
