#!/bin/bash
# usage: phone.sh name "query#/route"  — screenshot of page.html inside a 390×844 frame (headless Chrome windows are at least 500 wide)
D=/tmp/claude-501/shots
name=$1; q=$2
cat > $D/harness_$name.html <<HTML
<!doctype html><meta charset="utf-8"><style>html,body{margin:0;background:#888}iframe{border:0;width:390px;height:844px;background:#fff;display:block}</style>
<iframe src="page.html?$q"></iframe>
HTML
rm -rf "$D/ud_$name"; mkdir -p "$D/ud_$name"
CHROME="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
perl -e 'alarm 60; exec @ARGV' "$CHROME" --headless=new --use-mock-keychain --disable-gpu --no-first-run --no-default-browser-check --hide-scrollbars \
  --allow-file-access-from-files --user-data-dir="$D/ud_$name" --window-size=520,844 --virtual-time-budget=8000 --screenshot="$D/$name.png" "file://$D/harness_$name.html" >/dev/null 2>&1
rm -rf "$D/ud_$name"
ls -la "$D/$name.png" 2>/dev/null | awk '{print $5, $NF}'
