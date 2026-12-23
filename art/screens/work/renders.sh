#!/bin/zsh
# Captures every screen into ../renders, two pages at a time, and closes its browser.
# zsh renders.sh            everything
# zsh renders.sh build 5-   only pages whose name contains one of these words ("5-" = the 5-wave version)
cd ${0:a:h}
mkdir -p ../renders
R=../renders; W=($@)
shots() { # width height suffix page states...   page "5-build" is build.html in the 5-wave version
  local w=$1 h=$2 x=$3 p=$4; shift 4
  if (( $#W )); then local hit=0 q; for q in $W; do [[ $p == *$q* ]] && hit=1; done; (( hit )) || return 0; fi
  local a=() u="$p.html?shot"
  [[ $p == 5-* ]] && u="${p#5-}.html?waves=5&shot"
  for s in $@; do a+=($R/$p-$s$x.png "$u#$s"); done
  WAIT=2600 nice node tools/snap.js $w $h $a
}
both() { shots 1920 1080 "" $@; shots 1280 720 "-720" $@; }
both title back
shots 1920 1080 "" title first quit credits
shots 1920 1080 "" 5-title first
both drive normal ready start late critical boss giant trick weapon repair
shots 1920 1080 "" drive resume
both pause round race
both settings comfort buttons
shots 1920 1080 "" settings calm driving listen swap picture keep sound reset
shots 1920 1080 "" pause build restart leave pad racerestart raceleave
shots 1920 1080 "" 5-pause round build restart leave
shots 1920 1080 "" build map place poor up near empty free upoor locked broken six
shots 1280 720 "-720" build map up near
shots 1920 1080 "" loot first super effects full merge
shots 1920 1080 "" race count race hit swarm last resume won lost
shots 1920 1080 "" prep map locked ride longname car towers three garage broke
shots 1920 1080 "" result win endless burst wreck
both 5-drive normal ready start late rush critical trick weapon repair
shots 1920 1080 "" 5-build map place poor up near empty free upoor broken
shots 1280 720 "-720" 5-build map up near
shots 1920 1080 "" 5-prep map
shots 1920 1080 "" 5-result win burst wreck
