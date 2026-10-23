#!/bin/bash
# usage: testkit/run_all.sh [neetcode150.html]  — every test in testkit/tests on the built page, one after another
# (the 🍼 and 🔀 cards too: matest / macov / excov with ?lv=baby, v0, v1). Results: one JSON line per test.
cd "$(dirname "$0")/.."
PY=$(ls -d ~/.local/share/uv/python/cpython-3.12*/bin/python3.12 | head -1)
export ZTDIR=/tmp/claude-501/shots/zt_runall; rm -rf "$ZTDIR"; mkdir -p "$ZTDIR"; cp "${ZTSRC:-zt}"/zt-*.js "$ZTDIR"/   # the data files as they are now (the page may be rebuilt meanwhile)
"$PY" testkit/mkbase.py "${1:-neetcode150.html}" babytest typetest b2mtest varytest matest macov excov evocov funcwin mobtest wincov >/dev/null
testkit/dump.sh babytest 200000 600
testkit/dump.sh typetest 400000 900
testkit/dump.sh b2mtest 400000 900
QS=mob=1 testkit/dump.sh b2mtest 400000 900
testkit/dump.sh varytest 300000 600
for lv in mini baby v0 v1 v2; do QS=lv=$lv testkit/dump.sh matest 400000 900; done
for lv in mini baby v0 v1 v2; do QS=lv=$lv testkit/dump.sh macov 900000 1500; done
for lv in mini baby v0 v1 v2; do QS=lv=$lv testkit/dump.sh excov 400000 900; done
testkit/dump.sh evocov 400000 900
testkit/dump.sh funcwin 200000 600
testkit/dump.sh mobtest 200000 600
FLAGS=--force-prefers-reduced-motion testkit/dump.sh wincov 900000 1500
QS=play=1 FLAGS=--force-prefers-reduced-motion testkit/dump.sh wincov 900000 1500
