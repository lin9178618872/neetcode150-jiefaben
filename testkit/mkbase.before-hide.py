"""Test pages for headless Chrome: the built page without web fonts / highlight.js (nothing waits on the network), plus a
test-only hook window.__T into the page script, plus tests/<name>.html → /tmp/claude-501/shots/<name>_page.html
usage: python mkbase.py neetcode150.html name1 name2 …"""
import os, re, sys
K = os.path.dirname(os.path.abspath(__file__))
h = open(sys.argv[1], encoding='utf-8').read()
h = re.sub(r'<link rel="(preconnect|stylesheet)" href="https://fonts[^>]*>\n?', '', h)
h = h.replace('<script src="https://cdnjs.cloudflare.com/ajax/libs/highlight.js/11.9.0/highlight.min.js"></script>', '', 1)
import urllib.parse
zt_url = 'file://' + urllib.parse.quote(os.environ.get('ZTDIR') or os.path.join(os.path.dirname(K), 'zt')) + '/'   # ZTDIR: a copy (tests running while the page is rebuilt)
h = h.replace('<script src="zt/', '<script src="' + zt_url)    # 🏢 大厂真题 data files, from the project folder
a = h.index('id="nc-data"')
b = h.find('\n})();\nwindow.ncReady.catch', a)
if b < 0: b = h.index('\n})();\n</script>', a)
g = lambda n: 'get %s(){ return typeof %s !== "undefined" ? %s : null; }' % (n, n, n)
hook = ('window.__T = {' + ', '.join(g(n) for n in ['DATA', 'MA', 'TA', 'S', 'ANIM', 'PLAY', 'LV', 'AF', 'TAF', 'PF']) +
        ', curP, solsFor, maTr, maTotal, maPic, maRender, taStop, fitRoom, animGo, playStep, pausePlay, stopPlay, stopAnim, taRender, taGo, lvGo, lvTotal, lvClose' +
        (', varyStub, varySign, pyWantParams, pyWantLine, pyFixed, pyClasses' if 'function varySign(' in h else '') + '};')
h = h[:b] + '\n' + hook + h[b:]
os.makedirs('/tmp/claude-501/shots', exist_ok=True)
def test(name):
    s = open(os.path.join(K, 'tests', name + '.html'), encoding='utf-8').read()
    s = s.replace("JSON.parse(document.getElementById('nc-data').textContent)", 'window.__T.DATA')
    return s.replace('(async function(){\n', '(async function(){\n  await (window.ncReady || Promise.resolve());\n', 1)
for name in sys.argv[2:]:
    open('/tmp/claude-501/shots/%s_page.html' % name, 'w', encoding='utf-8').write(h + '\n' + test(name))
print('pages:', ', '.join(n + '_page.html' for n in sys.argv[2:]))
