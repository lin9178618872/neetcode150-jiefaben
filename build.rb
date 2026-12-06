# Builds neetcode150.html from template.html + data_sorted.json + explain/*.json
# usage: ruby -Eutf-8 -rjson build.rb
data = JSON.parse(File.read("data_sorted.json", encoding: "utf-8"))
# 纯 Python (the user asked for a Python-only site): a problem solved only in Java gets a Python reference solution
# (py_ref/<id>.py, written by Claude the same way as the Java one, marked "ref"), added at the end of its list so the
# per-index explanation files below still find their own solutions; the Java ones are left out at the very end
data.each do |p|
  f = "py_ref/#{p['id']}.py"
  next unless File.exist?(f) && p["sols"].none? { |s| s["l"] == "py" }
  p["sols"] << {"c" => File.read(f, encoding: "utf-8").sub(/\n+\z/, ""), "l" => "py", "ref" => true}
end
added = 0
data.each do |p|
  p["sols"].each_with_index do |s, i|
    f = "explain/#{p["id"]}__#{i}.json"
    next unless s["l"] == "py" && File.exist?(f)
    j = JSON.parse(File.read(f, encoding: "utf-8"))
    lines = j["lines"] || {}
    s["ex"] = s["c"].split("\n", -1).each_index.map { |k| (lines[(k + 1).to_s] || "").strip }
    s["idea"] = j["idea"].to_s.strip
    s["cx"] = j["cx"].to_s.strip
    added += 1
  end
end
# attach LeetCode number + similar problems
exts = File.exist?("ext.json") ? JSON.parse(File.read("ext.json", encoding: "utf-8")) : {}
withext = 0
data.each do |p|
  e = exts[p["id"]]
  next unless e
  p["n"] = e["n"]
  p["ext"] = e["sims"]
  withext += 1 unless (e["sims"] || []).empty?
end

# attach each problem's recorded run (NeetCode Example 1, newest Python solution)
traces = File.exist?("traces.json") ? JSON.parse(File.read("traces.json", encoding: "utf-8")) : {}
traced = 0
data.each do |p|
  tr = traces[p["id"]]
  next unless tr && tr["steps"]
  pys = p["sols"].select { |s| s["l"] == "py" }
  next if pys.empty?
  pys.max_by { |s| [s["d2"], s["d"]] }["tr"] = tr
  traced += 1
end

# the 代码随想录 problems you haven't done (my own solutions, clearly labelled in the page)
data.each { |p| p["src"] ||= "nc" }
extra = File.exist?("newprobs.json") ? JSON.parse(File.read("newprobs.json", encoding: "utf-8")) : []
data.concat(extra)
# the third list, 「接着刷」: unsolved 「做完这题，接着刷」 problems with reference solutions (make_ext_set.py)
ext_set = File.exist?("ext3/newset.json") ? JSON.parse(File.read("ext3/newset.json", encoding: "utf-8")) : []
ext_tr = File.exist?("ext3/traces.json") ? JSON.parse(File.read("ext3/traces.json", encoding: "utf-8")) : {}
ext_set.each { |p| t = ext_tr[p["id"]]; p["sols"][0]["tr"] = t if t }
puts "接着刷 animations: #{ext_set.count { |p| p["sols"][0]["tr"] }}"
data.concat(ext_set)
puts "接着刷 problems: #{ext_set.size}"
# the fourth list, 🏢 大厂真题: the big companies' problems the site did not have (zt/make_set.py, zt/trace.py); they go into
# their own data files at the end (the page alone would pass 16 MB)
zt_set = File.exist?("zt/newset.json") ? JSON.parse(File.read("zt/newset.json", encoding: "utf-8")) : []
zt_tr = File.exist?("zt/traces.json") ? JSON.parse(File.read("zt/traces.json", encoding: "utf-8")) : {}
zt_set.each { |p| t = zt_tr[p["id"]]; p["sols"][0]["tr"] = t if t }
data.concat(zt_set)
puts "大厂真题 problems: #{zt_set.size} (animations: #{zt_set.count { |p| p["sols"][0]["tr"] }})"
# every 「做完这题，接着刷」 item: done in your 150 / has a page in one of the lists / needs LeetCode Premium
slug_of = ->(p) { p["lc"].to_s[%r{problems/([^/]+)}, 1] }
nc_by_slug, page_by_slug = {}, {}
data.each do |p|
  s = slug_of.(p) or next
  if p["src"] == "nc" then nc_by_slug[s] = p["id"] else page_by_slug[s] = p["id"] end
end
paid = {}
if File.exist?("ext3/lc_all.json")
  JSON.parse(File.read("ext3/lc_all.json", encoding: "utf-8"))["stat_status_pairs"].each { |x| paid[x["stat"]["question__title_slug"]] = true if x["paid_only"] }
end
data.each do |p|
  (p["ext"] || []).each do |x|
    x["done"] = nc_by_slug[x["s"]] if nc_by_slug[x["s"]]
    x["go"] = page_by_slug[x["s"]] if page_by_slug[x["s"]] && !x["done"]
    x["paid"] = true if paid[x["s"]]
  end
end

# the 小学生版 line explanations (explain_kid/<id>.json) replace the old ones on each problem's main solution;
# the old ones stay in explain/ and newprobs.json
kid_n = 0
data.each do |p|
  f = "explain_kid/#{p['id']}.json"
  next unless File.exist?(f)
  pys = p["sols"].select { |s| s["l"] == "py" }
  pys = p["sols"] if pys.empty?          # a problem solved only in Java (merge-k-sorted-linked-lists): its newest Java one
  target = p["src"] == "carl" ? pys.first : pys.max_by { |s| [s["d2"].to_s, s["d"].to_s] }
  j = JSON.parse(File.read(f, encoding: "utf-8"))
  lines = j["lines"] || {}
  target["ex"] = target["c"].split("\n", -1).each_index.map { |k| (lines[(k + 1).to_s] || "").strip }
  target["idea"] = j["idea"].to_s.strip unless j["idea"].to_s.strip.empty?
  kid_n += 1
end
puts "kid explanations: #{kid_n}"
# v142: the one Python solution with no 时间 / 空间 line (merge-k-sorted-linked-lists' reference one, written by hand)
SOL_CX_FIX = {"merge-k-sorted-linked-lists" => "时间 O(N log k) · 空间 O(k)（N 是所有链表的节点总数，k 是链表条数：堆里最多放 k 个节点）"}
data.each { |p| f = SOL_CX_FIX[p["id"]]; p["sols"].each { |s| s["cx"] = f if f && s["l"] == "py" && s["cx"].to_s.empty? } }
# the older Python versions of each NeetCode problem (tabs 第 2 版…): explain_kid/<id>__<solution index>.json
kid_old = 0
data.each do |p|
  next unless p["src"] == "nc"
  p["sols"].each_with_index do |s, i|
    f = "explain_kid/#{p['id']}__#{i}.json"
    next unless s["l"] == "py" && File.exist?(f)
    j = JSON.parse(File.read(f, encoding: "utf-8"))
    lines = j["lines"] || {}
    s["ex"] = s["c"].split("\n", -1).each_index.map { |k| (lines[(k + 1).to_s] || "").strip }
    s["idea"] = j["idea"].to_s.strip unless j["idea"].to_s.strip.empty?
    kid_old += 1
  end
end
puts "kid explanations (older versions): #{kid_old}"

# the 入门基础 modules, in learning order
BASICS_ORDER = %w[py-basics py-collections complexity arrays-strings two-pointers-window binary-search
                  hash-stack-queue linked-list tree-recursion backtracking dp graph-greedy-heap
                  how-to-practice roadmap]
basics = BASICS_ORDER.map do |id|
  f = "basics/#{id}.json"
  File.exist?(f) ? JSON.parse(File.read(f, encoding: "utf-8")) : nil
end.compact
# each teaching point carries the exact problems that use it
mapped = 0
basics.each do |m|
  f = "secmap/#{m['id']}.json"
  next unless File.exist?(f)
  (JSON.parse(File.read(f, encoding: "utf-8"))["sections"] || {}).each do |idx, items|
    sec = (m["sections"] || [])[idx.to_i]
    next unless sec
    sec["probs"] = items
    mapped += 1
  end
end

basics_json = JSON.generate(basics).gsub("</", "<\\/")
btraces = File.exist?("basics_traces.json") ? JSON.parse(File.read("basics_traces.json", encoding: "utf-8")) : {}
btraces_json = JSON.generate(btraces).gsub("</", "<\\/")

# attach the memorisation skeletons (derived from each solution own syntax tree)
skels = File.exist?("skeletons.json") ? JSON.parse(File.read("skeletons.json", encoding: "utf-8")) : {}
skel_n = 0
data.each do |p|
  sk = skels[p["id"]]
  next unless sk
  pys = p["sols"].select { |s| s["l"] == "py" }
  next if pys.empty?
  target = p["src"] == "carl" ? pys.first : pys.max_by { |s| [s["d2"].to_s, s["d"].to_s] }
  target["sk"] = sk
  skel_n += 1
end

