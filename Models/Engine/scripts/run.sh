#!/bin/bash
# Scan every piece of the simplified source, one Blender process per piece, so memory is
# released between pieces. A watchdog kills Blender above LIMIT_KB (default 4 GB).
# Pieces whose STL already exists are skipped, so a stopped run can be resumed.
# Usage: scripts/run.sh [out dir] [piece ...] [option=value ...]   (from Models/Engine; no pieces = all,
#        biggest first). Options, anywhere on the line (scripts/README.md has them all):
#   include_structure=true   also slice each plate with Cura's engine and save plate-<colour>-structure-<support>.blend
#                            with the supports and skirt in their own colours, and grams (structure.py)
#   support=normal|tree|none   support_where=everywhere|buildplate   layer=0.28   (for include_structure)
# Output (Marcelo 2026-12-02), everything centred on the origin:
#   <out>/parts/   each part's .stl and .blend
#   <out>/main/    engine.blend (every part together), engine-<colour>.stl, contact-sheet.png
#   <out>/plates/  plate-<colour>.stl and .blend, the parts turned and laid out to print
set -u
cd "$(dirname "$0")/.."
B=/Applications/Blender.app/Contents/MacOS/Blender
SRC=${SRC:-source/engine-parts.blend}
ARGS=(); INCLUDE_STRUCTURE=${INCLUDE_STRUCTURE:-false}
for a in "$@"; do
  case "$a" in
    include_structure=*) INCLUDE_STRUCTURE=${a#*=} ;;
    support=*) export SUPPORT=${a#*=} ;;
    support_where=*) export SUPPORT_WHERE=${a#*=} ;;
    layer=*) export LAYER=${a#*=} ;;
    *=*) echo "unknown option $a"; exit 1 ;;
    *) ARGS+=("$a") ;;
  esac
done
set -- "${ARGS[@]+"${ARGS[@]}"}"
OUT=${1:-output/v5}; shift 2>/dev/null || true
LIMIT_KB=${LIMIT_KB:-4000000}
P="$OUT/parts"
mkdir -p "$P"; touch "$OUT/log.txt"
NAMES="$*"
[ -z "$NAMES" ] && NAMES=$($B -b "$SRC" --python-expr "import bpy
for o in sorted((o for o in bpy.data.objects if o.type=='MESH'), key=lambda o:-len(o.data.polygons)): print('NAME', o.name)" 2>/dev/null | awk '/^NAME /{print $2}')
for n in $NAMES; do
  [ -f "$P/$n.stl" ] && { echo "skip $n"; continue; }
  L0=$(wc -l < "$OUT/log.txt" 2>/dev/null || echo 0)
  $B -b -P scripts/scan.py -- "$SRC" "$P" "$n" >> "$OUT/log.txt" 2>&1 &
  PID=$!; PEAK=0
  while kill -0 $PID 2>/dev/null; do
    R=$(ps -o rss= -p $PID 2>/dev/null | tr -d ' '); R=${R:-0}
    [ "$R" -gt "$PEAK" ] && PEAK=$R
    if [ "$R" -gt "$LIMIT_KB" ]; then kill $PID; echo "KILLED $n at $((R/1024)) MB"; fi
    sleep 1
  done
  echo "$n peak $((PEAK/1024)) MB $(grep "LOG [0-9]* $n G" "$OUT/log.txt" | tail -1 | cut -d' ' -f6-)"
  # pieces the shaping dropped that are big enough to mean the source needs fixing (shape.py WARN_LOOSE)
  [ -f "$OUT/warnings.txt" ] && sed -i '' "/^$n: /d" "$OUT/warnings.txt"     # this part's old warnings
  tail -n +$((L0 + 1)) "$OUT/log.txt" | grep "WARNING" | sed "s/^SHAPE /$n: /" | tee -a "$OUT/warnings.txt"
done
[ -s "$OUT/warnings.txt" ] && printf '\n!!!!!!!! WARNINGS: parts lost pieces, check the source (%s) !!!!!!!!\n%s\n\n' "$OUT/warnings.txt" "$(cat "$OUT/warnings.txt")"
# make parts that sit on each other fit (pulley holes opened to their pins, pockets cut for them).
# NO_FIT=1 skips it: v6 has holes for metal pins instead of printed pins (Marcelo 2026-11-22).
[ -z "${NO_FIT:-}" ] && $B -b -P scripts/fit.py -- "$P" 2>&1 | grep -E "^FIT|Error"
# each part's .blend as a normal file that opens with the part showing, centred
$B -b -P scripts/partblends.py -- "$P" 2>&1 | grep -E "Error"
# every part together in its print colour: main/engine.blend, and one STL per colour
$B -b -P scripts/assemble.py -- "$OUT" 2>&1 | grep -E "^ASSEMBLE|Error"
$B -b "$OUT/main/engine.blend" -P scripts/sheet.py -- "$OUT/main/contact-sheet.png" 4 2>&1 | grep -E "SHEET|Error"
# print plates: each colour's parts turned for the least support and laid out on the bed
$B -b "$OUT/main/engine.blend" -P scripts/plates.py 2>&1 | grep -E "^PLATE|Error"
# print structure preview: slice each plate, draw supports and skirt in their own colours, grams per plate
if [ "$INCLUDE_STRUCTURE" = true ]; then
  $B -b -P scripts/structure.py -- "$OUT" 2>&1 | grep -E "^STRUCT|Error"
fi
# every STL must be a closed solid; a hole stops here, loudly (checkstl.py, Marcelo 2026-12-04)
$B -b -P scripts/checkstl.py -- "$OUT" 2>&1 | grep -E "^CHECKSTL|Error"
