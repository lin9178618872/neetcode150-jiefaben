# PIPELINE_ext.md: how a 「接着刷」 problem (src `ext`) is built

This is a reference for adding a 4th 题单 the same way the `ext` list was added. It describes the folder as it was on 2026-10-07
(page v81: 665 problems = `nc` 150 + `carl` 111 + `ext` 404).

- Line numbers for `build.rb`, the scripts and `vivid_*.js` refer to those files as they are now.
- Template line numbers refer to **template.before-vivid.html**. That is the file build.sh copies. `template.html` is regenerated
  on every build.
- Run every command from the project root. Python is `PY=$(ls -d ~/.local/share/uv/python/cpython-3.12*/bin/python3.12 | head -1)`
  (build.sh:5).

**Legend.** Each step is marked with one of these kinds:
- **S**: a deterministic script that you can re-run.
- **A**: content written by parallel agents. Each agent works from a batch file and a spec, and runs a verifier until it prints
  「通过 X / X」.
- **H**: done by hand, or with an inline command that is not saved in the folder.

**How the build works.**
1. `./build.sh` runs `cp template.before-vivid.html template.html` (build.sh:6).
2. It then applies 33 `patch_*.py` scripts in order and stops at the first one that fails (build.sh:7-10).
3. `ruby -Eutf-8 -rjson build.rb` (build.sh:11) assembles DATA in this order: data_sorted.json (nc), then newprobs.json (carl), then
   ext3/newset.json (ext).
4. build.rb writes `neetcode150.html`, with `#nc-data` stored as gzip and then base64 (build.rb:326-333, 343-345).
5. build.sh finishes with a JS syntax check (build.sh:12).

**Rebuild after every content step.** Almost every content script reads the **built page**, through
`tiyi/common.py:7-14 page_data()`. New content stays invisible to the next step until `./build.sh` runs again.

```
ext.json / newprobs.json (similar lists) + ext3/lc_all.json
   └─ ext3_fetch.py (S) ─→ ext3/picked.json, ext3/q/<slug>.json
        └─ make_ext_batches.py (S) ─→ ext3/in/batch_N ─→ agents (A) ─→ ext3/sol/<slug>.json ⇄ verify_ext.py
             └─ make_ext_set.py (S) ─→ ext3/newset.json ; trace_ext.py (S) ─→ ext3/traces.json
                  └─ key lines (A) ─→ keylines/ext-<slug>.json            ── ./build.sh ──
tiyi: out → anim → summary, sticker → mini → mini_tr → mini_ex → evo → baby → baby_tr ── build ──
      → vary(+check) → vary_tr → vary3(+check) → vary3_tr → add_typehints → b2m ── build ── → m2s → en
      → kp tags → kp_merge → kp_ex → kp_build ── build ── → freq / zhenti / videos ── final build
```

---

## 1. The DATA entry of an ext problem

All 404 ext entries have every field below. `build.rb` reads `ext3/newset.json` at line 53 and appends it at line 57
(`data.concat(ext_set)`). The fields come from these places:
- **Top-level fields** (`id` through `sols`) are created by `make_ext_set.py:45-50`.
- **`sols[0].tr`** is added at build.rb:55.
- **Everything else** is attached later in build.rb, at the lines shown in the table.

| Field | Example / shape | Comes from | Made by | build.rb |
|---|---|---|---|---|
| `id` | `"ext-contains-duplicate-ii"` | `"ext-" + slug` | make_ext_set.py:45 | 53, 57 |
| `slug` | `"contains-duplicate-ii"` | ext3/picked.json | :45 | 53, 57 (used for the 力扣中文 link and by `common.slug/statement`) |
| `src` | `"ext"` | constant | :45 | must already be set: line 49 (`src ||= "nc"`) runs before the concat |
| `name` | `"Contains Duplicate II"` | ext3/q `title` | :45 | 53, 57 |
| `cn` | `"存在重复元素 II"` | ext3/q `cn` (translatedTitle) | :45 | 188-200 only fills an empty `cn` (does nothing for ext) |
| `n` | `"219"` (string) | ext3/q `n` (questionFrontendId) | :45 | 53, 57 |
| `lc` | `"https://leetcode.com/problems/<slug>/"` | slug | :46 | 60-65 builds the slug index for `go` links |
| `diff` | `"Easy"` / `"Medium"` / `"Hard"` | ext3/q `diff` | :46 | 53, 57 |
| `cat` | `"数组与哈希"` | the first parent's category, mapped by `CAT` (:7-14, falls back to 其他) | :44, :46 | 53, 57 |
| `topics` | `["数组","哈希表","滑动窗口"]` | ext3/q `tags[:4]` | :46 | 53, 57 |
| `rec` | `""` | none | :47 | |
| `brief` | `"一串数字和一个距离 k：…"` | ext3/sol `brief`, with a leading `题意：` stripped | :47 | |
| `from` | `[{"id":"duplicate-integer","n":"217","name":"Contains Duplicate"}]` (at most 4) | picked.json `parents` | :48 | |
| `ext` | `[]` | none | :49 | 59-76 sets `done`/`go`/`paid` on the `ext` items of *other* problems; `go` = this id |
| `sols` | `[sol]` (always exactly one) | see the next table | :34-42 | |
| `ti` | `{one, story, give[], want, ex{src,in,out,why}, watch[], anim:[steps]}` | tiyi/out/<id>.json + tiyi/anim/<id>.json `steps` | A (B1, B2) | 178-187 (183 strips the 打个比方 prefix; 184 env `TY_ANIM_DIR`) |
| `stk` | `{sym:["🗄️","📏"], fx:"window", cap:"相距k内有重复吗"}` | tiyi/sticker/<id>.json | A (B4) | 203-206 |
| `sum` | `{sum, steps[], tricks[], cx, traps[], rhyme}` | tiyi/summary/<id>.json | A (B3) | 209-212 |
| `mini` | `{title, ask, fn, args[], tests[{in,out}], hint, code, bridge}` | tiyi/mini/<id>.json | A (B5) | 215-217 |
| `mini.tr` | `{method, args, ret, steps[{l,d}], trunc, ti}` | tiyi/mini_tr | S (B6) | 219-220 |
| `mini.idea`, `mini.ex[]` | text; one item per code line | tiyi/mini_ex | A (B7) | 222-227 |
| `mini.evo` | `{start, base[], steps[{title,why,how,lines[]}], end}` | tiyi/evo | A (B8) | 230-242 (also sets `sols[0].m`) |
| `mini.m2s` | `{rows:[{m[], s[], why}]}` | tiyi/m2s | A (B16) | 245-256 (also sets `m`; skipped when `NO_M2S=1`) |
| `mini.b2m` | `{rows:[{b[], m[], why}]}` | tiyi/b2m | A (B15) | 267-268 |
| `mini.en`, `baby.en` | `{title, ask, hint}` | tiyi/en `.mini` / `.baby` | A (B17) | 305 / 304 |
| `baby` | `{title, ask, fn, args, tests, hint, code, bridge, idea, ex[]}` | tiyi/baby/<id>.json | A (B9) | 260-263 (only when `mini` exists) |
| `baby.tr` | like `mini.tr` | tiyi/baby_tr | S (B10) | 264-265 |
| `vary[0..1]` | `{was, now, title, ask, fn, tests, hint, code, bridge, idea, ex[], tr, marks{line:kind}, gone[]?}` | tiyi/vary `vars` + tiyi/vary_tr[k] | A (B11) + S (B12) | 273-284 |
| `vary[2]` | same fields plus `q`, `talk` | tiyi/vary3 `var` + tiyi/vary3_tr | A + S (B13) | 286-295 (only attached when tiyi/vary exists) |
| `vary[k].en` | `{title, ask, hint, was, now[, q, talk]}` | tiyi/en `vary[k]` | A (B17) | 306 |
| `kp` | `{baby|mini|sol|v0|v1|v2: {n:[[key,[lines]]], o:[key]}}` | tiyi/kp_out/<id>.json | S kp_build.py (B18) | 310-313 |
| `fq` | `{n, h, lv, c:[[co,when,f6,fa,rank]], o:[[co,score]], on, all}` | freq/freq.json `p[id]` | S freq/build_freq.py (C1) | 317-318 |

