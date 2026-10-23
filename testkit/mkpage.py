"""/tmp/claude-501/shots/page.html for screenshots = the built page (web fonts dropped so nothing waits on the network) + inject.html at the very end"""
import os, re, sys
K = os.path.dirname(os.path.abspath(__file__))
h = open(sys.argv[1] if len(sys.argv) > 1 else 'neetcode150.html', encoding='utf-8').read()
h = re.sub(r'<link rel="(preconnect|stylesheet)" href="https://fonts[^>]*>\n?', '', h)
os.makedirs('/tmp/claude-501/shots', exist_ok=True)
open('/tmp/claude-501/shots/page.html', 'w', encoding='utf-8').write(h + '\n' + open(os.path.join(K, 'inject.html'), encoding='utf-8').read())
print('page.html written')
