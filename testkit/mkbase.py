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
# v185: cards start with the answer box hidden and the answer open; old tests get the old cards (cardMode) unless HIDE=1
# v86 hides the 🧩 热身小题 and the two 🔀 变形题 by default; the tests written before see them shown, as the page used to be (HIDE=1: as published)
if not os.environ.get('HIDE'):
    h = h.replace('<meta charset="utf-8">', '<meta charset="utf-8">\n<script>try { localStorage.setItem("nc150.hideMini", "false"); localStorage.setItem("nc150.hideMini2", "false"); localStorage.setItem("nc150.hideVary", "false"); localStorage.setItem("nc150.cardMode", \'{"pad":"show","ans":"hide"}\'); } catch (e) {}</script>', 1)
a = h.index('id="nc-data"')
b = h.find('\n})();\nwindow.ncReady.catch', a)
if b < 0: b = h.index('\n})();\n</script>', a)
g = lambda n: 'get %s(){ return typeof %s !== "undefined" ? %s : null; }' % (n, n, n)
hook = ('window.__T = {' + ', '.join(g(n) for n in ['DATA', 'MA', 'TA', 'S', 'ANIM', 'PLAY', 'LV', 'AF', 'TAF', 'PF', 'ASK', 'CFG', 'SKIP_MINI']) +
        ', curP, solsFor, maTr, maTotal, maPic, maRender, taStop, fitRoom, animGo, playStep, pausePlay, stopPlay, stopAnim, taRender, taGo, lvGo, lvTotal, lvClose' +
        (', varyStub, varySign, pyWantParams, pyWantLine, pyFixed, pyClasses' if 'function varySign(' in h else '') +
        (', evoParts, b2evoParts, s2vParts' if 'function s2vParts(' in h else '') + (', s2sumParts' if 'function s2sumParts(' in h else '') + (', keyFirstParts' if 'function keyFirstParts(' in h else '') + (', renderDetail, KF_OPEN' if 'const KF_OPEN' in h else '') + (', kfSeen, keySol, courseAt' if 'function kfSeen(' in h else '') + (', NBM, nbSet, nbOpen, nbDue, nbNew' if 'function nbSet(' in h else '') + (', kidStmt, headerOf, miniOf, animPic' if 'function kidStmt(' in h else '') + (', CX_SEL, cxTipHTML' if 'function cxTipHTML(' in h else '') + '};')
h = h[:b] + '\n' + hook + h[b:]
# v192 🍃 简单题先收起台阶卡: tests written before see the ladder on Easy problems too, unless ?ez=1 (tests/easyskip.html)
if 'function svEasyNow(' in h:
    i = h.index('\n') + 1
    h = h[:i] + "<script>try{if(!/[?&]ez=1/.test(location.search)&&localStorage.getItem('nc150.secVis')===null)localStorage.setItem('nc150.secVis','{\"easy\":\"show\",\"med\":\"show\"}');}catch(e){}</script>\n" + h[i:]
# v207 ✨ the moving background would keep headless tests busy: off unless ?motion=1
if 'function bgMotionRun(' in h:
    i = h.index('\n') + 1
    h = h[:i] + "<script>try{if(!/[?&]motion=1/.test(location.search))localStorage.setItem('nc150.bgMotion','false');else localStorage.removeItem('nc150.bgMotion');}catch(e){}</script>\n" + h[i:]
# v117 新手模式 is on by default and 📘 怎么学 opens on the first visit: tests see the full page unless ?nb=1 (and ?nbhow=1 for the first-visit panel)
if 'function nbSet(' in h:
    i = h.index('\n') + 1
    h = h[:i] + "<script>try{localStorage.setItem('nc150.newbie',/[?&]nb=1/.test(location.search)?'true':'false');if(/[?&]nbhow=1/.test(location.search))localStorage.removeItem('nc150.nbHowSeen');else localStorage.setItem('nc150.nbHowSeen','true')}catch(e){}</script>\n" + h[i:]
os.makedirs('/tmp/claude-501/shots', exist_ok=True)
def test(name):
    s = open(os.path.join(K, 'tests', name + '.html'), encoding='utf-8').read()
    s = s.replace("JSON.parse(document.getElementById('nc-data').textContent)", 'window.__T.DATA')
    return s.replace('(async function(){\n', '(async function(){\n  await (window.ncReady || Promise.resolve());\n', 1)
for name in sys.argv[2:]:
    open('/tmp/claude-501/shots/%s_page.html' % name, 'w', encoding='utf-8').write(h + '\n' + test(name))
print('pages:', ', '.join(n + '_page.html' for n in sys.argv[2:]))
