#!/bin/bash
# usage: shot.sh name "query#/route" "WxH"   (PAGE=... to use another page). Fake keychain, real HOME: no keychain dialogs.
D=/tmp/claude-501/shots
PAGE=${PAGE:-$D/page.html}
name=$1; q=$2; size=${3:-1280x900}
W=${size%x*}; H=${size#*x}
rm -rf "$D/ud_$name"; mkdir -p "$D/ud_$name"
CHROME="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
perl -e 'alarm 60; exec @ARGV' "$CHROME" --headless=new --use-mock-keychain --disable-gpu --no-first-run --no-default-browser-check $FLAGS \
  --hide-scrollbars --user-data-dir="$D/ud_$name" --window-size=$W,$H --virtual-time-budget=6000 --screenshot="$D/$name.png" "file://$PAGE?$q" >/dev/null 2>&1
rm -rf "$D/ud_$name"
ls -la "$D/$name.png" 2>/dev/null | awk '{print $5, $NF}'
