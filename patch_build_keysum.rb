b = File.read("build.rb", encoding: "utf-8")
old = '  target["keysum"] = kj["summary"].to_s.strip' + "\n"
raise "missing" unless b.include?(old)
b.sub!(old) { '  target["keysum"] = kj["summary"].to_s.strip.sub(/\A关键(?:就一句|就是|是|在于)?[：:，,]?\s*/, "")  # the card label already says 这题的关键' + "\n" }
File.write("build.rb", b)