# attach the key lines (the 1-3 lines that carry the idea) to the same solution as the skeleton
# which shared trick each key line uses (keypat/assign.json: "<id>#<line>" => trick id)
pat_of = File.exist?("keypat/assign.json") ? JSON.parse(File.read("keypat/assign.json", encoding: "utf-8")) : {}
pats_json = (File.exist?("keypat/patterns.json") ? File.read("keypat/patterns.json", encoding: "utf-8") : "{}").then { |s| JSON.generate(JSON.parse(s)).gsub("</", "<\\/") }
kl_code = File.exist?("keyline_all.json") ? JSON.parse(File.read("keyline_all.json", encoding: "utf-8")).to_h { |r| [r["id"], r["code"]] } : {}
data.each { |p| kl_code[p["id"]] = p["sols"][0]["c"] if p["src"] == "ext" || p["src"] == "zt" }
pat_ids = JSON.parse(pats_json.gsub("<\\/", "</")).keys
keyed = 0
key_skipped = []
data.each do |p|
  f = "keylines/#{p['id']}.json"
  next unless File.exist?(f)
  pys = p["sols"].select { |s| s["l"] == "py" }
  next if pys.empty?
  target = p["src"] == "carl" ? pys.first : pys.max_by { |s| [s["d2"].to_s, s["d"].to_s] }
  if kl_code[p["id"]] != target["c"]
    key_skipped << p["id"]
    next
  end
  lines = target["c"].split("\n", -1)
  kj = JSON.parse(File.read(f, encoding: "utf-8"))
  keys = (kj["key"] || []).select { |k| k["l"].is_a?(Integer) && k["l"].between?(1, lines.size) && !lines[k["l"] - 1].strip.empty? }
  next if keys.empty?
  target["key"] = keys.map { |k| h = {"l" => k["l"], "why" => k["why"].to_s.strip}; pt = (pat_ids.include?(k["p"]) ? k["p"] : nil) || pat_of["#{p["id"]}#" + k["l"].to_s]; h["p"] = pt if pt; h }
  target["keysum"] = kj["summary"].to_s.strip.sub(/\A关键(?:就一句|就是|是|在于)?[：:，,]?\s*/, "")  # the card label already says 这题的关键
  keyed += 1
end
puts "key lines: #{keyed}" + (key_skipped.empty? ? "" : "; skipped (code changed): #{key_skipped.join(', ')}")

# the 小学生版 「题目在说什么」 card of every problem (tiyi/out/<id>.json, written from the leetcode.cn / NeetCode statement)
ti_n = 0
data.each do |p|
  f = "tiyi/out/#{p['id']}.json"
  next unless File.exist?(f)
  p["ti"] = JSON.parse(File.read(f, encoding: "utf-8")).reject { |k, _| k == "id" }
  p["ti"]["story"] = p["ti"]["story"].to_s.sub(/\A(?:打个比方|打比方|比方说)[：:，,]\s*/, "")   # the row label already says 打个比方
  af = "#{ENV['TY_ANIM_DIR'] || 'tiyi/anim'}/#{p['id']}.json"   # 🎬 题意动画: the card's example acted out step by step
  p["ti"]["anim"] = JSON.parse(File.read(af, encoding: "utf-8"))["steps"] if File.exist?(af)
  ti_n += 1
end
# the NeetCode problems' Chinese titles (leetcode.cn), so they show and can be searched like the other two lists
cn_n = 0
data.each do |p|
  next if p["cn"] && !p["cn"].empty?
  slug = p["lc"].to_s[%r{problems/([^/]+)}, 1]
  f = "tiyi/q/#{slug}.json"
  next unless slug && File.exist?(f)
  cn = JSON.parse(File.read(f, encoding: "utf-8"))["cn"].to_s.strip
  next if cn.empty?
  p["cn"] = cn
  cn_n += 1
end
puts "Chinese titles added: #{cn_n}"
puts "题意 cards: #{ti_n}; with animation: #{data.count { |p| p["ti"] && p["ti"]["anim"] }}"
# 🏷️ the memory sticker of every problem (tiyi/sticker/<id>.json): a stand-in object, a little motion, a slogan
data.each do |p|
  f = "tiyi/sticker/#{p['id']}.json"
  p["stk"] = JSON.parse(File.read(f, encoding: "utf-8")).reject { |k, _| k == "id" } if File.exist?(f)
end
puts "memory stickers: #{data.count { |p| p["stk"] }}"
# 📝 the solution summary of every problem (tiyi/summary/<id>.json), shown under the code
data.each do |p|
  f = "tiyi/summary/#{p['id']}.json"
  p["sum"] = JSON.parse(File.read(f, encoding: "utf-8")).reject { |k, _| k == "id" } if File.exist?(f)
end
puts "solution summaries: #{data.count { |p| p["sum"] }}"
# 🧩 the warm-up mini problem of every problem (tiyi/mini/<id>.json; each reference answer was run on its tests)
data.each do |p|
  f = "tiyi/mini/#{p['id']}.json"
  p["mini"] = JSON.parse(File.read(f, encoding: "utf-8")).reject { |k, _| k == "id" } if File.exist?(f)
  # 🎬 how its reference answer runs on one test, step by step (tiyi/trace_mini.py)
  t = "tiyi/mini_tr/#{p['id']}.json"
  p["mini"]["tr"] = JSON.parse(File.read(t, encoding: "utf-8")) if p["mini"] && File.exist?(t)
  # 📖 the answer's idea and one explanation per code line (tiyi/mini_ex, checked by tiyi/verify_miniex.py)
  x = "tiyi/mini_ex/#{p['id']}.json"
  if p["mini"] && File.exist?(x)
    j = JSON.parse(File.read(x, encoding: "utf-8"))
    p["mini"]["idea"] = j["idea"]
    p["mini"]["ex"] = j["ex"]
  end
  # 🪜 how the warm-up answer grows into the original solution (tiyi/evo, checked by tiyi/verify_evo.py). Its line numbers are
  # lines of the solution the warm-up was made from — the one with a recording, else the first Python one: marked "m"
  e = "tiyi/evo/#{p['id']}.json"
  if p["mini"] && File.exist?(e)
    main = p["sols"].find { |s| s["tr"] } || p["sols"].find { |s| s["l"] == "py" } || p["sols"][0]
    j = JSON.parse(File.read(e, encoding: "utf-8"))
    n = main["c"].split("\n", -1).length
    past = ([j["base"]] + j["steps"].map { |s| s["lines"] }).flatten.select { |x| x > n }
    if past.empty?
      main["m"] = 1
      p["mini"]["evo"] = j.reject { |k, _| k == "id" }
    else
      warn "evo #{p['id']}: lines past the end of the solution #{past.take(5)} — left out"
    end
  end
  # 🔍 the 热身小题 answer and that same solution side by side, row by row, with a note for every change (tiyi/m2s, checked by
  # tiyi/verify_m2s.py; its s lines are lines of the solution marked "m")
  d = "tiyi/m2s/#{p['id']}.json"
  if p["mini"] && File.exist?(d) && !ENV["NO_M2S"]       # NO_M2S=1 ./build.sh: leave the 热身小题 → 原题 tables out
    main = p["sols"].find { |s| s["tr"] } || p["sols"].find { |s| s["l"] == "py" } || p["sols"][0]
    j = JSON.parse(File.read(d, encoding: "utf-8"))
    n = main["c"].split("\n", -1).length
    if j["rows"].all? { |r| r["s"].all? { |x| x <= n } }
      main["m"] = 1
      p["mini"]["m2s"] = j.reject { |k, _| k == "id" }
    else
      warn "m2s #{p['id']}: lines past the end of the solution — left out"
    end
  end
end
# 🍼 the baby question above the warm-up (tiyi/baby/<id>.json, run and checked by tiyi/verify_baby.py; with its idea and line
# explanations) and how its answer runs on one test (tiyi/trace_mini.py baby → tiyi/baby_tr)
data.each do |p|
  f = "tiyi/baby/#{p['id']}.json"
  next unless p["mini"] && File.exist?(f)
  p["baby"] = JSON.parse(File.read(f, encoding: "utf-8")).reject { |k, _| k == "id" }
  t = "tiyi/baby_tr/#{p['id']}.json"
  p["baby"]["tr"] = JSON.parse(File.read(t, encoding: "utf-8")) if File.exist?(t)
  # 🔍 the 宝宝题 answer and the 热身小题 answer side by side, row by row, with a note for every change (tiyi/b2m, checked by tiyi/verify_b2m.py)
  d = "tiyi/b2m/#{p['id']}.json"
  p["mini"]["b2m"] = JSON.parse(File.read(d, encoding: "utf-8")).reject { |k, _| k == "id" } if File.exist?(d)
end
puts "baby questions: #{data.count { |p| p["baby"] }} (with an answer animation: #{data.count { |p| p["baby"] && p["baby"]["tr"] }}; compared with the warm-up: #{data.count { |p| p["mini"] && p["mini"]["b2m"] }}; warm-ups compared with the solution: #{data.count { |p| p["mini"] && p["mini"]["m2s"] }})"
# 🔀 一题多变: two variants of every problem, each its own solution with a few lines changed (tiyi/vary, run and checked by
# tiyi/verify_vary.py), with how each runs on one test and which lines changed (tiyi/trace_vary.py → tiyi/vary_tr)
data.each do |p|
  f = "tiyi/vary/#{p['id']}.json"
  next unless File.exist?(f)
  vs = JSON.parse(File.read(f, encoding: "utf-8"))["vars"]
  t = "tiyi/vary_tr/#{p['id']}.json"
  trs = File.exist?(t) ? JSON.parse(File.read(t, encoding: "utf-8")) : []
  vs.each_with_index do |v, k|
    x = trs[k] || {}
    v["tr"] = x["tr"] if x["tr"]
    v["marks"] = x["marks"] if x["marks"] && !x["marks"].empty?
    v["gone"] = x["gone"] if x["gone"] && !x["gone"].empty?
  end
  # 🏢 the interviewer's follow-up (tiyi/vary3, checked by tiyi/verify_vary3.py; recorded by tiyi/trace_vary.py vary3): the third
  f3 = "tiyi/vary3/#{p['id']}.json"
  if File.exist?(f3)
    v = JSON.parse(File.read(f3, encoding: "utf-8"))["var"]
    t3 = "tiyi/vary3_tr/#{p['id']}.json"
    x = File.exist?(t3) ? JSON.parse(File.read(t3, encoding: "utf-8")) : {}
    v["tr"] = x["tr"] if x["tr"]
    v["marks"] = x["marks"] if x["marks"] && !x["marks"].empty?
    v["gone"] = x["gone"] if x["gone"] && !x["gone"].empty?
    vs << v
  end
  p["vary"] = vs
