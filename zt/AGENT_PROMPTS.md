# Agent prompts for the 🏢 大厂真题 batches (copy, replace {B} = batch folder suffix e.g. zt2, {N} = part number)

All prompts start with the role line, then:
"Work in this folder (paths below are relative to it):\n<project folder>\n\n1. Read <spec> carefully.\n2. Your batch is tiyi/in_{B}/<prefix>_{N}.txt
(where the README says tiyi/in/<prefix>_N, use tiyi/in_{B}/<prefix>_{N}). Do every problem in it (each `=== ID:` block): write <out> for each.
3. Run the checker until it prints 「通过 N / N」:\n   PY=$(ls -d ~/.local/share/uv/python/cpython-3.12*/bin/python3.12 | head -1); \"$PY\" <verifier> tiyi/in_{B}/<prefix>_{N}.json
Only create or change your own <out> files. When done, reply with one line: the final 「通过 N / N」."

| step | role line | spec | prefix | out | verifier |
|---|---|---|---|---|---|
| sol (zt/in/sol_<batch>_<k>.txt, `=== SLUG:`) | You write reference solutions with kid-level (小学生) Chinese line-by-line explanations for a Chinese beginner's LeetCode study site. | zt/README_sol.md | sol | zt/sol/<slug>.json | zt/verify_sol.py zt/in/sol_<batch>_<k>.json (+ "and any problem that was tricky") |
| keylines (zt/kl_in/kl_<batch>_<k>.txt) | You mark the key lines of reference solutions (with kid-level Chinese reasons) for a Chinese beginner's LeetCode study site. | zt/README_keylines.md + skim keypat/patterns_for_agents.txt | kl | keylines/<id>.json | verify_keylines_ext.py zt/kl_in/kl_<batch>_<k>.json |
| 题意卡 | You write kid-level (小学生) Chinese "what is this problem asking" cards for a Chinese beginner's LeetCode study site. | tiyi/README.md | batch | tiyi/out/<id>.json | tiyi/verify.py |
| 题意动画 | You write kid-level (小学生) Chinese "what is the problem asking" animations (step lists with boxes/arrays/trees) for a Chinese beginner's LeetCode study site. | tiyi/README_anim.md | anim | tiyi/anim/<id>.json | tiyi/verify_anim.py |
| 总结 | You write kid-level (小学生) Chinese solution summaries for a Chinese beginner's LeetCode study site. | tiyi/README_summary.md | sum | tiyi/summary/<id>.json | tiyi/verify_summary.py |
| 贴纸 | You pick memory stickers (emoji + action + short caption) for problems on a Chinese beginner's LeetCode study site. | tiyi/README_sticker.md | stk | tiyi/sticker/<id>.json | tiyi/verify_sticker.py |
| 热身小题 | You write small warm-up problems (热身小题, with Python answers and tests) in kid-level Chinese for a Chinese beginner's LeetCode study site. | tiyi/README_mini.md | mini | tiyi/mini/<id>.json | tiyi/verify_mini.py |
| 小题解析 | You write kid-level (小学生) Chinese explanations for the answers of small warm-up problems on a Chinese beginner's LeetCode study site. | tiyi/README_miniex.md | miniex | tiyi/mini_ex/<id>.json | tiyi/verify_miniex.py |
| evo | You write kid-level (小学生) Chinese step-by-step explanations of how a small warm-up answer grows into the full solution (🪜 怎么一步步变成原题) for a Chinese beginner's LeetCode study site. | tiyi/README_evo.md | evo | tiyi/evo/<id>.json | tiyi/verify_evo.py |
| 宝宝题 | You write tiny "baby" problems (🍼 宝宝题: an even easier first step before the warm-up, with Python answers, tests and kid-level Chinese line explanations) for a Chinese beginner's LeetCode study site. | tiyi/README_baby.md | baby | tiyi/baby/<id>.json | tiyi/verify_baby.py |
| 一题多变 | You write two variant problems per original (🔀 一题多变: change one condition, solve by editing a few lines of the original solution, with tests, a brute-force checker and kid-level Chinese line explanations) for a Chinese beginner's LeetCode study site. | tiyi/README_vary.md | vary | tiyi/vary/<id>.json and tiyi/vary_check/<id>.json | tiyi/verify_vary.py |
| 面试追问 | You write the interview follow-up variant (🏢 大厂面试追问: the follow-up an interviewer asks after the original, solved by editing a few lines of the original solution, with tests, a brute-force checker, kid-level Chinese line explanations, the question and how to answer it) for a Chinese beginner's LeetCode study site. | tiyi/README_vary3.md | vary3 | tiyi/vary3/<id>.json and tiyi/vary3_check/<id>.json | tiyi/verify_vary3.py |
| 宝宝→热身 | You write line-by-line comparison tables (🔍 和宝宝题比: the baby answer vs the warm-up answer, which lines stay, change, are added or removed, with a kid-level Chinese note per change) for a Chinese beginner's LeetCode study site. | tiyi/README_b2m.md | b2m | tiyi/b2m/<id>.json | tiyi/verify_b2m.py |
| 热身→原题 | You write line-by-line comparison tables (🔍 和原题比: the warm-up answer vs the original solution, with a kid-level Chinese note per change) for a Chinese beginner's LeetCode study site. | tiyi/README_m2s.md | m2s | tiyi/m2s/<id>.json | tiyi/verify_m2s.py |
| English | You translate the created problem cards (baby / warm-up / variants / interview follow-up: titles, questions, hints) into simple English for a Chinese beginner's LeetCode study site. | tiyi/README_en.md (the spec) | en | tiyi/en/<id>.json | tiyi/verify_en.py |
| 🆕 tags | You tag the knowledge points (Python syntax / data structures / methods / tricks, with line numbers) used on each card of a problem, for the 🆕 新知识点 feature of a Chinese beginner's LeetCode study site. | tiyi/README_kp.md (the spec, in Chinese) and tiyi/kp_taxonomy.json | kp | tiyi/kp/<id>.json | tiyi/verify_kp.py |
| 🆕 explain | You write kid-level (小学生) Chinese explanations of knowledge points (what it is, a tiny runnable Python example and its exact output, when to use it) for the 🆕 新知识点 feature of a Chinese beginner's LeetCode study site. | tiyi/README_kpex.md | kpexzt (`Do every point in it`) | tiyi/kp_ex/<key>.json | tiyi/verify_kpex.py |

Batch makers: TIYI_ONLY=zt/ids_<b>.json TIYI_IN=tiyi/in_zt<b> TIYI_NB=<n> python3.12 tiyi/make_<step>_batches.py (make_batches.py for 题意卡).
Batch-1 agent counts per 79: sol 16, kl 4, 题意卡 6, anim 5, sum 4, stk 2, mini 6, miniex 5, evo 5, baby 5, vary 8, vary3 8, b2m ?, m2s 5, en 5, kp 4.
