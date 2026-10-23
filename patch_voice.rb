# One-off patch: pick a proper Mandarin voice, and let the reader choose one
t = File.read("template.html", encoding: "utf-8")
def rep!(t, a, b)
  raise "not found: #{a[0, 80]}" unless t.include?(a)
  t.sub!(a) { b }
end

rep!(t, "function zhVoice(){\n  try {\n    const vs = window.speechSynthesis.getVoices() || [];\n    return vs.find(v => /^zh[-_]CN/i.test(v.lang)) || vs.find(v => /^zh/i.test(v.lang)) || null;\n  } catch (e) { return null; }\n}", <<~'JS'.chomp)
// macOS/Windows ship novelty voices that read Mandarin in a silly tone; rank them last.
const NOVELTY = /eddy|flo|grandma|grandpa|reed|rocko|sandy|shelley|superstar|bubbles|jester|trinoids|whisper|bells|boing|bahh|wobble|organ|cellos|zarvox|albert|bad news|good news|novelty/i;
const GOOD_ZH = /ting-?ting|婷婷|li-?mu|yu-?shu|lili|li li|meijia|美佳|sinji|xiaoxiao|xiaoyi|yunxi|yunyang|huihui|kangkang|tianxin|siri/i;
function zhVoices(){
  try {
    const vs = window.speechSynthesis.getVoices() || [];
    const zh = vs.filter(v => /^zh/i.test(v.lang));
    const score = v => {
      let s = 0;
      if (/^zh[-_]?CN/i.test(v.lang)) s += 40;            // Mainland Mandarin first
      if (GOOD_ZH.test(v.name)) s += 20;
      if (/premium|enhanced|增强|优质|natural|neural/i.test(v.name)) s += 15;
      if (v.localService) s += 3;
      if (NOVELTY.test(v.name)) s -= 60;                   // novelty voices last
      return s;
    };
    return zh.sort((a, b) => score(b) - score(a));
  } catch (e) { return []; }
}
function zhVoice(){
  const vs = zhVoices();
  if (!vs.length) return null;
  const saved = ls.get('playVoiceName', '');
  return (saved && vs.find(v => v.name === saved)) || vs[0];
}
JS

# voice picker in the play bar
rep!(t, "    '<label><input type=\"checkbox\" id=\"plVoice\"' + (PLAY.voice ? ' checked' : '') + '> 朗读</label>' +",
        "    '<label><input type=\"checkbox\" id=\"plVoice\"' + (PLAY.voice ? ' checked' : '') + '> 朗读</label>' +\n" \
        "    (PLAY.voice && zhVoices().length ? '<label>声音 <select id=\"plVoiceName\">' + zhVoices().map(v => '<option value=\"' + esc(v.name) + '\"' + ((zhVoice() && zhVoice().name === v.name) ? ' selected' : '') + '>' + esc(v.name) + '</option>').join('') + '</select></label>' : '') +")
rep!(t, "  $('#plVoice').onchange = e => { PLAY.voice = e.target.checked; ls.set('playVoice', PLAY.voice); playStep(PLAY.i); };",
        "  $('#plVoice').onchange = e => { PLAY.voice = e.target.checked; ls.set('playVoice', PLAY.voice); playStep(PLAY.i); };\n" \
        "  const vn = $('#plVoiceName');\n" \
        "  if (vn) vn.onchange = e => { ls.set('playVoiceName', e.target.value); playStep(PLAY.i); };")

# voices load asynchronously in some browsers: refresh the picker when they arrive
rep!(t, "function startPlay(){",
        "if (typeof window !== 'undefined' && window.speechSynthesis) {\n" \
        "  window.speechSynthesis.onvoiceschanged = () => { if (PLAY.on) renderPlayBar(); };\n" \
        "}\n" \
        "function startPlay(){")

File.write("template.html", t)
puts "patched"
