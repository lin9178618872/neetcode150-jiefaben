"""🏢 大厂真题 page data: the problems each of the 15 big overseas companies asked in interviews, from LeetCode's company tags
as collected by github.com/liquidslr/leetcode-company-wise-problems. Windows of the latest snapshot (2026-08-16): 30 days,
3 months, 6 months, all time; and 近两年 = the 6-month lists of four snapshots put together:
  2025-01-07 (a4f573f9) → about 2024-07 … 2025-01      2025-06-20 (a0c0e0fb) → about 2024-12 … 2025-06
  2026-06-26 (ff477f5d) → about 2025-12 … 2026-06      2026-08-16 (03850eb5) → about 2026-02 … 2026-08
(no snapshot was made between 2025-06-20 and 2026-06-26, so 2025-06 … 2025-12 is missing — the page says so).
Only algorithm problems (LeetCode's /api/problems/algorithms/ list: no SQL / Shell / JavaScript / concurrency).
Numbers and 🔒 from leetcode.com (lc_algorithms.json), Chinese titles from leetcode.cn (lc_cn.json, fetch_cn.py).
→ zhenti.json {meta, q: [[slug, number, title, Chinese title, difficulty 0/1/2, paid 0/1, site problem id or '']],
   c: {company: [[q index, s30, s3m, s6m, s2y, sAll, last]]}}  scores = LeetCode's frequency (100 = that company's most
   asked in that window; 0 = not in it); s2y = the newest snapshot's 6-month score it has; last = when it was last asked:
   0 30 天内 · 1 3 个月内 · 2 半年内 · 3 2025-12～2026-02 · 4 2025 上半年 · 5 2024 下半年 · 6 更早"""
import csv, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, 'tiyi'))
from common import page_data
from build_freq import BIG

SNAPS = [('2025-01-07', 'a4f573f9'), ('2025-06-20', 'a0c0e0fb'), ('2026-06-26', 'ff477f5d'), ('2026-08-16', '03850eb5')]


def snap_dir(commit):
    if commit == '03850eb5':
        return os.path.join(HERE, 'leetcode-company-wise-problems-main')
    d = os.path.join(HERE, 'snap_' + commit)
    return os.path.join(d, os.listdir(d)[0])


def load(commit, company, window):
    f = os.path.join(snap_dir(commit), company, window + '.csv')
    rows = {}
    if os.path.exists(f):
        for r in csv.DictReader(open(f, encoding='utf-8')):
            rows[re.search(r'problems/([^/?#]+)', r['Link']).group(1)] = (float(r['Frequency']), r['Difficulty'], r['Title'])
    return rows


def main():
    algo = {p['stat']['question__title_slug']: p for p in json.load(open(os.path.join(HERE, 'lc_algorithms.json')))['stat_status_pairs']}
    cn = json.load(open(os.path.join(HERE, 'lc_cn.json'), encoding='utf-8'))
    # 🏢 大厂真题 problems count as on the site only in the batches zt/release.json lists (the finished, published ones)
    rel = os.path.join(HERE, '..', 'zt', 'release.json')
    rel = set(json.load(open(rel))['batches']) if os.path.exists(rel) else None
    zb = {'zt-' + x['slug']: x['batch'] for x in json.load(open(os.path.join(HERE, '..', 'zt', 'picked.json'), encoding='utf-8'))}
    site = {re.search(r'problems/([^/]+)', p['lc']).group(1): p['id'] for p in page_data()
            if p.get('src') != 'zt' or rel is None or zb.get(p['id']) in rel}
    q, qi, comp, skipped = [], {}, {}, set()
    for c in BIG:
        latest = {w: load('03850eb5', c, w) for w in ('1. Thirty Days', '2. Three Months', '3. Six Months', '5. All')}
        older = [load(commit, c, '3. Six Months') for date, commit in SNAPS[:3]]          # 2025-01, 2025-06, 2026-06
        slugs = set(latest['5. All']) | set(latest['3. Six Months']) | set().union(*map(set, older))
        rows = []
        for s in sorted(slugs):                                   # a fixed order: the same file every time
            if s not in algo:
                skipped.add(s)
                continue
            info = latest['5. All'].get(s) or latest['3. Six Months'].get(s) or next(o[s] for o in older[::-1] if s in o)
            if s not in qi:
                st = algo[s]
                qi[s] = len(q)
                q.append([s, st['stat']['frontend_question_id'], info[2], (cn.get(s) or [None, ''])[1] or '',
                          {'EASY': 0, 'MEDIUM': 1, 'HARD': 2}[info[1]], 1 if st['paid_only'] else 0, site.get(s, '')])
            sc = lambda w: round(latest[w][s][0]) if s in latest[w] else 0
            s6 = sc('3. Six Months')
            old6 = next((round(o[s][0]) for o in older[::-1] if s in o), 0)              # the newest older snapshot that has it
            s2y = s6 or old6
            last = 0 if sc('1. Thirty Days') else 1 if sc('2. Three Months') else 2 if s6 else \
                3 if s in older[2] else 4 if s in older[1] else 5 if s in older[0] else 6
            rows.append([qi[s], sc('1. Thirty Days'), sc('2. Three Months'), s6, s2y, sc('5. All'), last])
        rows.sort(key=lambda r: (-r[4], -r[5], q[r[0]][1]))
        comp[c] = rows
    meta = {'repo': 'liquidslr/leetcode-company-wise-problems', 'snaps': SNAPS, 'big': BIG, 'skipped': len(skipped)}
    json.dump({'meta': meta, 'q': q, 'c': comp}, open(os.path.join(HERE, 'zhenti.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    n2y = {c: sum(1 for r in comp[c] if r[4]) for c in BIG}
    print('problems', len(q), 'on the site', sum(1 for x in q if x[6]), 'skipped (not algorithms)', len(skipped), 'no Chinese title', sum(1 for x in q if not x[3]))
    print('近两年 per company', n2y)
    print('bytes', os.path.getsize(os.path.join(HERE, 'zhenti.json')))


if __name__ == '__main__':
    main()
