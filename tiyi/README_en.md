# 创造出来的题目的英文版：写作要求

网站每道题有 5 道我们自己编的题：🍼 宝宝题、🧩 热身小题、🔀 变式 1、🔀 变式 2、🏢 大厂面试追问。每张题目卡上会加一个
**🌐 English** 按钮，一按，题目就换成英文。你的工作：把这些题目的**中文题面翻成英文**。

读者是刚学编程的中国学生，想练习读英文题（像 LeetCode 原题那样）。所以英文要：
- **简单、自然、像 LeetCode 的题面**：短句，常用词（return / list / count / position / at most / at least / pair …）；
- **意思一个不差**：条件、保证、交出什么、找不到交出什么、例外情况，全都要翻出来；不要加中文里没有的东西；
- 中文里的比喻照样翻成自然的英文（点名册 → roll book，袋子（集合）→ bag (a set)，记事本（字典）→ notebook (a dictionary)，好朋友 → friend）。

批次文件 `tiyi/in/en_N.txt` 里每道题给了 5 张卡，每张卡的中文字段和它的代码（代码只给你看，帮你理解名字，不用翻）。

## 每道题写一个文件 `tiyi/en/<ID>.json`

范例（已经写好，照这个水平写）：`tiyi/en/two-integer-sum.json`、`tiyi/en/duplicate-integer.json`。

```json
{"id": "two-integer-sum",
 "baby": {"title": "...", "ask": "...", "hint": "..."},
 "mini": {"title": "...", "ask": "...", "hint": "..."},
 "vary": [
  {"title": "...", "ask": "...", "hint": "...", "was": "...", "now": "..."},
  {"title": "...", "ask": "...", "hint": "...", "was": "...", "now": "..."},
  {"title": "...", "ask": "...", "hint": "...", "was": "...", "now": "...", "q": "...", "talk": "..."}
 ]}
```

| 字段 | 是什么 | 英文怎么写 |
|---|---|---|
| `title` | 题目名 | 短，像 LeetCode 题名，每个实词首字母大写（Title Case），比如 `Find the Friend's Position` |
| `ask` | 题面 | 完整翻译，用 You get … / Return … 这种说法 |
| `hint` | 💡 提示 | 完整翻译 |
| `was` / `now` | 变式卡上的「原题：…」「改成：…」 | 只翻内容，不要写 Original: / Now: 这种标签，页面会加 |
| `q` | 🗣️ 面试官的追问 | 口语化的英文问句，用 `?` 结尾 |
| `talk` | 🎤 面试时这样说 | 自然的口语，像在面试里回答，复杂度照写 O(n) 这样 |

## 规则
1. 反引号里的代码**一个字都不改、一个都不能少**：中文里每个 `` `xxx` ``，英文里都要原样出现（比如 `nums`、`target - n`、`seen.add(x)`）。不要给不是代码的词加反引号。
2. **数字都照写阿拉伯数字**：中文里写的 -1、0、2、3 …… 英文里也要有（写 `return -1`，写 3 numbers，不要写 three numbers）。中文里本来就用汉字写的（比如「三次」），英文可以写 three times。
3. 英文里不能留中文字或中文标点（，。：；！？「」（）、）。例子里的值本来是中文的（比如名字 "小明"），放在英文双引号里照抄可以。
4. 不要换行；用 Python 脚本加 `json.dump(..., ensure_ascii=False, indent=1)` 写文件；只写上面这些字段。

## 检查
    PY=$(ls -d ~/.local/share/uv/python/cpython-3.12*/bin/python3.12 | head -1); "$PY" tiyi/verify_en.py tiyi/in/en_N.json

一直改到「通过 X / X」。检查会对字段、长度、有没有漏了代码和数字、有没有留下中文。**意思翻得对不对检查不了，要你自己对照中文想清楚。**
