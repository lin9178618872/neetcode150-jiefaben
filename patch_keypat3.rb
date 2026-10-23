t = File.read("template.html", encoding: "utf-8")
a = "row.scrollIntoView({block: center ? 'center' : 'nearest', behavior: 'smooth'});"
raise "missing" unless t.include?(a)
t.sub!(a) { "row.scrollIntoView(center ? {block: 'center'} : {block: 'nearest', behavior: 'smooth'});" }
File.write("template.html", t)
puts "ok"