end
puts "variants (一题多变): #{data.count { |p| p["vary"] }} problems, #{data.sum { |p| (p["vary"] || []).size }} variants (with an answer animation: #{data.sum { |p| (p["vary"] || []).count { |v| v["tr"] } }}; interview follow-ups: #{data.count { |p| (p["vary"] || []).size > 2 }})"
# 🌐 the created problems in English, at a button on each card (tiyi/en, checked by tiyi/verify_en.py)
data.each do |p|
  f = "tiyi/en/#{p['id']}.json"
  next unless File.exist?(f)
  j = JSON.parse(File.read(f, encoding: "utf-8"))
  p["baby"]["en"] = j["baby"] if p["baby"]
  p["mini"]["en"] = j["mini"] if p["mini"]
  (p["vary"] || []).each_with_index { |v, k| v["en"] = j["vary"][k] if j["vary"][k] }
end
puts "created problems in English: #{data.sum { |p| [p["baby"], p["mini"], *(p["vary"] || [])].count { |c| c && c["en"] } }} cards"
# 🤔 例子讲解: one kid-level explanation per example of every card, why it gives its answer (tiyi/exwhy, checked by
# tiyi/verify_exwhy.py); the page shows it at the card's 🤔 为什么？ button (no Claude needed)
data.each do |p|
  f = "tiyi/exwhy/#{p['id']}.json"
  next unless File.exist?(f)
  j = JSON.parse(File.read(f, encoding: "utf-8"))
  p["baby"]["why"] = j["baby"] if p["baby"] && j["baby"]
  p["mini"]["why"] = j["mini"] if p["mini"] && j["mini"]
  (p["vary"] || []).each_with_index { |v, k| v["why"] = j["vary"][k] if j["vary"] && j["vary"][k] }
end
puts "example explanations (例子讲解): #{data.sum { |p| [p["baby"], p["mini"], *(p["vary"] || [])].sum { |c| c && c["why"] ? c["why"].size : 0 } }}"
# 📝 总结: how the 🍼 card becomes the 🧩 one (baby.s2) and how 「我的解法」 becomes each 🔀/🏢 card (vary[k].s2) — tiyi/sum2/<id>.json,
# written by agents (tiyi/README_sum2.md, checked by tiyi/verify_sum2.py)
data.each do |p|
  f = "tiyi/sum2/#{p['id']}.json"
  next unless File.exist?(f)
  j = JSON.parse(File.read(f, encoding: "utf-8"))
  p["baby"]["s2"] = j["b2m"] if p["baby"] && j["b2m"]
  (p["vary"] || []).each_with_index { |v, k| v["s2"] = j["vary"][k] if j["vary"] && j["vary"][k] }
end
puts "how-it-changed summaries (总结): #{data.sum { |p| [p["baby"], *(p["vary"] || [])].count { |c| c && c["s2"] } }}"
# 🔗 v109: the ★ lines that had no 招式 get the one from keypat/assign2.json (keypat/merge2.py), so every ★ line can list the
# other problems using the same move
pat_of2 = File.exist?("keypat/assign2.json") ? JSON.parse(File.read("keypat/assign2.json", encoding: "utf-8")) : {}
data.each do |p|
  s = (p["sols"] || []).find { |x| x["key"].is_a?(Array) && !x["key"].empty? }
  next unless s
  s["key"].each { |k| pt = pat_of2["#{p['id']}##{k['l']}"]; k["p"] = pt if !k["p"] && pt && pat_ids.include?(pt) }
end
puts "★ lines with a 招式 (同一招): #{data.sum { |p| s = (p["sols"] || []).find { |x| x["key"].is_a?(Array) && !x["key"].empty? }; s ? s["key"].count { |k| k["p"] } : 0 }} of #{data.sum { |p| s = (p["sols"] || []).find { |x| x["key"].is_a?(Array) && !x["key"].empty? }; s ? s["key"].size : 0 }}"
# ⭐ 关键行的用法: 平时怎么用 (how) and 什么情况用 (when) for every ★ line of the key solution — tiyi/kuse/<id>.json (agents,
# tiyi/README_kuse.md, checked by tiyi/verify_kuse.py); `use` follows the order of s["key"]
data.each do |p|
  f = "tiyi/kuse/#{p['id']}.json"
  s = (p["sols"] || []).find { |x| x["key"].is_a?(Array) && !x["key"].empty? }
  next unless s && File.exist?(f)
  use = JSON.parse(File.read(f, encoding: "utf-8"))["use"] || []
  next unless use.size == s["key"].size
  # kept beside the key (s["kx"][i] for s["key"][i]) and packed with the solution's other details (HEAVY_S), read only when opened;
  # the examples of each (v106: hx = a small Python example, ho = what it prints, wx = a small problem) from tiyi/kuse2/<id>.json
  f2 = "tiyi/kuse2/#{p['id']}.json"
  ex = File.exist?(f2) ? (JSON.parse(File.read(f2, encoding: "utf-8"))["ex"] || []) : []
  ex = [] unless ex.size == s["key"].size
  s["kx"] = use.each_with_index.map { |u, i| {"how" => u["how"], "when" => u["when"]}.merge(ex[i] ? ex[i].slice("hx", "ho", "wx") : {}) }
  # v107 👣 一步一步: the code example recorded line by line (tiyi/kuse_steps.py → tiyi/kuse_tr/<id>.json: {steps, cut}) and the
  # problem example worked through by hand (agents → tiyi/kuse3/<id>.json: ws = [steps…] per key line)
  f3 = "tiyi/kuse_tr/#{p['id']}.json"
  trs = File.exist?(f3) ? (JSON.parse(File.read(f3, encoding: "utf-8"))["tr"] || []) : []
  f4 = "tiyi/kuse3/#{p['id']}.json"
  wss = File.exist?(f4) ? (JSON.parse(File.read(f4, encoding: "utf-8"))["ws"] || []) : []
  s["kx"].each_with_index do |x, i|
    x["st"] = trs[i] if x["hx"] && trs.size == s["key"].size && trs[i] && !trs[i]["mismatch"]
    x["ws"] = wss[i] if wss.size == s["key"].size && wss[i].is_a?(Array)
  end
end
puts "key-line usage (用法): #{data.sum { |p| (p["sols"] || []).sum { |s| (s["kx"] || []).size } }} (with examples: #{data.sum { |p| (p["sols"] || []).sum { |s| (s["kx"] || []).count { |x| x["hx"] } } }}, recorded step by step: #{data.sum { |p| (p["sols"] || []).sum { |s| (s["kx"] || []).count { |x| x["st"] } } }}, worked through: #{data.sum { |p| (p["sols"] || []).sum { |s| (s["kx"] || []).count { |x| x["ws"] } } }})"
# 📚 原题的例子: every official example of the statement with its kid-level explanation (tiyi/exo_build.py → tiyi/exo.json)
exo = File.exist?("tiyi/exo.json") ? JSON.parse(File.read("tiyi/exo.json", encoding: "utf-8")) : {}
data.each { |p| p["exo"] = exo[p["id"]] if exo[p["id"]] }
puts "original examples (原题的例子): #{data.sum { |p| (p["exo"] || []).size }}, explained #{data.sum { |p| (p["exo"] || []).count { |x| x[3] } }}"
# 🆕 the knowledge points each card is the first in its 题单 to use, and those it uses again (tiyi/kp_build.py → tiyi/kp_out)
data.each do |p|
  f = "tiyi/kp_out/#{p['id']}.json"
  p["kp"] = JSON.parse(File.read(f, encoding: "utf-8")) if File.exist?(f)
end
kp_json = (File.exist?("tiyi/kp_dict.json") ? File.read("tiyi/kp_dict.json", encoding: "utf-8") : "{}").then { |s| JSON.generate(JSON.parse(s)).gsub("</", "<\\/") }
puts "knowledge points: #{JSON.parse(kp_json.gsub("<\\/", "</"))["pts"]&.size || 0} (on #{data.count { |p| p["kp"] }} problems)"
# 🏢 大厂考频: how often the big overseas companies ask each problem (freq/build_freq.py → freq/freq.json, LeetCode's company tags)
fq = File.exist?("freq/freq.json") ? JSON.parse(File.read("freq/freq.json", encoding: "utf-8"))["p"] : {}
data.each { |p| p["fq"] = fq[p["id"]] if fq[p["id"]] }
puts "company frequency: #{data.count { |p| p["fq"] }} problems (高频 or more: #{data.count { |p| p["fq"] && p["fq"]["lv"] >= 4 }}, no record: #{data.count { |p| !p["fq"] || p["fq"]["lv"] == 0 }})"
puts "mini problems: #{data.count { |p| p["mini"] }} (with an answer animation: #{data.count { |p| p["mini"] && p["mini"]["tr"] }}, with explanations: #{data.count { |p| p["mini"] && p["mini"]["ex"] }}, with the way to the original: #{data.count { |p| p["mini"] && p["mini"]["evo"] }})"
# 纯 Python: the Java versions are left out of the page — last, because the explanations of the older versions are found by
# each solution's place in the full list (explain/ and explain_kid/<id>__<index>.json)
java_n = 0
data.each { |p| n = p["sols"].size; p["sols"].select! { |s| s["l"] == "py" }; java_n += n - p["sols"].size }
puts "Java solutions left out: #{java_n}; Python reference solutions for Java-only problems: #{data.count { |p| p["sols"].any? { |s| s["ref"] } }}; problems without a solution: #{data.count { |p| p["sols"].empty? }}"
# 🧹 the user asked (2026-10-12) for the comments they wrote in their own code to go: a comment line becomes an empty line
# (so every line keeps its number — the explanations, key lines and animations are found by line number) and a comment
# after code is cut off; a # inside a string stays
def strip_py_comment(ln)
  q = nil; i = 0
  while i < ln.size
    ch = ln[i]
    if q then (i += 1) if ch == "\\"; q = nil if ch == q
    elsif ch == "'" || ch == '"' then q = ch
    elsif ch == "#" then return ln[0...i].rstrip
    end
    i += 1
  end
  ln
