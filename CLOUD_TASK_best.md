# 云端任务：给 655 道题写「🏆 最优解」

这是给云会话里的 Claude 看的。用户在本地会话里要求：NeetCode 150、代码随想录、接着刷的每道题加一个「最优解」按钮，
新手都能看懂。本地已经做好了 10 道样板（`tiyi/best/` 里已有的 10 个文件，用户看过），剩下 655 道打包成了批次：

- `tiyi/in_best/best_1.txt … best_66.txt`：66 批，每批 10 道题（最后一批少一些）。每道题有题目原文、例子、必须保留的类名/方法名/参数名、网站上已有的参考解法。
- `tiyi/in_best/best_N.json`：给检查器用的。
- `tiyi/README_best.md`：写作要求（中文），复杂度规则在 `tiyi/README_cx.md`。范例 `tiyi/best/two-integer-sum.json`。
- `tiyi/verify_best.py`：检查器（只用标准库，`python3` 就能跑）：跑例子、用 agent 写的 `gen` 造 200 组随机输入和参考解法对答案、查每行有没有解析。

## 你要做的

1. 用子 agent（Agent 工具，模型 sonnet）一批一批做，**同时最多 10 个**，做完一个再开下一个，直到 66 批都做完。每个 agent 的指令用下面这段（把 N 换成批号）：

   > Project folder: the repo root. Task: write the 🏆 optimal solution, explained for a Python beginner, for each problem in batch best_N.
   > 1. Read tiyi/README_best.md (the rules, in Chinese), tiyi/README_cx.md (complexity rules) and the finished example tiyi/best/two-integer-sum.json (match its tone and length).
   > 2. Read tiyi/in_best/best_N.txt (each problem: statement, examples, the method signature you MUST keep, the site's reference solution) and tiyi/in_best/best_N.json.
   > 3. For each problem write tiyi/best/<ID>.json via a small Python script (json.dump(..., ensure_ascii=False, indent=1)). The code must be the genuinely optimal approach interviewers expect, LeetCode style, same class/method/parameter names as given, no comments, clear variable names; every non-blank line explained in `lines`.
   > 4. Run: python3 tiyi/verify_best.py tiyi/in_best/best_N.json — it runs the examples and 200 random inputs from your gen against the reference. Fix until it prints 通过 X / X with X = all.
   > Rules: Chinese for every explanation field. Only create tiyi/best/<ID>.json for this batch's IDs (no drafts or other names in tiyi/best/). Helper scripts go in /tmp/agent_helpers/best_N/. Start no background processes. Final reply: the verify line, plus one line per problem: its `name` and whether `same` is true.

2. 全部做完后自己跑一遍：
   ```
   for n in $(seq 1 66); do python3 tiyi/verify_best.py tiyi/in_best/best_$n.json | tail -1; done
   ```
   每批都要「通过 X / X」；没通过的让 agent 改。确认 `tiyi/best/` 里只有 `<ID>.json`，没有草稿。

3. **只提交 `tiyi/best/` 里的文件**，提交信息写「最优解：655 道题」，推到一个新分支（比如 `best`），告诉用户分支名。

4. 用中文给用户报告：做完多少道、其中 `same` 是 true（网站上的解法本来就最优）多少道、改成更快写法的多少道，举 5 个「更快」的例子（题目、原来的复杂度、最优解的复杂度、用的方法）。
   **网站发布要回到用户电脑上的本地会话做**：告诉用户回到本地会话说「云端最优解做完了，分支是 xxx」。