`sols[0]` has these fields:

| Field | Example / shape | Comes from | Made by | build.rb |
|---|---|---|---|---|
| `l` `d` `d2` `n` `ms` `mine` | `"py"`, `""`, `""`, `1`, `null`, `false` | constants | make_ext_set.py:34 | |
| `c` | code (trailing newlines stripped) | ext3/sol `code` | :33-34 | |
| `ex` | one string per code line, `""` for a blank line | ext3/sol `lines{"1":…}` | :35 | 80-92 would replace it with explain_kid/<id>.json; there is none for ext |
| `idea`, `cx` | `"准备一本记事本…"`, `"时间 O(n) · 空间 O(n)"` | ext3/sol | :36 | |
| `sk` | `[{l:1,t:"class Solution:",h:false},{l:3,t:"        last_seen = …",h:true},…]` | `build_skeleton.skeleton(code)` | :37-42 | skeletons.json (136-146) has no ext ids |
| `tr` | `{method, args{}, ret, steps[{l, d{}}], trunc[, ops:true]}` | ext3/traces.json[id] | S trace_ext.py | 54-55 |
| `key`, `keysum` | `[{l:5, why:"…", p:"hash-seen"}]`, `"记事本记住…"` | keylines/<id>.json `key` / `summary` | A (A7) | 150-175. See the notes below the table. |
| `m` | `1` | none | none | 237 / 251, set when the evo / m2s line numbers fit the code (otherwise build.rb warns and leaves evo/m2s out) |

How build.rb attaches `key` and `keysum` (150-175):
- Line 153 sets `kl_code[id] = sols[0].c` for ext. Without it, the guard at 163 would skip the key lines, because keyline_all.json
  has no ext code.
- Line 169 drops key lines that are bad or point at a blank line.
- Line 171 keeps `p` if it is in keypat/patterns.json. Otherwise it looks up keypat/assign.json `"<id>#<l>"`.
- Line 172 strips a leading 关键….

**Added on the page.** template.before-vivid.html:756-766 adds `p.i`, `p.hay` (the search text) and `s.lc`, sorts `sols`, and builds
`ALL_CATS[p.src]` with categories in DATA order.

**Per-problem data outside DATA:**
- `#nc-videos` `prob[id] = {v:[keys], q:"LeetCode 219 存在重复元素 II", t:"hash"}` (videos/videos.json; build.rb:335, 343).
- `#nc-kp` `first[src][key] = [id, card]` (tiyi/kp_dict.json; build.rb:314).
- `#nc-zt` rows, which carry the site id (freq/zhenti.json; build.rb:338-341).

**Never in the page:** ext3/q statements, ext3/sol `tests`, tiyi/vary_check and tiyi/vary3_check (brute/gen), and the raw tiyi/kp tags.

---

## 2. Steps for a new problem, in order

### Phase A: the list and its reference solutions (ext3/)

**A1 · H · LeetCode index**
- Output: `ext3/lc_all.json`, a snapshot of `https://leetcode.com/api/problems/all/` (09-29, 4068 rows). No script is kept.
- Shape: `{stat_status_pairs:[{stat:{question__title_slug, frontend_question_id,…}, paid_only, difficulty:{level}}]}`.
- Used by: ext3_fetch.py:4-5 and :14 (drops paid problems), and build.rb:66-69 (`paid` badges).

**A2 · S · Pick the problems and fetch them: `ext3_fetch.py`**
- Inputs:
  - the built page's problems, read in the *old* plain `#nc-data` format (:6-7, see §6);
  - their `p.ext[:10]`, i.e. LeetCode's "similar questions" (nc from ext.json ← ext_raw/; carl from newprobs.json ← ext_raw_new/);
  - lc_all.json.
- Rule (:11-17): keep a slug if it is not already on the site, is in lc_all, and is not `paid_only`. Parents are kept in page order
  together with their position `pos`.
- Output: `ext3/picked.json`, shaped
  `[{"slug","t","d","parents":[{"id":"duplicate-integer","src":"nc","cat":"Arrays & Hashing","name","cn","n":"217","pos":0}]}]`.
  Also `ext3/q/<slug>.json` (see §4). Files that already exist are skipped (:37).
- H: `word-frequency` (a Shell problem with no Python) was removed from picked.json by hand, so 405 fetched became 404. Re-running
  ext3_fetch.py rewrites picked.json and undoes this.