end
cm_n = 0
# a card's line that was only a comment: no explanation, no "changed" mark; a "原来是" note loses its comment too
def vary_nocm(v, nocm)
  return unless v["code"]
  old = v["code"].split("\n", -1)
  v["code"] = nocm.(v["code"])
  v["code"].split("\n", -1).each_with_index do |ln, i|
    next unless ln.strip.empty? && !old[i].to_s.strip.empty?
    v["ex"][i] = "" if v["ex"].is_a?(Array) && i < v["ex"].size
    v["marks"].delete((i + 1).to_s) if v["marks"]
  end
  (v["marks"] || {}).each do |k, mk|
    next unless mk["was"]
    w = strip_py_comment(mk["was"])
    now = v["code"].split("\n", -1)[k.to_i - 1].to_s
    if w.strip.empty? then mk.delete("was"); mk["t"] = "new"
    elsif w.strip == now.strip then mk["drop"] = true
    else mk["was"] = w.strip
    end
  end
  v["marks"]&.reject! { |_, mk| mk["drop"] }
  v["gone"] = v["gone"].map { |g| strip_py_comment(g) }.reject { |g| g.strip.empty? } if v["gone"]
  v.delete("gone") if v["gone"] && v["gone"].empty?
end
nocm = ->(c) { c.split("\n", -1).map { |ln| x = strip_py_comment(ln); cm_n += 1 if x != ln; x }.join("\n") }
# also the 🏢 follow-up and the two 🔀 variants, whose code started as a copy of the user's
data.each { |p| p["sols"].each { |s| s["c"] = nocm.(s["c"]) }; (p["vary"] || []).each { |v| vary_nocm(v, nocm) } }
puts "comments taken out of the solutions: #{cm_n} lines"
# 🧒 v118 动画小学生版: every card's variable nicknames (tiyi/vnick/<id>.json, written by agents) ride on the card itself:
# the solution with the recording (s["nick"]), baby / mini / vary[i] (["nick"]), and each ⭐ code example (s["kx"][j]["nick"])
vn_cards = 0
data.each do |p|
  f = "tiyi/vnick/#{p['id']}.json"
  next unless File.exist?(f)
  vn = JSON.parse(File.read(f, encoding: "utf-8"))
  s = p["sols"].find { |x| x["tr"] }
  (s["nick"] = vn["sol"]; vn_cards += 1) if s && vn["sol"].is_a?(Hash)
  %w[baby mini].each { |k| (p[k]["nick"] = vn[k]; vn_cards += 1) if p[k].is_a?(Hash) && vn[k].is_a?(Hash) }
  (p["vary"] || []).each_with_index { |v, i| (v["nick"] = vn["v#{i}"]; vn_cards += 1) if vn["v#{i}"].is_a?(Hash) }
  ks = p["sols"].find { |x| x["kx"] }
  (ks["kx"] || []).each_with_index { |x, j| (x["nick"] = vn["k#{j + 1}"]; vn_cards += 1) if vn["k#{j + 1}"].is_a?(Hash) } if ks
end
puts "animation nicknames (小名): #{vn_cards} cards"
# 🪜 v120 NeetCode 150 台阶修改 (tiyi/ladderfix/<id>.json, agents, checked by tiyi/verify_ladderfix.py): new 宝宝题 / 热身小题
# cards and a new ③ 🧗 进阶小题 (p["mid"]) merged onto the cards as they are — last, so no older file writes over them; their
# recordings from tiyi/trace_ladderfix.py (tiyi/ladderfix_tr/<id>.json = {baby, mini, mid}). With a 进阶小题 the 热身小题's 🪜
# steps lead to it (mini.evo, lines of the mid code) and its 🔍 和原题比 (mini.m2s) is gone: the 进阶小题 has that now.
lf_n = 0
data.each do |p|
  f = "tiyi/ladderfix/#{p['id']}.json"
  next unless File.exist?(f)
  fx = JSON.parse(File.read(f, encoding: "utf-8"))
  trf = "tiyi/ladderfix_tr/#{p['id']}.json"
  ltr = File.exist?(trf) ? JSON.parse(File.read(trf, encoding: "utf-8")) : {}
  %w[baby mini].each do |k|
    next unless fx[k].is_a?(Hash) && p[k].is_a?(Hash)
    p[k].merge!(fx[k])
    p[k]["tr"] = ltr[k] if fx[k]["code"] && ltr[k]
  end
  if fx["mid"].is_a?(Hash)
    p["mid"] = fx["mid"].dup
    p["mid"]["tr"] = ltr["mid"] if ltr["mid"]
    p["mini"].delete("m2s")
  end
  lf_n += 1
end
puts "ladder fixes (台阶修改): #{lf_n} problems, #{data.count { |p| p['mid'] }} with a 进阶小题 (nicknames: same)"
# 🏢🔀 v122 更多大厂变形题 (tiyi/vary4/<id>.json, agents, checked by tiyi/verify_vary4.py): two more cards per NeetCode 150 problem,
# p["vary"][3] = 🏢 大厂面试追问 2 and p["vary"][4] = 🔀 变式 3, each with its recording, changed lines and taken-out lines
# (tiyi/trace_vary4.py → tiyi/vary4_tr) and its own why / s2 / en / nick
v4_n = 0
data.each do |p|
  f = "tiyi/vary4/#{p['id']}.json"
  next unless File.exist?(f) && p["vary"].is_a?(Array) && p["vary"].size >= 3
  vs = JSON.parse(File.read(f, encoding: "utf-8"))["vars"]
  trf = "tiyi/vary4_tr/#{p['id']}.json"
  trs = File.exist?(trf) ? JSON.parse(File.read(trf, encoding: "utf-8")) : []
  vs.each_with_index do |v, k|
    x = trs[k] || {}
    v["tr"] = x["tr"] if x["tr"]
    v["marks"] = x["marks"] if x["marks"] && !x["marks"].empty?
    v["gone"] = x["gone"] if x["gone"] && !x["gone"].empty?
    p["vary"][3 + k] = v
  end
  v4_n += 1
end
puts "more variants (更多变形题): #{v4_n} problems"
# 🏢 v124 大厂面试追问 3 (tiyi/vary5/<id>.json, agents, checked by tiyi/verify_vary5.py): one harder interview follow-up per problem,
# p["vary"][5], with its recording, changed lines and taken-out lines (tiyi/trace_vary5.py → tiyi/vary5_tr) and its own why / s2 / en / nick
v5_n = 0
data.each do |p|
  f = "tiyi/vary5/#{p['id']}.json"
  next unless File.exist?(f) && p["vary"].is_a?(Array) && p["vary"].size >= 5
  v = JSON.parse(File.read(f, encoding: "utf-8"))["var"]
  trf = "tiyi/vary5_tr/#{p['id']}.json"
  x = File.exist?(trf) ? JSON.parse(File.read(trf, encoding: "utf-8")) : {}
  v["tr"] = x["tr"] if x["tr"]
  v["marks"] = x["marks"] if x["marks"] && !x["marks"].empty?
  v["gone"] = x["gone"] if x["gone"] && !x["gone"].empty?
  p["vary"][5] = v
  v5_n += 1
end
puts "more variants (大厂面试追问 3): #{v5_n} problems"
# 🧭 v129 方向练习 (tiyi/vary6/<id>.json, agents, checked by tiyi/verify_vary6.py): one full card for each 🧭 变形方向 of a
# NeetCode 150 problem no card covered, p["vary"][6…] in direction order (a skipped direction gets none), each with its recording,
# changed lines and taken-out lines (tiyi/trace_vary6.py → tiyi/vary6_tr) and v["dir"] = its direction (1-based)
v6_n = 0
data.each do |p|
  f = "tiyi/vary6/#{p['id']}.json"
  next unless File.exist?(f) && p["vary"].is_a?(Array) && p["vary"].size >= 6
  vs = JSON.parse(File.read(f, encoding: "utf-8"))["vars"]
  trf = "tiyi/vary6_tr/#{p['id']}.json"
  trs = File.exist?(trf) ? JSON.parse(File.read(trf, encoding: "utf-8")) : []
  k = 0
  vs.each_with_index do |v, i|
    next if v.key?("skip")
    x = trs[i] || {}
    v["tr"] = x["tr"] if x["tr"]
    v["marks"] = x["marks"] if x["marks"] && !x["marks"].empty?
    v["gone"] = x["gone"] if x["gone"] && !x["gone"].empty?
    p["vary"][6 + k] = v
    k += 1
    v6_n += 1
  end
end
puts "direction cards (方向练习): #{v6_n} cards"
# ⬆️ v136 升级追问 (tiyi/up/<id>.json, agents, checked by tiyi/verify_up.py): for each ⭐ card that is a 🔀 变式 or a 🧭 方向练习,
# one harder 🏢 card that follows on from it — p["up"] = [card…] in page order, card["from"] = the lv it grew from ("v4");
# recordings, changed lines and taken-out lines from tiyi/trace_up.py → tiyi/up_tr. Shown right under the card it grew from.
up_n = 0
data.each do |p|
  f = "tiyi/up/#{p['id']}.json"
  next unless File.exist?(f) && p["vary"].is_a?(Array)
  us = JSON.parse(File.read(f, encoding: "utf-8"))["ups"]
  trf = "tiyi/up_tr/#{p['id']}.json"
  trs = File.exist?(trf) ? JSON.parse(File.read(trf, encoding: "utf-8")) : []
  out = []
  us.each_with_index do |v, i|
    next if v.key?("skip")
    x = trs[i] || {}
    v["tr"] = x["tr"] if x["tr"]
    v["marks"] = x["marks"] if x["marks"] && !x["marks"].empty?
    v["gone"] = x["gone"] if x["gone"] && !x["gone"].empty?
    out << v
  end
  next if out.empty?
  p["up"] = out
  up_n += out.size
