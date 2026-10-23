"""the page's own script (the biggest non-JSON <script>) → /tmp/claude-501/app.js, for check.js"""
import re, sys
s = open(sys.argv[1] if len(sys.argv) > 1 else 'neetcode150.html', encoding='utf-8').read()
blocks = re.findall(r'<script(?![^>]*type="(?:application/json|text/plain)")[^>]*>(.*?)</script>', s, re.S)
open('/tmp/claude-501/app.js', 'w', encoding='utf-8').write(max(blocks, key=len))