**A3 · S · Solution batches: `make_ext_batches.py`**
- Output: `ext3/in/batch_1..20.json` (`[{"slug","method","classname"}]`, from q.meta, :13) and `batch_N.txt`.
- Each txt block has: the title, cn and difficulty; the tags; the parents; the method or design class; LeetCode's Python header; the
  example input lines; and the statement, marked 「只用来读懂题；不要照抄进任何输出」 (:26-34).
- Batches are balanced by weight: Easy 1, Medium 1.5, Hard 2.3 (:4, :17-21).
- H: batch_13 was re-split into 13a and 13b after its agent stopped.

**A4 · A · Reference solution → `ext3/sol/<slug>.json`.** No README is kept. The spec is verify_ext.py:1-15 plus the batch txt.
- Shape:
  `{"slug","brief":"一串数字和一个距离 k：…","code":"class Solution:\n    def containsNearbyDuplicate(self, nums: list[int], k: int) -> bool:\n…","cx":"时间 O(n) · 空间 O(n)","idea":"准备一本记事本 `last_seen`…","lines":{"1":"…","2":"…"},"tests":[{"args":{"nums":[1,2,3,1],"k":3},"expect":true},{"prelude":"nums = list(range(100000))","call":"Solution().containsNearbyDuplicate(nums, 100000)","expect":false}]}`