end
puts "upgraded follow-ups (升级追问): #{up_n} cards"
# 📖 v125 大白话题意 (tiyi/plain/<id>.json, agents, checked by tiyi/verify_plain.py): for every card of a NeetCode 150 problem,
# card["plain"] = {one, story, give, want, k, walk, watch} — what the task means in plain words
pl_n = 0
data.each do |p|
  f = "tiyi/plain/#{p['id']}.json"
  next unless File.exist?(f)
  JSON.parse(File.read(f, encoding: "utf-8"))["cards"].each do |lv, q|
    m = lv.start_with?("v") ? (p["vary"] || [])[lv[1..].to_i] : lv.start_with?("u") ? (p["up"] || [])[lv[1..].to_i] : p[lv]
    next unless m
    m["plain"] = q
    pl_n += 1
  end
end
puts "plain-words summaries (大白话题意): #{pl_n} cards"
# 🔗 v127 网站上相似的题 (tiyi/sim/<id>.json, agents, checked by tiyi/verify_sim.py): for each variant / follow-up card,
# p["vary"][k]["sim"] = [{id, why}] — the 1–3 site problems most like that card
sim_n = 0
data.each do |p|
  f = "tiyi/sim/#{p['id']}.json"
  next unless File.exist?(f) && p["vary"].is_a?(Array)
  JSON.parse(File.read(f, encoding: "utf-8"))["cards"].each do |lv, xs|
    m = lv.start_with?("u") ? (p["up"] || [])[lv[1..].to_i] : p["vary"][lv[1..].to_i]
    next unless m && !xs.empty?
    m["sim"] = xs
    sim_n += 1
  end
end
puts "similar problems (相似的题): #{sim_n} cards"
# 🧭 v128 这题如果变形，会往哪几个方向变 (tiyi/dirs/<id>.json, agents, checked by tiyi/verify_dirs.py): NeetCode 150 only,
# p["dirs"] = {tip, dirs: [{name, how, fix, hard, cards, site}]} — shown folded under 「我的解法」
dirs_n = 0
data.each do |p|
  f = "tiyi/dirs/#{p['id']}.json"
  next unless File.exist?(f)
  j = JSON.parse(File.read(f, encoding: "utf-8"))
  p["dirs"] = {"tip" => j["tip"], "dirs" => j["dirs"]}
  (p["vary"] || [])[6..].to_a.each_with_index { |v, k| (j["dirs"][v["dir"] - 1]["cards"] << "v#{6 + k}") if v && v["dir"] && j["dirs"][v["dir"] - 1] }
  (p["up"] || []).each_with_index { |u, k| d = j["dirs"].find { |x| x["cards"].include?(u["from"]) }; d["cards"] << "u#{k}" if d }   # ⬆️ goes with its card
  dirs_n += 1
end
puts "variation directions (变形方向): #{dirs_n} problems"
# ⭐ v132 面试最可能考的变形 (the user: 「把这三个主题的变形题面试最高的变形题画出来…省时间选择刷哪些」): no variant card has a
# company record of its own (they are new problems), so each card is scored by the REAL company frequency (freq/freq.json:
# lv 0–5, then h) of the site problems it is most like (its 🔗 相似的题, m["sim"]). Per problem the two best cards whose best
# match is 常考 (lv 3) or more get m["star"] = {r: 1 | 2, id, t: that problem's number + name, lv, n}; ties → 🏢 追问 first.
star_n = 0
up_star_n = 0
midf_n = 0
by_id = data.each_with_object({}) { |q, h| h[q["id"]] = q }
data.each do |p|
  next unless p["vary"].is_a?(Array)
  c = []
  p["vary"].each_with_index do |v, k|
    next unless v && v["sim"]
    best = v["sim"].map { |x| f = fq[x["id"]] || {}; [[f["lv"].to_i, f["h"].to_f, f["n"].to_i], x["id"]] }.max_by(&:first)
    next unless best && best[0][0] >= 3
    c << [best[0][0], best[0][1], [2, 3, 5].include?(k) ? 1 : 0, -k, k, best[1], best[0][2]]
  end
  # v139 🔹 中频变形: the other cards like a 常考-or-more problem (not in the top two) get m["midf"] = {id, t, lv, n}
  c.sort.reverse.drop(2).each do |e|
    q = by_id[e[5]] || {}
    p["vary"][e[4]]["midf"] = {"id" => e[5], "t" => [q["n"] ? "#{q['n']}." : nil, q["name"], q["cn"] ? "（#{q['cn']}）" : nil].compact.join(" ").sub(" （", "（"), "lv" => e[0], "n" => e[6]}
    midf_n += 1
  end
  c.sort.reverse.first(2).each_with_index do |e, r|
    q = by_id[e[5]] || {}
    p["vary"][e[4]]["star"] = {"r" => r + 1, "id" => e[5], "t" => [q["n"] ? "#{q['n']}." : nil, q["name"], q["cn"] ? "（#{q['cn']}）" : nil].compact.join(" ").sub(" （", "（"), "lv" => e[0], "n" => e[6]}
    star_n += 1
  end
  # v138: a ⬆️ 升级追问 card is ⭐ only when it is like a 常考-or-more problem itself (the same rule); the others are 延伸练习
  (p["up"] || []).each do |u|
    best = (u["sim"] || []).map { |x| f = fq[x["id"]] || {}; [[f["lv"].to_i, f["h"].to_f, f["n"].to_i], x["id"]] }.max_by(&:first)
    next unless best && best[0][0] >= 3
    q = by_id[best[1]] || {}
    u["star"] = {"up" => true, "id" => best[1], "t" => [q["n"] ? "#{q['n']}." : nil, q["name"], q["cn"] ? "（#{q['cn']}）" : nil].compact.join(" ").sub(" （", "（"), "lv" => best[0][0], "n" => best[0][2]}
    up_star_n += 1
  end
end
puts "interview stars (面试最可能考的变形): #{star_n} cards + #{up_star_n} ⬆️ cards; 🔹 中频 #{midf_n} cards"
# v142 ⏱️ 复杂度 on every card of nc / carl / ext: tiyi/cx/<id>.json for the cards whose 面试时这样说 did not say both 时间 and 空间
# (tiyi/make_cx_batches.py, verify_cx.py); the others read off their talk (the same regex as the page's card mind map)
cx_w = cx_t = cx_c = cx_tw = 0
data.each do |p|
  next unless %w[nc carl ext].include?(p["src"])
  f = "tiyi/cx/#{p['id']}.json"
  cj = File.exist?(f) ? (JSON.parse(File.read(f, encoding: "utf-8"))["cards"] || {}) : {}
  # v145: the cloud check of the read-off-talk cards (tiyi/cxchk, verify_cxchk.py): its own t / s / def / why, and when the
  # talk had it wrong, what was wrong (shown on the card)
  fk = "tiyi/cxchk/#{p['id']}.json"
  ck = File.exist?(fk) ? (JSON.parse(File.read(fk, encoding: "utf-8"))["cards"] || {}) : {}
  cards = {"baby" => p["baby"], "mini" => p["mini"], "mid" => p["mid"]}
  (p["vary"] || []).each_with_index { |m, k| cards["v#{k}"] = m }
  (p["up"] || []).each_with_index { |m, k| cards["u#{k}"] = m }
  cards.each do |lv, m|
    next unless m.is_a?(Hash) && m["code"]
    if (c = cj[lv])
      m["cx"] = {"t" => c["t"], "s" => c["s"], "d" => c["def"], "w" => c["why"]}
      cx_w += 1
    elsif (c = ck[lv])
      m["cx"] = {"t" => c["t"], "s" => c["s"], "d" => c["def"], "w" => c["why"]}
      m["cx"]["tw"] = c["note"] if c["talk"] == "wrong"
      cx_c += 1
      cx_tw += 1 if c["talk"] == "wrong"
    else
      got = {}
      m["talk"].to_s.scan(/(时间|空间)[^O。；]{0,10}(O\((?:[^()]|\([^()]*\))*\))(（[^（）]{1,40}）)?/) { |k, o, d| got[k] ||= [o, d] }
      next unless got["时间"] && got["空间"]
      d = [got["时间"][1], got["空间"][1]].compact.map { |x| x[1...-1] }.uniq.join("；")
      m["cx"] = {"t" => got["时间"][0], "s" => got["空间"][0], "talk" => 1}
      m["cx"]["d"] = d unless d.empty?
      cx_t += 1
    end
  end
end
puts "complexity on cards: #{cx_w} written + #{cx_c} checked (#{cx_tw} talk wrong) + #{cx_t} read off 面试时这样说"
# v143 🏆 最优解: tiyi/best/<id>.json (tiyi/make_best_batches.py, checked by verify_best.py), without the checker's gen / nocheck
best_n = 0
data.each do |p|
  next unless %w[nc carl ext].include?(p["src"])
  f = "tiyi/best/#{p['id']}.json"
  next unless File.exist?(f)
  p["best"] = JSON.parse(File.read(f, encoding: "utf-8")).reject { |k, _| %w[id gen nocheck].include?(k) }
  best_n += 1
end
puts "best solutions: #{best_n}"
# v146 🏆 on the ⭐ variant cards: tiyi/cbest/<id>.json {id, cards: {lv: …}} (tiyi/make_cbest_batches.py, verify_cbest.py)
cbest_n = 0
data.each do |p|
  f = "tiyi/cbest/#{p['id']}.json"
  next unless %w[nc carl ext].include?(p["src"]) && File.exist?(f)
  (JSON.parse(File.read(f, encoding: "utf-8"))["cards"] || {}).each do |lv, b|
    m = lv.start_with?("u") ? (p["up"] || [])[lv[1..].to_i] : (p["vary"] || [])[lv[1..].to_i]
    next unless m.is_a?(Hash)
    m["best"] = b.reject { |k, _| %w[gen nocheck].include?(k) }
    cbest_n += 1
  end
