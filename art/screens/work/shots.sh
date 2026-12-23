#!/bin/zsh
# usage: shots.sh page state...   -> work/v/<page>-<state>.png
cd ${0:a:h}; mkdir -p v; p=$1; shift; a=(); for s in $@; do a+=(v/$p-$s.png "$p.html?shot#$s"); done; WAIT=${WAIT:-1500} node tools/snap.js ${W:-1920} ${H:-1080} $a
