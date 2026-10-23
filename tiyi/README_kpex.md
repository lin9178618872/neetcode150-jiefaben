# 🆕 新知识点的讲解：写作要求

网站每张题卡会列出读者**第一次见到**的新知识点（像数学课本每一节的「本节新知识」）。点开一个知识点，就看到你写的讲解。
读者是刚学 Python 的中国学生，要写得**小学生都能看懂**：短句、大白话、打比方。

知识点有两种：**Python 写法**（`enumerate`、切片、`set()`、`deque` ……）和**方法与技巧**（双指针、滑动窗口、先查后放 ……）。
批次文件 `tiyi/in/kpex_N.txt` 列出了你要写的知识点：`key`、中文名、它属于哪一类、一句说明（方法与技巧才有）。

## 每个知识点写一个文件 `tiyi/kp_ex/<key>.json`

范例（已经写好，照这个水平写）：`tiyi/kp_ex/enumerate.json`（写法）、`tiyi/kp_ex/complement.json`（方法）、`tiyi/kp_ex/set_seen.json`（用法）。

```json
{"key": "complement",
 "what": "要找两个数加起来等于目标，就拿着手里这个数，先算出「还差多少」，再去本子里查有没有这个数。",
 "code": "seen = {}\nfor i, n in enumerate([2, 7, 11]):\n    diff = 9 - n\n    if diff in seen:\n        print(seen[diff], i)\n    seen[n] = i",
 "out": "0 1",
 "why": "「两个凑成一个目标」的题都能这样做：查本子只要一下子，不用两层循环一对对试。"}
```

| 字段 | 写什么 | 要求 |
|---|---|---|
| `what` | 它是什么、怎么用，打个比方 | 15–160 字 |
| `code` | 一个**很小的例子**，用 `print` 打出结果，读者照着能看懂这个知识点 | 1–8 行，能直接运行 |
| `out` | 例子运行时 `print` 打出来的东西，一字不差 | 检查会真的运行例子来对 |
| `why` | 什么时候用它、它帮你省了什么事 | 10–100 字 |

## 规则
1. 例子要**只讲这一个知识点**，越简单越好；用的数小一点，结果一眼能对上。不要用 `class Solution`，直接写几行代码。
2. 反引号里只写**例子代码里原样出现的东西**。
3. 全部用中文写（代码照写），不写英文句子。用 Python 脚本加 `json.dump(..., ensure_ascii=False, indent=1)` 写文件。只写这 5 个字段。
4. 例子只能 import `collections`、`heapq`、`math`、`bisect`、`itertools`、`functools`、`string`、`random`；用 `random` 的话先 `random.seed(0)`，保证每次结果一样。

## 检查
    PY=$(ls -d ~/.local/share/uv/python/cpython-3.12*/bin/python3.12 | head -1); "$PY" tiyi/verify_kpex.py tiyi/in/kpex_N.json

一直改到「通过 X / X」。
