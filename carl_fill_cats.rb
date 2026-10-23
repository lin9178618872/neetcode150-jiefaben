# Give the leftover problems a category from their LeetCode topic tags.
require "json"

# tag -> category, most specific first
RULES = [
  ["Monotonic Stack", "单调栈"],
  ["Trie", "字符串"],
  ["Union Find", "图论"],
  ["Graph", "图论"],
  ["Topological Sort", "图论"],
  ["Shortest Path", "图论"],
  ["Backtracking", "回溯算法"],
  ["Dynamic Programming", "动态规划"],
  ["Greedy", "贪心算法"],
  ["Binary Search Tree", "二叉树"],
  ["Binary Tree", "二叉树"],
  ["Tree", "二叉树"],
  ["Linked List", "链表"],
  ["Stack", "栈与队列"],
  ["Queue", "栈与队列"],
  ["Monotonic Queue", "栈与队列"],
  ["Heap (Priority Queue)", "栈与队列"],
  ["Binary Search", "二分查找"],
  ["Sliding Window", "滑动窗口"],
  ["Two Pointers", "双指针法"],
  ["Hash Table", "哈希表"],
  ["String", "字符串"],
  ["Bit Manipulation", "位运算"],
  ["Matrix", "数组"],
  ["Array", "数组"],
  ["Math", "数学"]
]

todo = JSON.parse(File.read("carl_todo.json", encoding: "utf-8"))
todo.each do |r|
  next unless r["cat"] == "其他"
  f = "tags_raw/#{r['slug']}.json"
  tags = File.exist?(f) ? ((JSON.parse(File.read(f, encoding: "utf-8"))["data"] || {})["question"] || {}).fetch("topicTags", []).map { |t| t["name"] } : []
  hit = RULES.find { |tag, _| tags.include?(tag) }
  r["cat"] = hit ? hit[1] : "其他"
  r["tags"] = tags
end

# keep the repo's order first, then the leftovers by number, grouped by category
CAT_ORDER = ["数组", "链表", "哈希表", "字符串", "双指针法", "滑动窗口", "二分查找", "栈与队列",
             "二叉树", "回溯算法", "贪心算法", "动态规划", "单调栈", "图论", "位运算", "数学", "其他"]
todo.sort_by! { |r| [CAT_ORDER.index(r["cat"]) || 99, r["order"] || 9999, r["num"]] }
File.write("carl_todo.json", JSON.pretty_generate(todo))

puts "最终分类："
todo.group_by { |r| r["cat"] }.sort_by { |k, _| CAT_ORDER.index(k) || 99 }.each { |k, v| puts "  #{k}: #{v.size}" }
puts "总计 #{todo.size} 题"
