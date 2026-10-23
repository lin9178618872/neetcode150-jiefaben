"""v133: the user: 「这些网站不能跳转」 — a 🔗 相似的题 link (<a href="#/<id>">) did nothing in the claude.ai viewer, which takes link
clicks over (it opens links outside the page). Every in-page link (href starting with "#") is now followed by the page itself:
a click without a modifier key is caught first (capture phase), its default stopped, and location.hash set from the link —
the router (hashchange → route) does the rest. Other handlers on the link still run (nothing stops the event). Run last."""
t = open('template.html', encoding='utf-8').read()

def sub(a, b, n=1):
    global t
    assert t.count(a) == n, (t.count(a), a[:90])
    t = t.replace(a, b)

sub("function go(id){ if (id) location.hash = '#/' + id; }", """function go(id){ if (id) location.hash = '#/' + id; }
/* v133: the page follows its own #… links (the claude.ai viewer would take the click and open it outside the page) */
if (typeof document !== 'undefined') document.addEventListener('click', e => {
  if (e.button || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
  const a = e.target.closest && e.target.closest('a[href^="#"]');
  if (!a || a.target === '_blank') return;
  e.preventDefault();
  const h = a.getAttribute('href');
  if (location.hash !== h) location.hash = h;
}, true);""")
open('template.html', 'w', encoding='utf-8').write(t)
print('patched in-page links')
