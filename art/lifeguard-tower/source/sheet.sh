# film strip of one clip: sh sheet.sh Run guard 8
C=$1; K=${2:-guard}; N=${3:-8}; L=${4:-72}; W=$(python3 -c "print({'guard':2.6,'muscle':3.6,'hunk':9}['$K'])")
S=$(python3 -c "print(';'.join('$K@$C@%g:%g,0,%s'%(i*$L/$N,(i-($N-1)/2)*$W,'${5:-55}') for i in range($N)))")
NAME=clip-$C NOTOWER=1 CREW="$S" VIEW="0,1.6,$(python3 -c "print(6.2*$N*$W/8/2.6*2.1)"),1.2" LENS=60 ASPECT=3.4 PX=440 SPP=8 sh run.sh "whistler clip $C" look.py