end
puts "best solutions on cards: #{cbest_n}"
# 🏢 大厂真题 problems go into their own files, zt/zt-<batch>.js — each one gzip + base64 string pushed onto window.NC_PARTS;
# the page loads them with <script src> before its own script and puts them into DATA in this order (`zo`)
# 📦 patch_lazy.py: each problem's details are packed on their own (raw DEFLATE with the shared dictionary zdict.bin, made once
# by make_zdict.py), so the page unpacks only the problem being opened; the small rest is the JSON the page reads at once.
# z = [where in the packed bytes, packed length, unpacked length]; zk = which details the problem / solution has
LAZY = File.read("template.html", encoding: "utf-8").include?("__HEAVY__")
HEAVY_P = %w[vary mini ti baby sum exo mid dirs up best stmt why bb2 brg]
HEAVY_S = %w[ex tr sk idea kx nick]
ZDICT = LAZY ? File.binread("zdict.bin") : nil
def pack_details(ps)
  bin = "".b
  light = ps.map do |p|
    h = {}
    HEAVY_P.each { |k| h[k] = p[k] if p.key?(k) }
    h["s"] = p["sols"].map { |s| s.select { |k, _| HEAVY_S.include?(k) } }
    raw = JSON.generate(h)
    z = Zlib::Deflate.new(9, -15, 9, Zlib::DEFAULT_STRATEGY)
    z.set_dictionary(ZDICT)
    c = z.deflate(raw, Zlib::FINISH)
    z.close
    l = p.reject { |k, _| HEAVY_P.include?(k) }
    l["sols"] = p["sols"].map { |s| s.reject { |k, _| HEAVY_S.include?(k) }.merge("zk" => HEAVY_S.select { |k| s.key?(k) }) }
    l["zk"] = HEAVY_P.select { |k| p.key?(k) }
    l["z"] = [bin.bytesize, c.bytesize, raw.bytesize]
    bin << c
    l
  end
  [light, bin]
end
# v149 🍼 新宝宝题 = 缩小版的原题 (tiyi/baby2/<id>.json, agents, checked by tiyi/verify_baby2.py; recorded by tiyi/trace_mini.py
# baby2 → tiyi/baby2_tr): the whole card — question, answer, link to the solution's line, explanations, why, English, nicknames,
# 大白话, complexity, 总结 — in place of the old one; the old 宝宝题 ↔ 热身小题 table (mini.b2m, and its 🪜 steps) was made for the old
# card, so it goes
b2_n = 0
data.each do |p|
  f = "tiyi/baby2/#{p['id']}.json"
  next unless p["mini"] && File.exist?(f)
  b = JSON.parse(File.read(f, encoding: "utf-8")).reject { |k, _| k == "id" }
  b["cx"] = {"t" => b["cx"]["t"], "s" => b["cx"]["s"], "d" => b["cx"]["def"], "w" => b["cx"]["why"]} if b["cx"].is_a?(Hash)
  t = "tiyi/baby2_tr/#{p['id']}.json"
  b["tr"] = JSON.parse(File.read(t, encoding: "utf-8")) if File.exist?(t)
  p["baby"] = b
  p["mini"].delete("b2m")
  b2_n += 1
end
puts "new baby questions (缩小版原题): #{b2_n}"
# v150 🧩 新热身小题 = one step up from the new 🍼 baby, a shrunken original no longer than the solution (tiyi/mini2/<id>.json,
# agents, checked by tiyi/verify_mini2.py; recorded by tiyi/trace_mini.py mini2 → tiyi/mini2_tr): the whole card in place of the
# old one, with its own 🔍 宝宝题 ↔ 热身小题 table (b2m, so the 🪜 steps from the baby come back), 🔍 热身小题 ↔ 原题 table (m2s,
# against the solution marked `m`) and 🪜 steps (evo); it also rewrites the baby's 「怎么用到热身小题」 (bridge) and 📝 总结 (s2).
# A 🧗 进阶 card's 热身小题 ↔ 进阶小题 table (mid.m2d) was made for the old warm-up, so it goes
m2_n = 0
data.each do |p|
  f = "tiyi/mini2/#{p['id']}.json"
  next unless p["mini"] && p["baby"] && File.exist?(f)
  j = JSON.parse(File.read(f, encoding: "utf-8")).reject { |k, _| k == "id" }
  main = p["sols"].find { |s| s["tr"] } || p["sols"].find { |s| s["l"] == "py" } || p["sols"][0]
  main["m"] = 1
  p["baby"]["bridge"] = j.delete("baby_bridge")
  p["baby"]["s2"] = j.delete("baby_s2")
  j["cx"] = {"t" => j["cx"]["t"], "s" => j["cx"]["s"], "d" => j["cx"]["def"], "w" => j["cx"]["why"]} if j["cx"].is_a?(Hash)
  t = "tiyi/mini2_tr/#{p['id']}.json"
  j["tr"] = JSON.parse(File.read(t, encoding: "utf-8")) if File.exist?(t)
  # with a 🧗 进阶 card the page draws the warm-up's 🪜 to the 进阶 code (patch_mid evoFrom), but these steps go to the solution
  j.delete("evo") if p["mid"]
  p["mini"] = j
  p["mid"].delete("m2d") if p["mid"]
  m2_n += 1
end
puts "new warm-ups (宝宝题长出来的缩小版原题): #{m2_n}"
# v165 two new steps between 🍼 宝宝题 and 🧩 热身小题 on NeetCode 150 (the user: 「宝宝题跟热身小题跨度太大了」, the outline's two steps):
# 🍼 宝宝题 2 (tiyi/bb2/<id>.json, a basic skill the original needs) and 🌉 过渡题 (tiyi/brg/<id>.json, the original's 重点句 — a ★
# key line the baby did not cover); agents, tiyi/make_step2_batches.py, checked by tiyi/verify_step2.py; recorded by
# tiyi/trace_mini.py bb2 / brg. 宝宝题 2's baby_bridge replaces the baby's 「🔗 怎么用到…」 (the next step is now 宝宝题 2)
st2_n = 0
data.each do |p|
  next unless %w[nc carl ext].include?(p["src"])   # v167: 代码随想录 too; v168: 接着刷 (its cards stay in zt-0 / zt-0b with the rest of its details)
  %w[bb2 brg].each do |kind|
    f = "tiyi/#{kind}/#{p['id']}.json"
    next unless File.exist?(f)
    c = (JSON.parse(File.read(f, encoding: "utf-8")) rescue (puts "warn: #{f} is not JSON (being written?), skipped"; next)).reject { |k, _| k == "id" }
    c["cx"] = {"t" => c["cx"]["t"], "s" => c["cx"]["s"], "d" => c["cx"]["def"], "w" => c["cx"]["why"]} if c["cx"].is_a?(Hash)
    t = "tiyi/#{kind}_tr/#{p['id']}.json"
    c["tr"] = JSON.parse(File.read(t, encoding: "utf-8")) if File.exist?(t)
    bb = c.delete("baby_bridge")
    p["baby"]["bridge"] = bb if bb && p["baby"].is_a?(Hash)
    p[kind] = c
    st2_n += 1
  end
end
puts "baby 2 + bridge steps (宝宝题 2 / 过渡题): #{st2_n}"
# v189 ⭐ 原题关键句 on the 🍼 / 🍼 2 / 🌉 cards (tiyi/make_okey.py → tiyi/okey.json {id: {lv: {l: [card lines], o: [★ lines of the original]}}})
okey = File.exist?("tiyi/okey.json") ? JSON.parse(File.read("tiyi/okey.json", encoding: "utf-8")) : {}
okey_n = 0
data.each { |p| (okey[p["id"]] || {}).each { |lv, v| if p[lv].is_a?(Hash) then p[lv]["okey"] = v; okey_n += 1 end } }
puts "原题关键句 on cards: #{okey_n}"
# v152 📄 原题题目 中文 / English before 「我的解法」 (tiyi/stmt_pack.py → tiyi/stmt_all.json: leetcode.cn's / NeetCode's text and its
# checked translation, tiyi/verify_stmt.py)
st = File.exist?("tiyi/stmt_all.json") ? JSON.parse(File.read("tiyi/stmt_all.json", encoding: "utf-8")) : {}
data.each { |p| p["stmt"] = st[p["id"]] if st[p["id"]] && !st[p["id"]].empty? }
puts "statements (原题题目): #{data.count { |p| p["stmt"] }} (both languages: #{data.count { |p| p["stmt"] && p["stmt"].size == 2 }})"
# v154 🤔 代码为什么这样写 about 我的解法's first solution (tiyi/why/<id>.json, agents, checked by tiyi/verify_why.py)
data.each do |p|
  f = "tiyi/why/#{p['id']}.json"
  p["why"] = JSON.parse(File.read(f, encoding: "utf-8")).reject { |k, _| k == "id" } if File.exist?(f)
end
puts "why the code is written so (代码为什么这样写): #{data.count { |p| p["why"] }}"
# v155 🤔 the same on the 🍼 / 🧩 / ⭐ cards (tiyi/cwhy/<id>.json {id, cards: {lv: {intro, points, end}}}, agents,
# tiyi/make_cwhy_batches.py, checked by tiyi/verify_cwhy.py against the card's answer as the page has it)
cwhy_n = 0
data.each do |p|
  f = "tiyi/cwhy/#{p['id']}.json"
  next unless File.exist?(f)
  j = (JSON.parse(File.read(f, encoding: "utf-8")) rescue (puts "warn: #{f} is not JSON (being written?), skipped"; next))
  (j["cards"] || {}).each do |lv, w|
    m = lv[0] == "u" ? (p["up"] || [])[lv[1..].to_i] : lv[0] == "v" ? (p["vary"] || [])[lv[1..].to_i] : p[lv]
    next unless m.is_a?(Hash) && m["code"]
    m["cwhy"] = w
    cwhy_n += 1
  end
