#!/bin/sh
# Only the shapes (body, face shapes), not the colours: about a minute.   sh tools/people_geo.sh [names...]
cd "$(dirname "$0")/.."; [ $# = 0 ] && set -- ronnie tesia michael lisa randy nena you roberto
n=0; for p in "$@"; do python tools/build_family.py $p --geo 2>&1 | cut -c1-160 & n=$((n+1)); [ $((n%4)) = 0 ] && wait; done; wait
