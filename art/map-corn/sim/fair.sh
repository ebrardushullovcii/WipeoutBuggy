#!/bin/bash
# bash fair.sh <rounds per way of playing and difficulty>      in a copy of the repo, see the README
export OUT=$(mktemp -d) V='{"no lanes":{"roam":true},"lanes":{"roam":{"lanes":true}},"lanes, 75 % follow":{"roam":{"lanes":{"share":0.75}}},"lanes drawn on purpose":{"roam":{"lanes":true},"brain":{"draw":true}}}'
for p in 0 1 2 3; do node fair.mjs $p 4 ${1:-4} & done; wait
python3 - "$OUT" <<'P'
import json,sys,glob
r=sum((json.load(open(f)) for f in sorted(glob.glob(sys.argv[1]+'/fair-*.json'))),[])
for n in dict.fromkeys(q['name'] for q in r):
    for D in ('Medium','Hard'):
        l=[q for q in r if q['name']==n and q['difficulty']==D]; s=lambda k:sum(q[k] or 0 for q in l); m=len(l)
        print('%-24s %-6s win %3.0f%% (car %3.0f mixed %3.0f tower %3.0f) tank %4.0f min %.1f buggy %2.0f%% | reach tank %4.1f%%, walk %.2fx, most %.1fx, %3.0f s | lane time %2.0f%% | stuck %d of %d'%(n,D,100*s('won')/m,*[100*sum(q['won'] for q in l if q['style']==t)/max(1,sum(q['style']==t for q in l)) for t in ('car','mixed','tower')],s('tank')/m,s('min')/m,100*s('car')/(s('car')+s('tower')),100*s('reach')/s('seen'),s('walk')/max(1,s('direct')),max(q['most'] for q in l),s('time')/max(1,s('reach')),100*s('laneT')/s('allT'),s('stuck'),s('seen')))
P
