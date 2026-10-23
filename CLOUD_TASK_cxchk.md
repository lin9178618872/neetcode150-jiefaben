# 云端任务：核对 3485 张卡的复杂度

这是给云会话里的 Claude 看的。用户在本地会话里说「帮我在云端核对那3485张复杂度」，本地已经把要做的全部准备好了：

- `tiyi/in_cxchk/chk_1.txt … chk_43.txt`：43 批，每批约 80 张卡（整道题放在一批），每张有题目、「面试时这样说」原文和它写的复杂度、完整答案代码。
- `tiyi/in_cxchk/chk_N.json`：这一批要写的题和卡。
- `tiyi/README_cxchk.md`：写作要求（中文）。范例 `tiyi/cxchk/two-integer-sum.json`（已经写好，不用再写）。
- `tiyi/verify_cxchk.py`：检查器，只用标准库，`python3` 就能跑。

## 你要做的

1. 用子 agent（Agent 工具，模型 sonnet）一批一批做，**同时最多 10 个**，做完一个再开下一个，直到 43 批都做完。每个 agent 的指令用下面这段（把 N 换成批号）：

   > Project folder: the repo root. Task: write the time / space complexity of each answer code in batch chk_N and say whether its 「面试时这样说」 got it right.
   > 1. Read tiyi/README_cxchk.md (the rules, in Chinese) and the example tiyi/cxchk/two-integer-sum.json.
   > 2. Read tiyi/in_cxchk/chk_N.txt and tiyi/in_cxchk/chk_N.json.
   > 3. For each problem write tiyi/cxchk/<ID>.json with every listed card (t, s, def, why, talk, and note when talk is "wrong"), via a small Python script using json.dump(..., ensure_ascii=False, indent=1). two-integer-sum is already done — leave it.
   > 4. Work out each card's complexity from its OWN code (slicing/copies inside loops, `in list`, sorting, heaps, recursion stack, memo); never copy the talk. Space = extra memory only, never the returned answer. If unsure, run the code with growing inputs.
   > 5. Run: python3 tiyi/verify_cxchk.py tiyi/in_cxchk/chk_N.json — fix until it prints 通过 X / X with X = all.
   > Rules: write def / why / note in Chinese. Only create tiyi/cxchk/<ID>.json for this batch's IDs (no drafts or other files). Put helper scripts in /tmp/agent_helpers/chk_N/. Start no background processes. Final reply: one line with the verify result.

2. 全部做完后，自己跑一遍：
   ```
   for n in $(seq 1 43); do python3 tiyi/verify_cxchk.py tiyi/in_cxchk/chk_$n.json | tail -1; done
   ```
   每批都要是「通过 X / X」。没通过的，让那一批的 agent 改，或者再开一个 agent 改。
   再确认 `tiyi/cxchk/` 里只有 `<ID>.json`（每个 ID 都在某个 chk_N.json 里），没有草稿或别的文件。

3. **只提交 `tiyi/cxchk/` 里的文件**（不要改别的文件），提交信息写「复杂度核对：3485 张卡」，推到一个新分支（比如 `cxchk`），告诉用户分支名。

4. 最后用中文给用户报告：多少张卡核对完、其中「面试时这样说」写错（`talk` 是 wrong）的有多少张，举 5 个例子（题目 id、卡、它说的、实际的）。
   **网站发布和桌面离线版要回到用户电脑上的本地会话做**（云端碰不到），告诉用户：回到本地会话说「云端核对做完了，分支是 xxx」就行。
