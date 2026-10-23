# 热身小题：写作要求

网站每道题要配一道「🧩 热身小题」：**把原题最核心的那一步单独拿出来，变成一道小得多的题**。
读者先做小题，会了以后，原题就解决了一大半。读者是刚学 Python 的中文学习者，要写得像给小学生出题：短句、大白话、打比方。

批次文件里每道题给了：题意、解题总结（一句话 / 步骤 / 技巧）、关键行、主解法代码。
小题要瞄准**这份解法里最关键的那一招**（关键行和「技巧」就是线索），而不是另起炉灶。

## 每道题写一个文件 `tiyi/mini/<ID>.json`
```json
{
  "id": "two-integer-sum",
  "title": "查一查在不在",
  "ask": "给你一排数 nums 和一个数 x，问 x 在不在 nums 里，在就交出 True，不在交出 False。试试先把 nums 放进集合（set），再用 in 一下查出来。",
  "fn": "has",
  "args": ["nums", "x"],
  "tests": [{"in": [[3, 4, 5, 6], 5], "out": true}, {"in": [[3, 4, 5, 6], 7], "out": false}, {"in": [[], 1], "out": false}],
  "hint": "集合查「在不在」一下就知道：先 seen = set(nums)，再看 x in seen。",
  "code": "def has(nums, x):\n    seen = set(nums)\n    return x in seen",
  "bridge": "两数之和就是对每个数 n，查「target - n」在不在记事本里——就是这道小题，只是一边走一边把看过的数记进本子。"
}
```

| 字段 | 写什么 | 要求 |
|---|---|---|
| `title` | 小题的名字 | 3–16 字 |
| `ask` | 小题的题目：给你什么、要你交出什么。可以顺便点一下该用什么工具（它是练习那一招的） | 20–160 字 |
| `fn` | 答案里函数的名字 | 英文，和 `code` 里一致 |
| `args` | 函数的参数名（按顺序） | 和 `code` 里一致 |
| `tests` | 2–5 组测试：`in` 是参数列表（JSON），`out` 是该交出的答案（JSON）。**第 1 组会显示成例子**，要好懂 | 用 JSON 写：true/false/null |
| `hint` | 提示：卡住时看的一句话，不要直接给代码全文 | 8–90 字 |
| `code` | 参考答案：Python 函数，**越短越好**（最多 15 行），只用基础语法（可以 `from collections import ...`、`import heapq`、`import math`、`import bisect`） | 必须能通过全部 tests |
| `bridge` | 🔗 怎么用到原题：小题的这一招在原题里是哪一步、还差什么 | 30–160 字 |

## 规则
1. 小题必须**比原题小很多**：输入简单、几行就能写完；但练的正好是原题最关键的那一招。
2. 小题的答案要能拿去用在原题上：`bridge` 说清楚原题哪一步用到它、原题还多了什么。
3. `tests` 的答案要对：检查会真的运行你的 `code`，全部通过才算。顺序不重要的答案（比如几个组合）可以加 `"anyOrder": true`，检查会忽略列表顺序。
4. 链表、树这类题：小题可以改成用列表表示（比如用 `[1,2,3]` 表示链表），不要求读者自己建节点；或者小题本身就练「数组里的那一招」。`tests` 只能用 JSON 能写的东西（数、字符串、列表、true/false/null）。
5. 全部用中文写（代码、变量名照写）。JSON 字符串里 `code` 用 `\n` 换行，其他字段不要换行。不要写别的字段。

## 检查
    PY=$(ls -d ~/.local/share/uv/python/cpython-3.12*/bin/python3.12 | head -1); "$PY" tiyi/verify_mini.py tiyi/in/mini_N.json

一直改到「通过 X / X」。检查会运行你的 code 跑 tests，并查格式和长度。

## 函数头的类型
写 `code` 时 `def` 那行照常写 `def f(a, b):`，**不用写类型**。全部写完、检查通过以后，`python tiyi/add_typehints.py --write` 会从 tests 自动推出类型（比如 `def f(nums: list[int], k: int) -> int:`），并在 `def` 那一行的解析后面补一句说明类型（所以那一句检查时可以到 320 字）。
