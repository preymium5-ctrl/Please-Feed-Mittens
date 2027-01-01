#!/bin/sh
# dump all eight avatars, four at a time
cd "$(dirname "$0")/.."; B="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"; n=0
for m in ${@:-Male_Adult_14 Female_Adult_03 Sports_Male_04 Female_Child_01 Male_Child_01 Male_Adult_09 Female_Adult_09 Male_Adult_11}; do "$B" -b --factory-startup -P tools/rocketbox_dump.py -- $m 2>&1 | grep -E "DUMP|Error|line " & n=$((n+1)); [ $((n%4)) = 0 ] && wait; done; wait
