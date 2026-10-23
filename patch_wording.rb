# One-off patch: the recorded state is captured BEFORE the line runs — say so accurately
t = File.read("template.html", encoding: "utf-8")
[
  ['<div class="step-line"><span class="ln">第 \' + st.l + \' 行</span>',
   '<div class="step-line"><span class="ln">即将执行 · 第 \' + st.l + \' 行</span>'],
  ['<span class="lbl">这一步的变化</span>\' + changeTxt',
   '<span class="lbl">刚刚发生了什么</span>\' + changeTxt'],
  ['<span class="lbl">这一步的变化</span><div>没有变量改变，只是做了判断或跳转</div>',
   '<span class="lbl">刚刚发生了什么</span><div>上一行只是判断或跳转，没有改变任何变量</div>']
].each do |a, b|
  raise "not found: #{a[0, 40]}" unless t.include?(a)
  t.sub!(a) { b }
end
File.write("template.html", t)
puts "patched"
