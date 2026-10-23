# One-off patch: snapshot the arguments before the run, and mark deleted variables distinctly from None
t = File.read("trace_runner.py", encoding: "utf-8")

n = t.gsub!("diff[k] = None", 'diff[k] = {"__del": True}')
raise "deletion marker not found" unless n

anchor = "    steps, prev, extra = [], {}, {\"trunc\": False}"
raise "steps anchor not found" unless t.include?(anchor)
t.sub!(anchor) { "    args_before = {k: conv(v) for k, v in call_kwargs.items()}\n" + anchor }

old_args = "        \"args\": {k: conv(v) for k, v in call_kwargs.items()},"
raise "args anchor not found" unless t.include?(old_args)
t.sub!(old_args) { "        \"args\": args_before," }

File.write("trace_runner.py", t)
puts "patched"
