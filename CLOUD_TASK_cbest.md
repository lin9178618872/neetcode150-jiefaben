# 云端任务：给 1721 张 ⭐ 变形卡写「🏆 最优解」

这是给云会话里的 Claude 看的。用户要求：NeetCode 150、代码随想录、接着刷里标了 ⭐（面试最可能考）的变形卡，每张加一个「最优解」，
规则 B（面试里最常用、新手好懂）。本地已经做好 10 张样板（`tiyi/cbest/` 里已有的文件，用户看过），剩下 1721 张打包成了批次：

- `tiyi/in_cbest/cb_1.txt … cb_102.txt`：102 批，每批约 16 张卡（同一道题的卡都在同一批，所以不同批次不会写同一个文件）。
- `tiyi/in_cbest/cb_N.json`：给检查器用的。
- `tiyi/README_cbest.md`：要求（中文），它指向 `tiyi/README_best.md`（字段、规则 B）和 `tiyi/README_cx.md`（复杂度）。
- `tiyi/verify_cbest.py`：检查器（只用标准库，`python3` 就能跑）：跑卡上的例子、用 `gen` 造 200 组随机输入和这张卡现在的答案对答案、查每行有没有解析。

## 你要做的

1. 用子 agent（Agent 工具，模型 sonnet）一批一批做，**同时最多 10 个**，做完一个再开下一个，直到 102 批都做完。每个 agent 的指令（把 N 换成批号）：

   > Project folder: the repo root. Task: write the 🏆 optimal solution, explained for a Python beginner, for each ⭐ variant card in batch cb_N.
   > 1. Read tiyi/README_cbest.md, then tiyi/README_best.md (field rules and rule B: the common interview answer a beginner can follow), tiyi/README_cx.md (complexity rules) and the example tiyi/best/two-integer-sum.json (tone and length).
   > 2. Read tiyi/in_cbest/cb_N.txt (each card: the problem, the card's task and examples, the method you MUST keep, the card's current answer) and tiyi/in_cbest/cb_N.json.
   > 3. For each problem write tiyi/cbest/<problem ID>.json = {"id": problem ID, "cards": {lv: {...}}} via a small Python script (json.dump(..., ensure_ascii=False, indent=1)). LeetCode style code with the card's class/method/parameter names, no comments, clear names, every non-blank line explained in `lines`.
   > 4. Run: python3 tiyi/verify_cbest.py tiyi/in_cbest/cb_N.json — fix until it prints 通过 X / X with X = all.
   > Rules: Chinese for every explanation field. Only create tiyi/cbest/<ID>.json for this batch's problems (no drafts). Helper scripts go in /tmp/agent_helpers/cb_N/. Start no background processes. Final reply: the verify line, plus one line per card: its `name`, `same`, and the old → new complexity.

2. 全部做完后自己跑一遍：
   ```
   for n in $(seq 1 102); do python3 tiyi/verify_cbest.py tiyi/in_cbest/cb_$n.json | tail -1; done
   ```
   每批都要「通过 X / X」；没通过的让 agent 改。确认 `tiyi/cbest/` 里只有 `<ID>.json`，没有草稿。

3. **只提交 `tiyi/cbest/` 里的文件**，提交信息写「变形卡最优解：1721 张」，推到新分支 `cbest`，告诉用户分支名。

4. 用中文给用户报告：做完多少张、`same` 是 true 的多少张、换成更快写法的多少张，举 5 个例子（题目、卡、原来 → 最优的复杂度、方法）。
   **网站发布要回到用户电脑上的本地会话做**：告诉用户回到本地会话说「云端变形卡最优解做完了，分支是 cbest」。
