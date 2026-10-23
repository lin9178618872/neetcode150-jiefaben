"""🏢 大厂考频: how often the big overseas companies ask each problem, from LeetCode's company tags as collected in
github.com/liquidslr/leetcode-company-wise-problems (one folder per company, five CSV files per folder: problems asked in
the last 30 days / 3 months / 6 months, more than 6 months ago, and all time; column Frequency = LeetCode's score, 100 for
that company's most asked problem in that time window). The snapshot used is in leetcode-company-wise-problems-main/
(commit SNAP; download again with the commands in README.md). Problems are matched by their LeetCode link (p.lc).
Writes freq.json = {meta, p: {problem id: {n, lv, c, o, on, all}}}; build.rb puts each one on its problem as p.fq.
  n   how many of the BIG companies asked it in the last 6 months
  h   等级分: over the BIG companies that asked it in the last 6 months, 1 − (rank − 1) / (how many problems that company asked):
      1 for its most asked problem, nearly 0 for its least — many companies AND high up in each make a high score
  lv  5 超高频 (h ≥ 5.5) · 4 高频 (≥ 3.5) · 3 常考 (≥ 1.5) · 2 偶尔考 (n ≥ 1) · 1 以前考过 (only more than 6 months ago) · 0 没有记录
  c   the BIG companies that ever asked it: [name, when, score in the last 6 months or null, all-time score, rank]
      when: 0 = within 30 days, 1 = within 3 months, 2 = within 6 months, 3 = more than 6 months ago, 4 = time not given
      rank: its place among that company's problems of the last 6 months by score (1 + how many scored higher), or null;
      meta.size6 = how many problems each company asked in the last 6 months
  o   the other companies that asked it in the last 6 months, the 8 highest scores: [name, score]; on = how many in all
  all how many of the ALL companies tagged it at any time"""
import csv, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SNAP_DIR = os.path.join(HERE, 'leetcode-company-wise-problems-main')
SNAP = {'repo': 'liquidslr/leetcode-company-wise-problems', 'commit': '03850eb5', 'date': '2026-08-16'}
WIN = ['1. Thirty Days', '2. Three Months', '3. Six Months', '4. More Than Six Months', '5. All']
BIG = ['Google', 'Meta', 'Amazon', 'Microsoft', 'Apple', 'Netflix', 'Bloomberg', 'Uber', 'LinkedIn', 'TikTok',
       'Nvidia', 'Oracle', 'Adobe', 'Salesforce', 'Airbnb']

sys.path.insert(0, os.path.join(ROOT, 'tiyi'))
from common import page_data


def load():
    data = {}
    for c in sorted(os.listdir(SNAP_DIR)):
        d = os.path.join(SNAP_DIR, c)
        if not os.path.isdir(d) or c.startswith('.'):
            continue
        data[c] = {}
        for w in WIN:
            f = os.path.join(d, w + '.csv')
            rows = {}
            if os.path.exists(f):
                for r in csv.DictReader(open(f, encoding='utf-8')):
                    rows[re.search(r'problems/([^/?#]+)', r['Link']).group(1)] = float(r['Frequency'])
            data[c][w] = rows
    return data


def level(h, n, ever):
    if h >= 5.5: return 5
    if h >= 3.5: return 4
    if h >= 1.5: return 3
    if n >= 1: return 2
    return 1 if ever else 0


def main():
    data = load()
    missing = [c for c in BIG if c not in data]
    assert not missing, missing
    out = {}
    for p in page_data():
        s = re.search(r'problems/([^/]+)', p['lc']).group(1)
        c_rows = []
        for c in BIG:
            d = data[c]
            if s not in d['5. All'] and s not in d['4. More Than Six Months'] and s not in d['3. Six Months']:
                continue
            when = 0 if s in d['1. Thirty Days'] else 1 if s in d['2. Three Months'] else 2 if s in d['3. Six Months'] \
                else 3 if s in d['4. More Than Six Months'] else 4
            f6 = d['3. Six Months'].get(s)
            fa = d['5. All'].get(s, d['4. More Than Six Months'].get(s, f6))
            rank = 1 + sum(1 for v in d['3. Six Months'].values() if v > f6) if f6 is not None else None
            c_rows.append([c, when, round(f6) if f6 is not None else None, round(fa) if fa is not None else None, rank])
        c_rows.sort(key=lambda r: (r[2] is None, -(r[2] or 0), r[1], -(r[3] or 0)))
        n = sum(1 for r in c_rows if r[2] is not None)
        h = sum(1 - (r[4] - 1) / len(data[r[0]]['3. Six Months']) for r in c_rows if r[4])
        others = sorted(((c, data[c]['3. Six Months'][s]) for c in data if c not in BIG and s in data[c]['3. Six Months']),
                        key=lambda x: -x[1])
        ever = sum(1 for c in data if any(s in data[c][w] for w in WIN))
        out[p['id']] = {'n': n, 'h': round(h, 1), 'lv': level(h, n, bool(c_rows)), 'c': c_rows,
                        'o': [[c, round(v)] for c, v in others[:8]], 'on': len(others), 'all': ever}
    meta = dict(SNAP, big=BIG, companies=len(data), size6={c: len(data[c]['3. Six Months']) for c in BIG})
    json.dump({'meta': meta, 'p': out}, open(os.path.join(HERE, 'freq.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    lv = {}
    for v in out.values():
        lv[v['lv']] = lv.get(v['lv'], 0) + 1
    print('problems', len(out), 'levels', dict(sorted(lv.items())), 'no company at all', sum(1 for v in out.values() if not v['all']))


if __name__ == '__main__':
    main()
