#!/bin/bash
# usage: [SIZE=w,h] [FLAGS=...] [QS=query] dump.sh name [budget_ms] [max_seconds]
# headless Chrome --dump-dom of /tmp/claude-501/shots/<name>_page.html, stopped as soon as the test has written
# <pre id="testout">…TESTEND</pre>; prints the JSON result. Fake keychain, real HOME: no keychain dialogs.
D=/tmp/claude-501/shots
name=$1; budget=${2:-60000}; max=${3:-300}
page=$D/${name}_page.html; out=$D/${name}_dom.html
ud=$D/ud_dump_$$; rm -rf "$ud"; mkdir -p "$ud"; : > "$out"
CHROME="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
"$CHROME" --headless=new --use-mock-keychain --disable-gpu --no-first-run --no-default-browser-check --user-data-dir="$ud" $FLAGS \
  --window-size=${SIZE:-1280,900} --virtual-time-budget=$budget --dump-dom "file://$page?$QS" > "$out" 2>/dev/null &
pid=$!
t0=$(date +%s)
while kill -0 $pid 2>/dev/null; do
  if grep -q 'TESTEND</pre>' "$out" 2>/dev/null; then perl -e 'select(undef,undef,undef,1.5)'; break; fi
  [ $(( $(date +%s) - t0 )) -ge $max ] && { echo "timeout after ${max}s"; break; }
  perl -e 'select(undef,undef,undef,0.5)'
done
kill $pid 2>/dev/null; wait $pid 2>/dev/null
rm -rf "$ud"
PY=$(ls -d ~/.local/share/uv/python/cpython-3.12*/bin/python3.12 | head -1); "$PY" -c "
import re, json, html, sys
s = open('$out', encoding='utf-8').read()
m = re.search(r'<pre id=\"testout\">TESTOUT(.*?)TESTEND</pre>', s, re.S)
print('[$name %ss] ' % ($(date +%s) - $t0) + (json.dumps(json.loads(html.unescape(m.group(1))), ensure_ascii=False) if m else 'NO RESULT'))
"
