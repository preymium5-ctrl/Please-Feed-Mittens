#!/bin/sh
# Rebuild people from art/rocketbox, four at a time.  sh tools/people_all.sh [names...]   (the older hand-built people are in art/old/round5)
cd "$(dirname "$0")/.."; [ $# = 0 ] && set -- ronnie tesia michael lisa randy nena you roberto
n=0; for p in "$@"; do python tools/build_family.py $p 2>&1 | cut -c1-60 & n=$((n+1)); [ $((n%4)) = 0 ] && wait; done; wait
