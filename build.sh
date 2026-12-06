#!/bin/bash
# The whole build: template.before-vivid.html + every patch in order → template.html, then build.rb → neetcode150.html.
# Stops at the first patch that fails (so a half-patched page is never built), then checks the page script's syntax.
cd "$(dirname "$0")"
PY=$(ls -d ~/.local/share/uv/python/cpython-3.12*/bin/python3.12 | head -1)
cp template.before-vivid.html template.html || exit 1
for p in patch_vivid patch_vivid_play patch_videos patch_tiyi patch_say patch_lineanim patch_tyanim patch_fit patch_exhl patch_sticker \
         patch_summary patch_askfold patch_histback patch_mini patch_minianim patch_miniex patch_evo patch_baby patch_vary patch_b2m patch_en patch_kp patch_mobile patch_tidy patch_pyonly patch_animex patch_steadybar patch_pyrun patch_freq patch_kpuse patch_sigfix patch_zhenti patch_zip patch_ztlist patch_lazy patch_wrapfix patch_hide patch_tymove patch_side patch_exwhy patch_ladder patch_exo patch_varyorder patch_resume patch_nocomment patch_cardline patch_b2evo patch_s2v patch_sum2 patch_keyfirst patch_mobfit patch_layout patch_kffirst patch_kfseen patch_newbie patch_kidanim patch_mid patch_copy patch_vary4 patch_vary5 patch_plain patch_sim patch_dirs patch_vary6 patch_star patch_mmap patch_up patch_starsum patch_midf patch_clean patch_mmstep patch_cx patch_best patch_cbest patch_bestfile patch_baby2 patch_hashlink patch_stmt patch_why patch_cwhy patch_wdrag patch_sidepeek patch_toppeek patch_canim patch_draftfix patch_step2 patch_blogic patch_minihide patch_skiphint patch_secvis patch_readmode patch_nbsol patch_okey patch_easyskip patch_medskip patch_chipex patch_animshort patch_notesimple patch_sumsimple patch_bgart patch_studyplan patch_easysol patch_blocks patch_fontsize; do
  "$PY" $p.py > /tmp/claude-501/patch_out.txt && { [ $p = patch_fontsize ] && cat /tmp/claude-501/patch_out.txt; true; } || { echo "FAIL: $p.py — nothing built"; exit 1; }
done
"$PY" tiyi/exo_build.py || exit 1
"$PY" tiyi/stmt_pack.py || exit 1
"$PY" tiyi/chipctx_pack.py || exit 1
"$PY" tiyi/blocks_pack.py || exit 1
"$PY" tiyi/lshort_pack.py || exit 1
LS=brg "$PY" tiyi/lshort_pack.py || exit 1
LS=baby2 "$PY" tiyi/lshort_pack.py || exit 1
LS=bb2 "$PY" tiyi/lshort_pack.py || exit 1
ruby -Eutf-8 -rjson build.rb | grep -iE "baby|variant|english|knowledge|frequency|company problems|大厂真题|原题的例子|comments taken|nicknames|ladder fixes|more variants|summaries|plain-words|similar problems|variation directions|interview stars|complexity on cards|best solutions|best answers|new baby questions|new warm-ups|statements|why the code|card animations|新手写法|好懂版|分块学|原题关键句|baby 2 + bridge|card logic list|grey-word|short-line|upgraded follow-ups|direction cards|usage|招式|compress|packed|warn|error" || exit 1
"$PY" testkit/appjs.py neetcode150.html && osascript -l JavaScript testkit/check.js /tmp/claude-501/app.js || exit 1
ls -la neetcode150.html | awk '{print "page:", $5, "bytes"}'