end
puts "why the code is written so, on cards (卡片的代码为什么这样写): #{cwhy_n}"
# v162 🎬 题目动画 on the 🍼 / 🧩 / ⭐ cards (tiyi/canim/<id>.json {id, cards: {lv: [step, …]}}, agents, tiyi/make_canim_batches.py,
# checked by tiyi/verify_canim.py like the problems' tiyi/anim): m["tanim"], moved to their own data file zt/canim.js below
canim_n = 0
data.each do |p|
  f = "tiyi/canim/#{p['id']}.json"
  next unless File.exist?(f)
  j = (JSON.parse(File.read(f, encoding: "utf-8")) rescue (puts "warn: #{f} is not JSON (being written?), skipped"; next))
  (j["cards"] || {}).each do |lv, steps|
    m = lv[0] == "u" ? (p["up"] || [])[lv[1..].to_i] : lv[0] == "v" ? (p["vary"] || [])[lv[1..].to_i] : p[lv]
    next unless m.is_a?(Hash) && m["code"] && steps.is_a?(Array)
    m["tanim"] = steps
    canim_n += 1
  end
end
puts "card animations (题目动画 on cards): #{canim_n}"
# v187 「新手写法」 tab (tiyi/nbsol/<id>.json {id, code, ex, tr}: tiyi/make_nbsol_batches.py, agents, tiyi/verify_nbsol.py, tiyi/apply_nbsol.py):
# the first solution with its one-line tricks (a if c else b, comprehensions, lambda …) split into plain lines. No date and ref, so the
# page's newest-first sort keeps it the LAST tab and every line number on the site (cards, 🤔, ★) still points at the first one
# v213 🧱 分块学代码 (tiyi/blocks_pack.py → tiyi/blocks.json {id: {h, b: [{t, w, k, c}]}}): small, kept with the problem
if File.exist?("tiyi/blocks.json")
  blk = JSON.parse(File.read("tiyi/blocks.json", encoding: "utf-8"))
  data.each { |p| p["blocks"] = blk[p["id"]] if blk[p["id"]] }
  puts "分块学 problems: #{blk.size}"
end
# v212 💡 好懂版 (tiyi/easysol/<id>.json {id, code, ex, short, idea, cx, vs, tr}: tiyi/easysol_src.py, tiyi/apply_easysol.py): a slower but
# obvious solution for problems whose first solution is a clever trick. Like 新手写法 no date and ref, so it is after the dated tabs
# (and before 新手写法, appended first); its own idea / cx, vs = why the first tab is still worth learning
ez_n = 0
data.each do |p|
  f = "tiyi/easysol/#{p['id']}.json"
  next unless File.exist?(f)
  j = JSON.parse(File.read(f, encoding: "utf-8"))
  p["sols"] << {"l" => "py", "d" => "", "d2" => "", "n" => 1, "ms" => nil, "ref" => true, "ez" => 1, "c" => j["code"], "ex" => j["ex"],
                "cx" => j["cx"], "idea" => j["idea"], "vs" => j["vs"], "short" => j["short"], "tr" => j["tr"]}.compact
  ez_n += 1
end
puts "好懂版 tabs: #{ez_n}"
nb_n = 0
data.each do |p|
  f = "tiyi/nbsol/#{p['id']}.json"
  next unless File.exist?(f)
  j = JSON.parse(File.read(f, encoding: "utf-8"))
  top = p["sols"].map { |s| s["d2"].to_s + s["d"].to_s }.max
  base = p["sols"].find { |s| s["d2"].to_s + s["d"].to_s == top }
  nb = {"l" => "py", "d" => "", "d2" => "", "n" => 1, "ms" => nil, "ref" => true, "nb" => 1, "c" => j["code"], "ex" => j["ex"],
        "cx" => base["cx"], "idea" => base["idea"], "nick" => base["nick"], "tr" => j["tr"]}.compact
  p["sols"] << nb
  nb_n += 1
end
puts "新手写法 tabs: #{nb_n}"
zt_batch = File.exist?("zt/picked.json") ? JSON.parse(File.read("zt/picked.json", encoding: "utf-8")).to_h { |x| [x["slug"], x["batch"]] } : {}
# v123: 📗 接着刷 also goes into its own file, zt/zt-0.js (with two more 🔀 cards per problem the page alone would pass 16 MB);
# its zo numbers are below 大厂真题's, so the page (and tiyi/common.page_data) still put it before them, in its own order
ext_all = data.select { |p| p["src"] == "ext" }
ext_all.each_with_index { |p, i| p["zo"] = i - ext_all.size }
zt_all = data.select { |p| p["src"] == "zt" }
zt_all.each_with_index { |p, i| p["zo"] = i }
data.reject! { |p| p["src"] == "zt" || p["src"] == "ext" }
require "zlib"
# RELEASE=<folder>: also write the page to publish there, with only the 🏢 大厂真题 batches zt/release.json lists (the
# finished ones; batches still being made stay out of it, and freq/build_zhenti.py counts only those as on the site)
RELEASE = ENV["RELEASE"]
rel_batches = File.exist?("zt/release.json") ? JSON.parse(File.read("zt/release.json", encoding: "utf-8"))["batches"] : nil
def zt_write(dir, groups, lazy)
  require "fileutils"
  FileUtils.mkdir_p("#{dir}/zt")
  Dir.glob("#{dir}/zt/zt-*.js").each { |f| File.delete(f) }
  groups.map do |b, ps|
    f = "#{dir}/zt/zt-#{b}.js"
    if lazy
      light, bin = pack_details(ps)
      File.write(f + ".tmp", "(window.NC_PARTS = window.NC_PARTS || []).push({l: \"" + [Zlib.gzip(JSON.generate(light), level: 9)].pack("m0") +
                             "\", h: \"" + [bin].pack("m0") + "\"});\n")
    else
      File.write(f + ".tmp", "(window.NC_PARTS = window.NC_PARTS || []).push(\"" + [Zlib.gzip(JSON.generate(ps), level: 9)].pack("m0") + "\");\n")
    end
    File.rename(f + ".tmp", f)
    puts "大厂真题 data file #{f}: #{ps.size} problems, #{(File.size(f) / 1e6).round(2)} MB"
    "<script src=\"zt/zt-#{b}.js\"></script>"
  end
end
zt_groups = zt_all.group_by { |p| zt_batch[p["slug"]] || 9 }.sort
# v136: 接着刷 with its ⬆️ 升级追问 cards passes 16 MB in one file, so it is split in two: zt/zt-0.js and zt/zt-0b.js (same zo order)
zt_groups = [[0, ext_all[0...(ext_all.size / 2)]], ["0b", ext_all[(ext_all.size / 2)..]]] + zt_groups unless ext_all.empty?
zt_tags = zt_write(".", zt_groups, LAZY)
zt_tags_rel = RELEASE ? zt_write(RELEASE, zt_groups.select { |b, _| b == 0 || b == "0b" || (rel_batches && rel_batches.include?(b)) }, LAZY) : nil
# v148: the 🏆 answers of the problems that live in the page (NeetCode 150 / 代码随想录) move to their own data file zt/best.js,
# packed one problem at a time like the details (raw deflate + ZDICT): the page was near its 16 MB limit. The page merges a
# problem's answers into its details when it opens it (ncBestMerge, patch_bestfile.py); p["best"] stays as null so the getter is there
best_pack = {}
if LAZY
  data.each do |p|
    b = {}
    if p["best"]
      b["best"] = p["best"]; p["best"] = nil
    end
    cards = {}
    (p["vary"] || []).each_with_index { |m, k| cards["v#{k}"] = m.delete("best") if m.is_a?(Hash) && m["best"] }
    (p["up"] || []).each_with_index { |m, k| cards["u#{k}"] = m.delete("best") if m.is_a?(Hash) && m["best"] }
    b["cards"] = cards unless cards.empty?
    best_pack[p["id"]] = b unless b.empty?
  end
end
File.delete("zt/best.js") if File.exist?("zt/best.js")
unless best_pack.empty?
  bbin = "".b
  bidx = {}
  best_pack.each do |id, b|
    raw = JSON.generate(b)
    z = Zlib::Deflate.new(9, -15, 9, Zlib::DEFAULT_STRATEGY)
    z.set_dictionary(ZDICT)
    c = z.deflate(raw, Zlib::FINISH)
    z.close
    bidx[id] = [bbin.bytesize, c.bytesize, raw.bytesize]
    bbin << c
  end
  File.write("zt/best.js.tmp", "window.NC_BEST = {i: " + JSON.generate(bidx) + ", h: \"" + [bbin].pack("m0") + "\"};\n")
  File.rename("zt/best.js.tmp", "zt/best.js")
  zt_tags << '<script src="zt/best.js"></script>'
  puts "best answers data file ./zt/best.js: #{best_pack.size} problems, #{(File.size("zt/best.js") / 1e6).round(2)} MB"
end
# v162: the cards' 🎬 题目动画 (m["tanim"]) go to their own data file zt/canim.js, packed one problem at a time like zt/best.js:
# the page was at 14.7 of its 16 MB. The page puts them back on the cards when it opens the problem (ncCanimMerge, patch_canim.py)
canim_pack = {}
if LAZY
  data.each do |p|
    cards = {}
    %w[baby mini].each { |lv| cards[lv] = p[lv].delete("tanim") if p[lv].is_a?(Hash) && p[lv]["tanim"] }
    (p["vary"] || []).each_with_index { |m, k| cards["v#{k}"] = m.delete("tanim") if m.is_a?(Hash) && m["tanim"] }
    (p["up"] || []).each_with_index { |m, k| cards["u#{k}"] = m.delete("tanim") if m.is_a?(Hash) && m["tanim"] }
    canim_pack[p["id"]] = cards unless cards.empty?
  end
