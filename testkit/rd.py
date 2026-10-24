"""print the JSON a test wrote into /tmp/claude-501/shots/<name>_dom.html (<pre id="testout" …>TESTOUT…TESTEND): python rd.py name"""
import re, json, html, sys
s = open('/tmp/claude-501/shots/%s_dom.html' % sys.argv[1], encoding='utf-8').read()
m = re.search(r'<pre id="testout"[^>]*>TESTOUT(.*?)TESTEND', s, re.S)
print(json.dumps(json.loads(html.unescape(m.group(1))), ensure_ascii=False) if m else 'NO RESULT')