- Check: `verify_ext.py ext3/in/batch_N.json` (or `--slug s`). `check_one` (:92-149) requires all of these:
  - the JSON parses and the slug matches;
  - the code compiles and has `class Solution` with `def <method>(` (or `class <classname>`);
  - the code has no `print(`;
  - `brief` is 10–90 characters on one line, `idea` is 20–260 on one line, and `cx` is present;
  - `lines` covers exactly the non-blank lines, each 1–130 characters on one line;
  - 「O(」「复杂度」「哈希」 do not appear in lines, idea or brief (:19);
  - there are at least 2 tests and every one passes (`run_test` :47-89, 6 s each).

**A5 · S · Page set: `make_ext_set.py` → `ext3/newset.json`** (rewrites the whole file)
- Runs `verify_ext.check_one` again (:27-30). Missing or failing problems are skipped with a printed line.
- Builds each §1 entry, including `sk`.
- Sorts by (the ORDER index of the category, the parent's index in data_sorted + newprobs, `pos`) (:15-19, :50-51). This order is
  the category order and each problem's place in the list.
- Needs ext3/in/*.json (for method and classname), picked.json, q and sol.

**A6 · S · Run animation: `trace_ext.py` → `ext3/traces.json`** (rewrites the whole file)
- Shape: `{"ext-…":{"method","args":{"nums":[1,2,3,1],"k":3},"ret":true,"steps":[{"l":3,"d":{…}},…],"trunc":false}}`.
- It runs LeetCode's Example 1: the first `len(params)` lines of q.examples, converted using the q.meta types (:53-60, :147-150).
- Design problems are recorded as `ops` (:110-129).
- Some slugs are hand-coded (:110-145).
- trace_runner limits apply: 260 steps and 5 s.
- Recordings with no steps, or with line numbers past the end of the code, are dropped (:169-173). The result was 404/404, with 27
  cut short and 12 design problems.

**A7 · A · Key lines → `keylines/ext-<slug>.json`**
- Shape: `{"id","summary":"记事本记住每个数最后出现的位置…","key":[{"l":5,"why":"…","p":"hash-seen"},{"l":7,"why":"…","p":"hash-store"}]}`.
- Batches: keyline_ext/batch_1..20.json (`[{id, code}]`) and .txt (header, 题意 = brief, 整体思路 = idea, numbered code).
  **H**: the generator was not kept. Rebuild it from newset.json.
- The list of tricks for `p` is keypat/patterns_for_agents.txt.
- Check: `verify_keylines_ext.py keyline_ext/batch_N.json`. It applies the verify_keylines.py rules:
  - summary is 1–80 characters;
  - there are 1–3 keys;
  - each key line exists, is not blank, is not a trivial `class/def/#/pass/else/try/except/finally` line (:7), and is not repeated;
  - each why is 1–70 characters;
  - there are no ASCII `"`.

  It also requires no 哈希/复杂度/O( in the text, and `p` must be in keypat/patterns.json.

**A8 · H · Wire the list into the page.** This was done once for ext; see §3. The template changes came from patch_ext_list.rb and
patch_anim_label.rb and are already inside template.before-vivid.html. The build.rb changes came from patch_build_ext.rb (→ 52-76)
and patch_build_ext2.rb (→ 54-56, 153, 171).

**A9 · S · `./build.sh`.** The page now has the list, with code, line explanations, idea, skeleton, run animation and key lines.
Everything below reads this page.

### Phase B: the created content for each problem (tiyi/)

Each A step works like this:
1. A batch maker (S) writes `tiyi/in/<prefix>_N.json` (the ids, plus any data the verifier needs) and `.txt` (what the agent reads).
2. One agent per batch follows the README and runs the verifier until it prints 「通过 X / X」.
3. An audit script (S) checks the result.
4. Run `./build.sh`.

In the table, NB is the number of batches the maker writes.

| # | Kind | Content | Batch maker (NB) → prefix | Spec | Output (shape) | Verifier / audit: what it checks | Needs |
|---|---|---|---|---|---|---|---|
| B1 | A | 📖 题意卡 | make_batches.py (20) → `batch` | tiyi/README.md | tiyi/out/<id>.json `{id, one, story, give[], want, ex{src,in,out,why}, watch[]}` | verify.py: exact keys; lengths (one 12–60, story 30–160, want 6–90, give 1–5×4–80 starting with a backticked name, watch ≤3×6–70, ex.in ≤320, out ≤220, why 15–200); `ex.src` is one of the batch examples (「动画」 = sols[0].tr via common.anim_example; 示例N parsed from the statement) and its numbers and strings are copied exactly; no method words unless they are in the statement; no O(/复杂度; listed terms explained in （…） on first use; ≥50 CJK. audit.py re-runs all batches and prints stats. | page `sols[0].tr`, `brief`; statement from ext3/q (common.statement) |
| B1b | S+H+A | fix pass | tiyi/refetch.py → tiyi/q_fix/<slug>.json `{slug, text}`; fix_ids.json (197 ids, 102 of them ext; H); make_fix_batches.py (6) → `fix` | README_fix.md | edits tiyi/out | verify.py `fix_N.json` | B1 |
| B2 | A | 🎬 题意动画 | make_anim_batches.py (20) → `anim` | README_anim.md (+ tiyi/anim_test) | tiyi/anim/<id>.json `{id, steps:[{say, items?:[{name,t,v,hl?,hle?,tag?,note?,bars?,add?,dir?,cyc?}], ans?}]}` | verify_anim.py: 3–10 steps; step 1 has items; item types and sizes (arr ≤40, grid ≤12×12, tree ≤31, …); styles; the ex.in numbers appear in steps 1–2; the last `ans` = ex.out; no spoilers | tiyi/out, q_fix |
| B3 | A | 📝 解题总结 | make_summary_batches.py (16) → `sum` | README_summary.md | tiyi/summary/<id>.json `{id, sum, steps[3–6], tricks[1–3 "名：…"], cx, traps[0–3], rhyme}` | verify_summary.py: lengths; backticked names exist in the code; `cx` keeps the page's O(…) | page sol c/ex/idea/cx/key/keysum; tiyi/out |
| B4 | A | 🏷️ 记忆贴纸 | make_sticker_batches.py (7) → `stk` | README_sticker.md | tiyi/sticker/<id>.json `{id, sym[1–3 emoji], fx, cap}` | verify_sticker.py: emoji only (no flags or skin tones); `fx` is one of 25 actions; `cap` is 2–12 characters; no method words; the first two emoji are unique within the batch. stk_dedupe.py lists clashes across the whole site (the earlier list keeps its sticker) → in/stk_dups.*. verify_sticker_all.py | tiyi/out |
| B5 | A | 🧩 热身小题 | make_mini_batches.py (20) → `mini` | README_mini.md | tiyi/mini/<id>.json `{id, title, ask, fn, args[], tests[2–5 {in:[…], out, anyOrder?}], hint, code (≤15 lines), bridge}` | verify_mini.py: runs the tests in a subprocess (CPU 4 s, 512 MB); imports from an allowed list; `def fn(args)` checked with ast; lengths; written in Chinese | page sol + key; tiyi/out; tiyi/summary |
| B6 | S | mini 🎬 | `tiyi/trace_mini.py` → tiyi/mini_tr/<id>.json | n/a | `{method, args, ret, steps, trunc, ti}` (test 0 unless it is cut short or >120 steps; at most 300 steps) | n/a | B5 |
| B7 | A | 小题答案解析 | make_miniex_batches.py (20) → `miniex` `[{id, code}]` | README_miniex.md | tiyi/mini_ex/<id>.json `{id, idea, ex[one per line]}` | verify_miniex.py: number of ex = number of lines; idea 40–180; each ex 6–120; backticked text appears in the code; Chinese; no English sentences. audit_miniex.py also checks that idea states the example's answer | B5 |
| B8 | A | 🪜 evo | make_evo_batches.py (20) → `evo` `[{id, code, mini_code}]` | README_evo.md | tiyi/evo/<id>.json `{id, start, base[], steps[2–6 {title, why, how, lines[]}], end}` | verify_evo.py: every `evo_common.need_lines` line appears exactly once in base or steps; lengths; backticks | page main sol c + ex; B5 |
| B9 | A | 🍼 宝宝题 | make_baby_batches.py (20) → `baby` | README_baby.md | tiyi/baby/<id>.json `{id, title, ask, fn, args, tests, hint, code, bridge, idea, ex[]}` | verify_baby.py: runs the tests; at most min(7, max(3, mini lines−1)) lines; not identical to the mini; no recursion; bridge quotes a mini line; idea ends with the example's answer; ex rules. audit_baby.py | B5, B7 |
| B10 | S | baby 🎬 | `trace_mini.py baby` → tiyi/baby_tr | n/a | same shape as mini_tr | n/a | B9 |
| | | **./build.sh** | B11 reads `p.sum`, `p.baby.title`, `p.mini.title` from the page | | | | |
| B11 | A | 🔀 一题多变 | make_vary_batches.py (60) → `vary` | README_vary.md | tiyi/vary/<id>.json `{id, vars:[2×{was, now, title, ask, fn, tests[{in:{param:v},out} or {ops,args,out}], hint, code, bridge, idea, ex[]}]}` + tiyi/vary_check/<id>.json `{id, vars:[{brute, gen} or {nocheck}]}` | verify_vary.py: runs the tests, plus 100 random `gen` inputs against `brute` (vary_run.py); keeps ≥ half of the solution's non-blank lines; ex rules (changed lines must not say 「和原题一样」); idea gives the example's answer; the two variants differ. audit_vary.py re-checks everything with 8 threads | page main_solution c/ex/tr, sum, baby/mini titles |
| B12 | S | vary 🎬 + changed-line marks | `tiyi/trace_vary.py [ids]` → tiyi/vary_tr/<id>.json | n/a | `[{tr, marks{"line":kind}, gone[]} ×2]` | n/a | B11 |
| B13 | A+S | 🏢 面试追问 | make_vary3_batches.py (40; copies the blocks from tiyi/in/vary_N.txt and adds the two variants) → `vary3`; then `trace_vary.py vary3 [ids]` → tiyi/vary3_tr | README_vary3.md | tiyi/vary3/<id>.json `{id, var:{…variant fields, q, talk}}` + tiyi/vary3_check/<id>.json `{id, brute, gen}`; vary3_tr `{tr, marks, gone}` | verify_vary3.py: the vary checks, plus q ends with 「？」, talk contains O(, no company names, different from v1 | B11 and its batch txt |
| B14 | S | type hints | `tiyi/add_typehints.py --write` (without `--write` it is a dry run) | n/a | rewrites the def line of the baby and mini code and adds a sentence to that line's ex (baby ex, mini_ex ex); skips headers that already have types | prints the backtick quotes that would stop matching | baby, mini and mini_ex must exist for every tiyi/mini id |
| B15 | A | 🔍 宝宝→热身 | make_b2m_batches.py (40, with draft rows) → `b2m` | README_b2m.md | tiyi/b2m/<id>.json `{id, rows:[{b[], m[], why}]}` | verify_b2m.py: every mini line appears once, in order; every baby line appears at least once; identical lines get their own 「一样」 row; the two def lines are paired; why rules. audit_b2m.py, show_b2m.py | B9, B5 (with types) |
| | | **./build.sh** | B16 reads `p.mini.evo` | | | | |
| B16 | A | 🔍 热身→原题 | make_m2s_batches.py (48, balanced by lines) → `m2s` | README_m2s.md | tiyi/m2s/<id>.json `{id, rows:[{m[], s[], why}]}` | verify_m2s.py: every need_line appears once, in order; every mini line appears at least once; identical rows; the mini def is paired. audit_m2s.py, show_m2s.py | page evo + main sol |
| B17 | A | 🌐 English | make_en_batches.py (56, balanced by text) → `en` | README_en.md | tiyi/en/<id>.json `{id, baby{title,ask,hint}, mini{…}, vary[{…,was,now}×2, {…,q,talk}]}` | verify_en.py: no CJK or Chinese punctuation outside code and quotes; every backticked code span and every number kept; lengths; q ends with ?; talk contains O( | B5, B9, B11, B13 |
| B18a | A | 🆕 tags | make_kp_batches.py (40) → `kp` | README_kp.md + tiyi/kp_taxonomy.json (122 points) | tiyi/kp/<id>.json `{id, cards{baby|mini|sol|v0|v1|v2:[{k, lines[]}]}, new[≤2 {key:"new_…", group, name, tip}]}` | verify_kp.py: 1–5 tags per card; each `k` is in the taxonomy or in `new`; lines are 1–8 valid non-blank line numbers | the code of all six cards |
| B18b | S+H | merge new points | kp_merge.py (with the hand-written kp_renames.json and its FIX dict) → kp_new.json | n/a | n/a | prints the leftovers | B18a |
| B18c | A | 🆕 explanations | `make_kpex_batches.py [prefix] [n]` (only points that have no file yet) → `kpex` | README_kpex.md | tiyi/kp_ex/<key>.json `{key, what, code, out, why}` | verify_kpex.py: runs the code and checks the output equals `out`; lengths; imports | B18b |
| B18d | S | assemble kp | kp_build.py → tiyi/kp_out/<id>.json (all problems) + tiyi/kp_dict.json `{pts, first{src:{key:[id,card]}}}` | n/a | n/a | prints points without an explanation and tags that are unknown (those tags are dropped) | page order + B18a–c |
| | | **./build.sh** | | | | | |
| C1 | S | 考频 / 真题 | freq/build_freq.py → freq/freq.json `{meta, p:{id: fq}}`; freq/build_zhenti.py → freq/zhenti.json | freq/README.md | matches the slug in `p.lc` against the company CSV snapshot | n/a | the page (all problems) |
| C2 | S (+A) | videos | videos/build_videos.py (reads `$TMPDIR/vt/data.json`, page data dumped by hand; calls YouTube oEmbed) → videos/videos.json `prob[id]`; optional notes: make_note_batches.py → videos/notes, verify_notes.py | n/a | 55 of the 404 ext problems have a NeetCode video; the rest get a Bilibili search `q` | n/a | a page dump |
| C3 | S | final | `./build.sh`, then `testkit/run_all.sh` | n/a | n/a | n/a | n/a |

**Dependency order.** These are the minimum points where the page must be rebuilt:
1. Build after A5–A7.
2. Run B1 → B2 → (B3, B4) → B5 → B6/B7 → B8 → B9 → B10.
3. Build.
4. Run B11 → B12 → B13 → B14 → B15.
5. Build.
6. Run B16 → B17 → B18a → B18b → B18c → B18d.
7. Build.
8. Run C1 and C2.
9. Build.

Rebuilding after every step is the safe default.

---

## 3. Where `src` / the list is recognised (checklist for a 4th src)

In this table, `tbv` means template.before-vivid.html.

| File:line | What | What a 4th src needs |
|---|---|---|
| template.before-vivid.html:753 | `ALL_CATS = {nc: [], carl: [], ext: []}` | **Add the key.** Otherwise `ALL_CATS[p.src].find` (763-764) throws and the whole page script stops. |
| tbv:756-766 | categories built in DATA order (first appearance) | the new list's category order = the order of its file (make_ext_set.py:15-16, 50-51 for ext) |
| tbv:768-772 | `LISTS` `{key, label, items}` | add an entry |
| tbv:774-780 | `renderBrandSub`: nc / carl / else (the else text is about ext) | add a branch |
| tbv:781-787 | `renderListSw`: `['nc', 'carl', 'ext']` | add the key (the button text `got / N 掌握` is generic) |
| tbv:809, 897, 938-955, 1009, 1159, 1190, 3058 | restore saved list, filter, search other lists, category nav, key-line category, same-src sort, route switching | generic (keyed by `LISTS` / `ALL_CATS`) |
| tbv:1024, 1025, 1033 | `p.brief` 题意 row; `p.from` 「来自 … 的「做完这题，接着刷」」 links; `p.slug` 力扣中文 link | these render whenever the field is present |
| tbv:1030, 1040-1047 | NeetCode link only for `nc`; 我的解法 (nc) vs 参考解法 (all others); tab labels | fine; patch_pyonly.py:12-26 anchors on this exact text |
| tbv:1458-1481 | `nextHTML`: 1459 `if (p.src === 'ext') return ''` hides 「做完这题，接着刷」 for ext; 1468 uses the `LISTS[q.src].label` of the `go` page | decide whether to hide it for the new list |
| tbv:1761 | anim label `src === 'ext' ? 'LeetCode' : 'NeetCode'` | this code is dead after patch_vivid; edit the live copies in vivid_render.js:90 and vivid_play.js:134 |
| tbv:2523-2540 | `PRE_BY_CAT`: category → 入门基础 module (ext names at 2536-2539) | add the new category names |
| tbv:2545 | `MOD_PROBS` skips `ext` (入门基础 lists only nc + carl) | decide |
| tbv:2551, 2559 | `modProbsHTML` groups only nc and carl | add a group if wanted |
| tbv:2843 | 问答本 table of contents: `ALL_CATS.nc.concat(ALL_CATS.carl, ALL_CATS.ext)` | add it |
| tbv:2336 | Ask-Claude prompt says 「自己在 NeetCode 150 上写过」 | wording only |
| vivid_render.js:90, vivid_play.js:134 | `'ext' ? 'LeetCode' : 'NeetCode'` Example 1 label | add the new src if it uses LeetCode examples |
| vivid_kp.js:15 (17-20, 24, 53) | `KP_BEFORE = {nc: [], carl: ['nc'], ext: ['nc', 'carl']}` (earlier lists → red 「学过了」 chips) | add e.g. `x: ['nc','carl','ext']` |
| vivid_kpuse.js:12, 32 | `['nc', 'carl', 'ext']` (🔗 used in which problems, by list) | add the key |
| vivid_summary.js:9, vivid_evo.js:9 | `nc` vs others | fine |
| build.rb:49 | `src ||= "nc"` runs before the carl/ext concat | the new entries must carry `src` |
| build.rb:52-58 | ext block (newset + traces, then concat) | add a parallel block before line 59 |
| build.rb:59-76 | `done` (nc) / `go` (any other src; the last list wins a duplicate slug) / `paid` | generic |
| build.rb:86, 143, 162 | `src == "carl" ? first : newest` | fine for one solution |
| build.rb:153 | `kl_code[id] = sols[0].c if src == "ext"` | **must include the new src**, or every key line is skipped ("skipped (code changed)", 175) |
| tiyi/common.py:20 | `statement()` reads `ext3/q` if src is ext, else `tiyi/q` | add the new statement directory |
| tiyi/common.py:32-34 | `MANUAL_EX` (keyed by an ext id) | add entries for statements whose examples are not written as 输入/输出 |
| tiyi `LIST = {'nc','carl','ext'}` | make_batches.py:7, make_anim_batches.py:7, make_sticker_batches.py:6, make_summary_batches.py:7, make_mini_batches.py:6, make_miniex_batches.py:7 (imported by make_baby_batches.py:6 and make_vary_batches.py:7), make_evo_batches.py:8, make_b2m_batches.py:9 (imported by make_m2s_batches.py:9, make_en_batches.py:8, make_kp_batches.py:8) | add the label, otherwise KeyError |
| tiyi/kp_build.py:44 | `for src in ('nc', 'carl', 'ext')`: each list is its own course | add it, in course order |
| videos/build_videos.py:117-128 | `CAT[src]` maps category → video topic | add a mapping, otherwise KeyError at :190 |
| make_ext_set.py:7-16, 18-19 | `CAT` / `ORDER` (ext categories); parents must be nc/carl ids | new mapping and order |
| make_keylines_md.py:37 | the 每题关键行.md sections | doc only |
| patch_*.py in build.sh | only patch_pyonly.py:12-26 tests `src` (against `nc`) | none |
| freq/*.py, testkit/* | no src logic (they match by slug or iterate DATA) | none, apart from the test time budgets |

---

## 4. Statements, examples and tests

**Statements**
- Source: the leetcode.cn GraphQL endpoint `POST https://leetcode.cn/graphql/` (ext3_fetch.py:21, 39-42), called with
  `curl -s -m 30 -A Mozilla/5.0`, a `Referer: https://leetcode.cn/problems/<slug>/` header, and 0.35 s between requests. Failures
  are listed, not retried; re-running fetches only the missing files.
- The query asks for `questionFrontendId title translatedTitle difficulty isPaidOnly topicTags{name translatedName} exampleTestcases
  metaData codeSnippets{langSlug code} translatedContent content`.
- `ext3/q/<slug>.json` has these fields:

  | Field | Value |
  |---|---|
  | `slug` | the slug |
  | `n` | the frontend id |
  | `title` | English title |
  | `cn` | Chinese title |
  | `diff` | difficulty |
  | `tags` | Chinese topic names |
  | `examples` | raw exampleTestcases |
  | `meta` | the metaData JSON string |
  | `py` | the python3 snippet |
  | `text` | translatedContent (English content if missing), converted by `to_text` |

- `to_text` (:23-32) converts `<sup>` to `^`, `<img>` to `[图]` and `<li>` to `• `, turns block tags into newlines, strips other
  tags and unescapes entities.
- **Bug:** a bare `<` is eaten as a tag. 28 of the 404 ext texts are cut (for example 「1 <= n」 loses its rest).
  - tiyi/refetch.py:6-16 re-fetched all 665 problems with the bare `<` escaped, into `tiyi/q_fix/<slug>.json {slug, text}`.
  - make_anim_batches.py:11-12 and make_fix_batches.py:18-19 use q_fix.
  - `common.statement()` (:19-30), which make_batches.py uses, still reads ext3/q.
- Candidates come from LeetCode's similar-question lists:
  - nc: ext.json ← ext_raw/<nc id>.json (leetcode.com GraphQL `similarQuestionList`; slugs.tsv maps nc id → slug; no fetch
    script was kept);
  - carl: newprobs.json `ext` ← ext_raw_new/<slug>.json (build_newprobs.rb:23-30).
- Only the first 10 candidates per parent are used (ext3_fetch.py:12). Ext problems themselves have `ext: []`, so no similar lists
  exist for them.
- The statement text never reaches the page. Agents are told not to copy it (make_ext_batches.py:34).

**Examples**
- `q.examples` is LeetCode's exampleTestcases: one JSON value per line, parameters in order, and the examples one after another.
  For contains-duplicate-ii it is `[1,2,3,1]\n3\n[1,0,1,1]\n1\n…`. For design problems, line 1 holds the op names and line 2 the
  args.
- `q.meta` gives `name`, `params[{name,type}]` and `return`, or `classname` for design problems.
- trace_ext.py records **Example 1** (sols[0].tr). The batch txt shows all example inputs to the agents.
- The 题意卡 offers the 「动画」 example (sols[0].tr args and return rendered LeetCode-style, common.py:68-89) and the 示例N examples
  parsed from the text (common.py:36-49, plus `MANUAL_EX`).

**Tests for the reference solutions**
- **How they were made:** agents wrote them in `ext3/sol/<slug>.json` under `tests`.
  - Count: at least 2 are required; in practice 4–13 per solution, 7.1 on average, 2874 in total.
  - Modes: `args` 2125, `call` + `prelude` 708 (large inputs and odd signatures), `ops` 41.
  - `cmp`: exact 2524, check 234, unordered 47, set 43, float 17, any 9. `expect_args` 14, `expect_args_prefix` 5.
  - 386 of the 393 function-style solutions include *every* LeetCode example input. The expected outputs were typed by the agent
    from the statement and the agent's own reasoning. Edge and large cases were made up by the agents.
- **How they were checked:**
  - `verify_ext.run_test` (:47-89) runs `exec` in a copy of `verify_new.NS` (List/Optional/deque/heapq/…/ListNode/TreeNode/Node).
  - `{"__list": …}` and `{"__tree": …}` inputs are built by `verify_new.build`.
  - Each test gets 6 s via SIGALRM, in-process.
  - Results are compared as `plain(got)` vs `want(expect)` according to `cmp`.
  - In-place results are checked with `expect_args` / `expect_args_prefix`.
  - make_ext_set.py:27-30 runs every check again and leaves out any problem that fails.
- **What is not checked:**
  - There is no brute-force or random cross-check for reference solutions (only the variants have `brute`/`gen`). The answers were
    never submitted to LeetCode.
  - trace_ext.py only records Example 1. It does not compare the output.
  - The tests are not shipped in the page.
- **The created cards:**
  - mini and baby tests run in a subprocess with CPU 4 s and 512 MB (verify_mini.py, verify_baby.py).
  - vary and vary3 run their tests plus 100 random brute/gen inputs (vary_run.py).
  - The kp_ex examples are run (verify_kpex.py).
  - testkit/sigchk/check.py runs every card's own answer through pyrun/harness.py: 3325 cards, 14702 tests.

---

## 5. Sizes (measured from the current page)

**Method.** The numbers below come from decoding `#nc-data` with `tiyi/common.page_data()` (read-only).
- Plain = `len(json.dumps(v, ensure_ascii=False, separators=(',',':')).encode())`, the same compact UTF-8 that build.rb's
  `JSON.generate` writes.
- gz = `len(gzip.compress(<JSON list of that field's 404 values>, 9)) / 404`. This approximates each field's share of the compressed
  page; the per-field gz values add up to 9.7 KB against the measured 10.0 KB.
- Base64 adds 4/3 on top of gz.

**Totals per problem.**
- Page: 10,955,957 B. `#nc-data`: 9,064,068 B base64, which is 6,798,051 B gzip and 30,382,935 B of JSON.
- nc: 53.4 KB plain and 11.7 KB gz per problem. carl: 38.0 KB and 9.0 KB.
- **ext: 44,937 B plain (median 41.6 KB, range 23–112 KB) and 10,003 B gz.** The ext list's marginal cost is
  gzip(all) − gzip(without ext), divided by 404. **That is 13,338 B of page per problem.**

| Field (ext average) | Plain B | gz B/problem | Largest parts (plain / gz) |
|---|---:|---:|---|
| `vary` (3 cards) | 22,284 | 4,361 (44%) | ex 3×1,735 / 1,058 · tr 3×2,010 / 484 · en 3×970 / 738 · idea 3×377 / 375 · code 3×767 / 290 · bridge 3×273 / 286 · ask 3×268 / 214 · hint 3×151 / 177 · tests 3×244 / 126 · talk 297 / 106 · marks 3×197 / 95 · now / was 91+61 |
| `mini` | 7,618 | 2,027 (20%) | evo 1,725 / 503 · m2s 1,293 / 350 · ex 1,183 / 284 · b2m 814 / 217 · en 509 / 161 · idea 319 / 119 · tr 685 / 86 · the card itself 977 / 324 |
| `sols` (1 solution) | 6,687 | 1,364 (14%) | ex 1,751 / 492 · tr 2,307 / 214 · idea 424 / 161 · c 715 / 158 · sk 944 / 118 · key 280 / 100 · keysum 108 / 46 · cx 41 / 7 |
| `baby` | 2,512 | 702 (7%) | ex 685 / 150 · en 414 / 130 · idea 273 / 101 · tr 246 / 38 · the card itself 805 / 258 |
| `ti` | 2,807 | 630 (6%) | anim 1,755 / 339 · story / ex / watch / one / give / want 996 / 352 |
| `sum` | 1,174 | 403 (4%) | |
| `kp` | 965 | 72 | compresses well |
| `brief` / `stk` / `fq` / `from` | 142 / 75 / 144 / 94 | 53 / 24 / 18 / 13 | |
| `id slug name cn n lc diff cat topics rec src ext` | ≈235 | ≈60 | |

Outside DATA, each problem also costs about 102 B in `#nc-videos` and a few dozen bytes in `#nc-kp` `first`.

**Estimate for 844 more ext-like problems.**

| | Now | After adding 844 |
|---|---:|---:|
| DATA JSON (parsed in the browser) | 30.4 MB | **68.3 MB** (+37.9 MB) |
| gzip | 6.80 MB | 15.24 MB |
| `#nc-data` (base64) | 9.06 MB | 20.32 MB |
| **Page** | 10.96 MB | **≈ 22.3 MB** (+11.26 MB, plus ≈ 0.1 MB for videos and kp) |

The page would be over the 16 MB artifact limit, which applies to the page and to each text file. See §6.1.

If fields must be dropped, the biggest are:
- `vary`: 44% of the compressed size;
- all English (`en`): 1,029 gz B, about 10%;
- all run recordings (`tr` of sol, mini, baby and vary): 822 gz B, about 8%;
- `evo` + `m2s` + `b2m`: 1,070 gz B, about 11%.

---

## 6. Pitfalls

1. **Page size.** Adding 844 problems makes the page about 22 MB, and the in-browser JSON goes from 30 MB to 68 MB. That is over the
   16 MB limit per page or text file. The data must be split, for example into one published data file per list that the page
   fetches (a published page may fetch its own files). The alternative is to trim fields (see §5).
2. **Scripts that read the pre-zip page** (`<script type="application/json" id="nc-data">`): ext3_fetch.py:6-7, tiyi_fetch.py:4-5
   and make_keylines_md.py:4-8. They crash on the current gzip page. Use `tiyi/common.page_data()` instead.
3. **The fetch eats a bare `<`** (ext3_fetch.py:23-32). Use the `to_text` from tiyi/refetch.py:6-16 when you fetch. Otherwise you
   need the q_fix + fix pass again (B1b), and `common.statement()` must point at the fixed text.
4. **Generator and verifier disagree.**
   - make_summary_batches.py:17 writes sum_N.json without `code`, but verify_summary.py:48 needs `b['code']`. The existing files
     were patched by hand.
   - Importing make_miniex_batches (make_baby_batches.py:6, make_vary_batches.py:7) re-runs it and rewrites tiyi/in/miniex_*.
5. **Every batch maker iterates all page problems** and writes fixed prefixes `tiyi/in/<prefix>_1..NB` (the exceptions are
   make_kpex_batches.py and trace_vary.py `[ids]`). A run for a new list overwrites the old batch files, which audit.py and
   verify_sticker_all.py glob. Add a src/ids filter and a new prefix.
6. **Scripts that rewrite whole files** (re-running them touches every problem):

   | Script | Rewrites |
   |---|---|
   | ext3_fetch.py | picked.json (undoes the hand edit) |
   | make_ext_batches.py | ext3/in/batch_1..20 |
   | make_ext_set.py | newset.json (re-verifies, re-sorts) |
   | trace_ext.py | ext3/traces.json |
   | trace_runner.py main | traces.json |
   | build_skeleton.py main | skeletons.json |
   | make_keyline_batches.rb | keyline_all.json + keyline_in/ |
   | keypat_build.py | keypat/patterns.json, assign.json |
   | trace_mini.py | all mini_tr or baby_tr |
   | trace_vary.py | all, unless ids are given |
   | add_typehints.py --write | all untyped baby/mini/mini_ex; the `.before-types` backups are made only once |
   | kp_merge.py | kp_new.json, kp_renames.json |
   | kp_build.py | all kp_out + kp_dict.json |
   | freq/build_freq.py, freq/build_zhenti.py | freq.json, zhenti.json |
   | videos/build_videos.py | videos.json (network) |

7. **Ordering.**
   - Rebuild before every step that reads the page (§2).
   - make_vary3_batches.py needs the tiyi/in/vary_*.txt files from the same vary run.
   - vary3 is attached only if tiyi/vary exists (build.rb:286 is inside the vary loop).
   - add_typehints must run after baby, mini and mini_ex exist for **every** tiyi/mini id (it opens all three), and before
     b2m/m2s/en/kp, which quote the def lines.
   - kp_merge → kp_ex → kp_build must come last, because DATA order defines `first`.
   - freq, zhenti and videos read the built page: build, run them, then build again.
   - In build.rb, the new list's block goes after line 51 and before 59 and 153. The Java drop at line 324 must stay last.
8. **Stale line numbers.** Changing a reference solution's code invalidates `ex` (one entry per line), the key lines `l`, evo
   `base/lines`, m2s `s`, the kp `sol` lines, the vary `marks` and the recordings. build.rb only guards the key lines (163) and
   evo/m2s that point past the end (236-241, 250-255). Re-run make_ext_set.py, trace_ext.py, trace_vary.py and kp_build.py, and
   review the rest.
9. **Hard-coded lists of lists** (§3): the template's `ALL_CATS` (an unknown src gives a blank page), the tiyi `LIST` dicts and the
   videos `CAT` (KeyError), `KP_BEFORE`, kpuse, kp_build.py:44, build.rb:153 (key lines silently skipped), and common.py:20.
10. **Hard-coded ids and counts.**
    - Special cases: trace_ext.py:110-145, common.py `MANUAL_EX`, make_vary_batches.py `SPECIAL` (:39-43).
    - `SEEDS` in about 10 batch makers.
    - Hand-made lists: fix_ids.json, kp_renames.json, the kp_merge `FIX` dict.
    - Counts: verify_sticker_all.py:14 expects 665; the ext3_fetch docstring says 405; the testkit/run_all.sh time budgets were sized
      for 665 problems.
11. **make_ext_set.py assumes nc/carl parents.** `order_ids.index` (:18-19, 50) raises if a parent is an ext problem, and `CAT`
    (:7-14) knows only nc and carl category names (anything else becomes 其他).
12. **Duplicates.** build.rb:60-65 keeps the last non-nc page for a slug, and ids must be unique (`byId`). Exclude slugs already in
    nc, carl and ext, as ext3_fetch.py:14 did for nc and carl. Stickers' first two emoji must be unique across all problems (1509
    after the new list), so run stk_dedupe.py early.
13. **Anchored template patches.** The patches use `sub`/`cut` with `assert count == 1`. Editing template.before-vivid.html text
    that a later patch matches breaks build.sh; for example patch_pyonly.py:12-26 matches 758-760 and 1040-1047. The one-off `.rb`
    patches (patch_ext_list.rb, patch_build_ext*.rb, patch_anim_label.rb) are already applied and cannot be re-run.
14. **Agents.**
    - At most 20 run at once. Agents cut off by usage limits left batches unfinished; they were re-split by hand into ext3/in
      batch_13a/13b and tiyi/in varyR_1..12 (134 ext ids from vary_42..60).
    - make_ext_set.py silently drops unfinished problems (it prints 没做完).
    - verify_ext.py and trace_ext.py run solutions in-process, with SIGALRM as the only limit and no CPU or memory cap.

---

### Appendix: carl vs ext artifacts (two ways to add a list)

| Step | carl (代码随想录) | ext (接着刷) |
|---|---|---|
| list | build_carl_list.rb ($TMPDIR/carl.txt + lcall.json) → carl_todo.json; carl_categories.rb, carl_fill_cats.rb (+tags_raw/) | ext3_fetch.py → ext3/picked.json |
| statements | none while solving; tiyi/q later (tiyi_fetch.py) | ext3/q (fetched up front) |
| batches / solutions / check | make_batches.rb → newsol_in/; newsol/<slug>.json; verify_new.py | make_ext_batches.py → ext3/in/; ext3/sol/; verify_ext.py |
| page set | build_newprobs.rb → newprobs.json (traces from trace_new.py, `ext` from ext_raw_new) | make_ext_set.py → ext3/newset.json (+ trace_ext.py, attached at build.rb:54) |
| 小学生 line explanations | rewritten later in explain_kid/<id>.json (verify_kid.py) | written kid-style directly in ext3/sol |
| skeleton / key lines | skeletons.json; keyline_in → keylines, code from keyline_all.json | inside newset; keyline_ext → keylines, code from the page (build.rb:153) |
