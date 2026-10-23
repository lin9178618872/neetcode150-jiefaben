# 🏢 大厂考频 data

Where the numbers come from: LeetCode's company tags (problems people reported being asked in interviews at a company),
as collected by https://github.com/liquidslr/leetcode-company-wise-problems — one folder per company, five CSV files
(`1. Thirty Days`, `2. Three Months`, `3. Six Months`, `4. More Than Six Months`, `5. All`), column `Frequency` = LeetCode's
score, 100 for the company's most asked problem in that time window.

Snapshot in use: commit `03850eb5` ("Update Problems [16 Aug]", 2026-08-16), unpacked in
`leetcode-company-wise-problems-main/` (`lcw.tgz` is the download).

To refresh:

```bash
cd freq
curl -sL https://codeload.github.com/liquidslr/leetcode-company-wise-problems/tar.gz/refs/heads/main -o lcw.tgz
rm -rf leetcode-company-wise-problems-main && tar xzf lcw.tgz
```

then put the new commit and its date in `SNAP` in `build_freq.py`, run it (`python3 freq/build_freq.py` → `freq.json`) and
`./build.sh`. The page shows the date as 「统计抓下来的那天」, and every 「30 天内 / 3 个月内 / 半年内」 counts back from it.

# 🏢 大厂真题 data (v81)

`build_zhenti.py` → `zhenti.json` (build.rb gzips it into `#nc-zt`): every algorithm problem the 15 big companies
(build_freq.BIG) asked, per company with its scores in 30 days / 3 months / 6 months / all time of the latest snapshot,
and 近两年 = the 6-month lists of four snapshots put together:

| snapshot | commit | its 6 months |
|---|---|---|
| 2025-01-07 | a4f573f9 | ≈ 2024-07 … 2025-01 |
| 2025-06-20 | a0c0e0fb | ≈ 2024-12 … 2025-06 |
| 2026-06-26 | ff477f5d | ≈ 2025-12 … 2026-06 |
| 2026-08-16 | 03850eb5 | ≈ 2026-02 … 2026-08 |

No snapshot was made between 2025-06-20 and 2026-06-26, so 2025-06 … 2025-12 is missing; the page says so. The older
snapshots are unpacked in `snap_<commit>/` (`curl -sL https://codeload.github.com/liquidslr/leetcode-company-wise-problems/tar.gz/<commit>`).
Only algorithm problems: `lc_algorithms.json` = https://leetcode.com/api/problems/algorithms/ (numbers, 🔒 paid_only);
SQL / Shell / JavaScript / concurrency problems are left out. Chinese titles: `fetch_cn.py` → `lc_cn.json` (leetcode.cn's
public problem list, GraphQL `problemsetQuestionList`, 100 at a time).
