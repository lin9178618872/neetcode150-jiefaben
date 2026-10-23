"""v113: phone mode (html.m) — the user asked to make the site easier on a phone. testkit/tests/mobaudit.html found no sideways
scrolling, but many small buttons only 19–27 px tall (🔊, 🎬, 问, 🤔, 知识点 chips, folds …) and labels at 10 px. In phone mode every
button / link / fold row gets at least a 34 px tap target (inline ones 32 px), and the tiny labels go up to 11.5 px. Run LAST."""
t = open('template.html', encoding='utf-8').read()
a = ".mini-evo[hidden]{display:none}"
assert t.count(a) == 1
css = (
  # inline icon buttons that sit in the text (🔊 🎬 问): a 32 px square
  "html.m .say.say-ln,html.m .lv-btn,html.m .xl-ask{display:inline-flex;align-items:center;justify-content:center;min-width:32px;min-height:32px;padding:0 6px;opacity:1;vertical-align:middle}"
  # ordinary buttons and pill links: 34 px tall
  "html.m .say,html.m .mini-b,html.m .mini-en,html.m .exwhy-b,html.m .ms,html.m .kp-chip,html.m .fq-more,html.m .fq-co.more,html.m .kpu-more,"
  "html.m .kfa-open,html.m .kfw-play,html.m .kfa-bar button,html.m .ksim-more,html.m .vnote-btn,html.m a.vchip,html.m .ksim-go,html.m .tab,html.m .lv-bar button"
  "{min-height:34px;display:inline-flex;align-items:center}"
  # fold rows (summary) and small links in the title block / next-problem list
  "html.m #detail summary{min-height:34px;display:flex;align-items:center}"
  "html.m #detail .from-link,html.m #detail .carl-link,html.m #detail .links a,html.m .next a.t,html.m .next .done{display:inline-flex;align-items:center;min-height:32px}"
  # tiny labels
  "html.m .tag,html.m .vsrc,html.m .kb,html.m .lang,html.m .evo-b{font-size:11.5px}"
  "html.m .evo-b{width:22px;height:22px}"
)
t = t.replace(a, a + css)
open('template.html', 'w', encoding='utf-8').write(t)
print('patched phone tap targets')