end
File.delete("zt/canim.js") if File.exist?("zt/canim.js")
unless canim_pack.empty?
  cbin = "".b
  cidx = {}
  canim_pack.each do |id, cards|
    raw = JSON.generate(cards)
    z = Zlib::Deflate.new(9, -15, 9, Zlib::DEFAULT_STRATEGY)
    z.set_dictionary(ZDICT)
    c = z.deflate(raw, Zlib::FINISH)
    z.close
    cidx[id] = [cbin.bytesize, c.bytesize, raw.bytesize]
    cbin << c
  end
  File.write("zt/canim.js.tmp", "window.NC_CANIM = {i: " + JSON.generate(cidx) + ", h: \"" + [cbin].pack("m0") + "\"};\n")
  File.rename("zt/canim.js.tmp", "zt/canim.js")
  zt_tags << '<script src="zt/canim.js"></script>'
  puts "card animations data file ./zt/canim.js: #{canim_pack.size} problems, #{(File.size("zt/canim.js") / 1e6).round(2)} MB"
end
# v167: 🍼 宝宝题 2 + 🌉 过渡题 (p["bb2"], p["brg"]) of the problems in the page go to their own data file zt/step2.js, packed one
# problem at a time like zt/best.js / zt/canim.js (the page was at 15.2 of 16 MB); the page puts them back when it opens the problem
# (ncStep2Merge, patch_step2.py)
st2_pack = {}
if LAZY
  data.each do |p|
    c = {}
    %w[bb2 brg].each { |k| (c[k] = p[k]; p[k] = nil) if p[k] }   # left as null so the page keeps a getter for it (like best)
    st2_pack[p["id"]] = c unless c.empty?
  end
end
File.delete("zt/step2.js") if File.exist?("zt/step2.js")
unless st2_pack.empty?
  sbin = "".b
  sidx = {}
  st2_pack.each do |id, c|
    raw = JSON.generate(c)
    z = Zlib::Deflate.new(9, -15, 9, Zlib::DEFAULT_STRATEGY)
    z.set_dictionary(ZDICT)
    cz = z.deflate(raw, Zlib::FINISH)
    z.close
    sidx[id] = [sbin.bytesize, cz.bytesize, raw.bytesize]
    sbin << cz
  end
  File.write("zt/step2.js.tmp", "window.NC_STEP2 = {i: " + JSON.generate(sidx) + ", h: \"" + [sbin].pack("m0") + "\"};\n")
  File.rename("zt/step2.js.tmp", "zt/step2.js")
  zt_tags << '<script src="zt/step2.js"></script>'
  puts "baby 2 + bridge steps data file ./zt/step2.js: #{st2_pack.size} problems, #{(File.size("zt/step2.js") / 1e6).round(2)} MB"
end
json = JSON.generate(data).gsub("</", "<\\/")
# patch_zip.py: the page keeps the problems gzip-compressed in base64 and unpacks them itself
if File.read("template.html", encoding: "utf-8").include?('id="nc-data" data-z="gzip"')
  require "zlib"
  full = JSON.generate(data).bytesize
  heavy_b64 = ""
  if LAZY
    light, bin = pack_details(data)
    data_lazy = light
    heavy_b64 = [bin].pack("m0")
  end
  plain = JSON.generate(LAZY ? data_lazy : data)
  json = [Zlib.gzip(plain, level: 9)].pack("m0")
  puts "problems data: #{(full / 1e6).round(2)} MB, compressed into the page: #{(json.bytesize / 1e6).round(2)} MB" +
       (LAZY ? " read at once (#{(plain.bytesize / 1e6).round(2)} MB unpacked) + #{(heavy_b64.bytesize / 1e6).round(2)} MB of details packed one problem at a time" : "")
end
# video links beside problems and 入门基础 chapters (videos/build_videos.py)
videos_json = (File.exist?("videos/videos.json") ? File.read("videos/videos.json", encoding: "utf-8") : "{}").then { |s| JSON.generate(JSON.parse(s)).gsub("</", "<\\/") }
puts "video links: #{JSON.parse(videos_json.gsub("<\\/", "</"))["v"]&.size || 0}"
# 🏢 大厂真题: the 15 big companies' problems by time window (freq/build_zhenti.py), gzip + base64 like the problems
zt_json = if File.exist?("freq/zhenti.json")
  require "zlib"
  [Zlib.gzip(File.read("freq/zhenti.json", encoding: "utf-8"), level: 9)].pack("m0")
else "" end
puts "company problems (大厂真题): #{(zt_json.bytesize / 1e3).round} kB compressed"
# v170 🧠 逻辑清单 of the practice cards (tiyi/make_bb2_logic_page.py → tiyi/clogic.json {id: {baby|bb2|brg|mini: [tag, how, title, one]}})
# goes into its own data file zt/logic.js (window.NC_LOGIC), read by patch_blogic.py; it is small, so plain JSON
File.delete("zt/logic.js") if File.exist?("zt/logic.js")
if File.exist?("tiyi/clogic.json")
  lg = File.read("tiyi/clogic.json", encoding: "utf-8")
  File.write("zt/logic.js.tmp", "window.NC_LOGIC = " + lg.gsub("</", "<\\/") + ";\n")
  File.rename("zt/logic.js.tmp", "zt/logic.js")
  zt_tags << '<script src="zt/logic.js"></script>'
  lgd = JSON.parse(lg)
  puts "card logic list data file ./zt/logic.js: #{lgd.size} problems, #{lgd.values.sum(&:size)} cards, #{(File.size("zt/logic.js") / 1e6).round(2)} MB"
end
# v198 运行动画「简单版」 (tiyi/lshort_pack.py → tiyi/lshort.json) → zt/lshort.js (window.NC_LSHORT), read by patch_animshort.py
File.delete("zt/lshort.js") if File.exist?("zt/lshort.js")
if File.exist?("tiyi/lshort.json")
  lsj = File.read("tiyi/lshort.json", encoding: "utf-8")
  File.write("zt/lshort.js.tmp", "window.NC_LSHORT = " + lsj.gsub("</", "<\\/") + ";\n")
  File.rename("zt/lshort.js.tmp", "zt/lshort.js")
  zt_tags << '<script src="zt/lshort.js"></script>'
  puts "short-line data file ./zt/lshort.js: #{JSON.parse(lsj).size} problems, #{(File.size("zt/lshort.js") / 1e6).round(2)} MB"
end
File.delete("zt/lshortb.js") if File.exist?("zt/lshortb.js")
if File.exist?("tiyi/lshort_brg.json")
  lsb = File.read("tiyi/lshort_brg.json", encoding: "utf-8")
  File.write("zt/lshortb.js.tmp", "window.NC_LSHORT_B = " + lsb.gsub("</", "<\\/") + ";\n")
  File.rename("zt/lshortb.js.tmp", "zt/lshortb.js")
  zt_tags << '<script src="zt/lshortb.js"></script>'
  puts "short-line data file ./zt/lshortb.js (过渡题): #{JSON.parse(lsb).size} problems, #{(File.size("zt/lshortb.js") / 1e6).round(2)} MB"
end
# v200 ① 宝宝题 / ② 宝宝题 2 short lines (LS=baby2 / LS=bb2 tiyi/lshort_pack.py) → zt/lshortc.js (window.NC_LSHORT_C = {baby, bb2})
File.delete("zt/lshortc.js") if File.exist?("zt/lshortc.js")
if File.exist?("tiyi/lshort_baby2.json") && File.exist?("tiyi/lshort_bb2.json")
  lsc = '{"baby":' + File.read("tiyi/lshort_baby2.json", encoding: "utf-8") + ',"bb2":' + File.read("tiyi/lshort_bb2.json", encoding: "utf-8") + '}'
  File.write("zt/lshortc.js.tmp", "window.NC_LSHORT_C = " + lsc.gsub("</", "<\\/") + ";\n")
  File.rename("zt/lshortc.js.tmp", "zt/lshortc.js")
  zt_tags << '<script src="zt/lshortc.js"></script>'
  puts "short-line data file ./zt/lshortc.js (宝宝题 + 宝宝题 2): #{(File.size("zt/lshortc.js") / 1e6).round(2)} MB"
end
# v197 🔎 灰色字在这一行的白话 (tiyi/chipctx_pack.py → tiyi/chipctx.json) → its own data file zt/chip.js (window.NC_CHIP), read by patch_chipex.py
File.delete("zt/chip.js") if File.exist?("zt/chip.js")
if File.exist?("tiyi/chipctx.json")
  cc = File.read("tiyi/chipctx.json", encoding: "utf-8")
  File.write("zt/chip.js.tmp", "window.NC_CHIP = " + cc.gsub("</", "<\\/") + ";\n")
  File.rename("zt/chip.js.tmp", "zt/chip.js")
  zt_tags << '<script src="zt/chip.js"></script>'
  puts "grey-word data file ./zt/chip.js: #{JSON.parse(cc).size} problems, #{(File.size("zt/chip.js") / 1e6).round(2)} MB"
end
page_with = lambda { |tags| File.read("template.html", encoding: "utf-8").sub("__DATA__") { json }.sub("__BASICS__") { basics_json }.sub("__BTRACES__") { btraces_json }.sub("__PATS__") { pats_json }.sub("__VIDEOS__") { videos_json }.sub("__KP__") { kp_json }.sub("__ZT__") { zt_json }.sub("__ZTPARTS__") { tags.join("\n") }.sub("__HEAVY__") { heavy_b64 || "" }.sub("__ZDICT__") { LAZY ? [ZDICT].pack("m0") : "" } }
html = page_with.call(zt_tags)
if RELEASE
  File.write("#{RELEASE}/neetcode150.html", page_with.call(zt_tags_rel))
  puts "release page #{RELEASE}/neetcode150.html with 大厂真题 batches #{rel_batches.inspect}"
end
File.write("neetcode150.html.tmp", html)
File.rename("neetcode150.html.tmp", "neetcode150.html")   # in one step: scripts reading the page never see half of it
puts "skeletons: #{skel_n}"
puts "basics modules: #{basics.size}"
puts "extra problems: #{extra.size}"
puts "explained solutions: #{added}; traces attached: #{traced}; extensions: #{withext}; page bytes: #{html.bytesize}"
