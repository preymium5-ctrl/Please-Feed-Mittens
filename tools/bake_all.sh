#!/bin/sh
# Rebuild the whole house: geometry, light, pictures.  sh tools/bake_all.sh [samples]
cd "$(dirname "$0")/.." && python tools/build_house.py | head -2 && for f in 0 1; do for s in 0 1 2; do "/c/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b --factory-startup -P tools/bake_house.py -- $f $s ${1:-128} 2>&1 | grep -E "BAKED|Traceback|Error:"; done; done && python tools/pack_light.py && python tools/pack_house.py
