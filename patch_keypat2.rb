t = File.read("template.html", encoding: "utf-8")
def rep!(t, a, b)
  raise "not found: #{a[0, 90]}" unless t.include?(a)
  t.sub!(a) { b }
end
rep!(t, "function goKeyLine(n){", "function goKeyLine(n, center){")
rep!(t, "  } else row.scrollIntoView({block: 'nearest', behavior: 'smooth'});\n  row.classList.remove('flash-key');",
        "  } else row.scrollIntoView({block: center ? 'center' : 'nearest', behavior: 'smooth'});\n  row.classList.remove('flash-key');")
rep!(t, "setTimeout(() => goKeyLine(n), 120); }", "setTimeout(() => goKeyLine(n, true), 120); }")
File.write("template.html", t)
puts "ok"
