# the rest of run_all for release/v118 (macov v0–v2, excov, evocov, funcwin, mobtest, wincov)
PY=$(ls -d ~/.local/share/uv/python/cpython-3.12*/bin/python3.12 | head -1)
export ZTDIR=/tmp/claude-501/shots/zt_runall; rm -rf "$ZTDIR"; mkdir -p "$ZTDIR"; cp release/v118/zt/zt-*.js "$ZTDIR"/
"$PY" testkit/mkbase.py release/v118/neetcode150.html macov excov evocov funcwin mobtest wincov >/dev/null
for lv in v0 v1 v2; do QS=lv=$lv testkit/dump.sh macov 900000 1500; done
for lv in mini baby v0 v1 v2; do QS=lv=$lv testkit/dump.sh excov 400000 900; done
testkit/dump.sh evocov 400000 900
testkit/dump.sh funcwin 200000 600
testkit/dump.sh mobtest 200000 600
FLAGS=--force-prefers-reduced-motion testkit/dump.sh wincov 900000 1500
QS=play=1 FLAGS=--force-prefers-reduced-motion testkit/dump.sh wincov 900000 1500
echo ALLDONE
