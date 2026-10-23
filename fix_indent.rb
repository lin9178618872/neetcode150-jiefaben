t = File.read("trace_runner.py", encoding: "utf-8")
bad = <<~'X'
if not a:                                   # no type hint: fall back to the parameter name
    ln = name.lower()
    if ln in ("root", "subroot") and isinstance(value, list):
        return build_tree(value)
    if ln in ("p", "q") and isinstance(value, list):
        return build_tree(value)
    if ln in ("head", "list1", "list2", "l1", "l2") and isinstance(value, list):
        return build_list(value)
    if pid.startswith("meeting-schedule") and ln == "intervals" and isinstance(value, list):
        return [Interval(x[0], x[1]) for x in value]
X
raise "bad block not found" unless t.include?(bad)
good = bad.lines.map { |l| l.strip.empty? ? l : "    " + l }.join
t.sub!(bad) { good }
File.write("trace_runner.py", t)
puts "re-indented"
