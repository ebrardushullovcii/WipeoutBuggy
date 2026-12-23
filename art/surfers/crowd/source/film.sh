#!/bin/zsh
# The crowd film: one still backdrop, then the running crowd over it, in short jobs. Finished frames are kept, so it can be started again. Delete ../work/film to start over.
# ./film.sh [percent] [samples] [frames] [frames per job]
cd "${0:A:h}"; p=${1:-100}; s=${2:-8}; n=${3:-135}; k=${4:-27}; f=../work/film; mkdir -p $f
[[ -f ../work/plate.png ]] || ./b.sh --gpu shots.py plate $p 64 > ../work/plate.log 2>&1 || exit 1
for try in 1 2 3; do for ((a = 0; a < n; a += k)); do
  e=$((a + k - 1 < n ? a + k - 1 : n - 1)); m=0; for ((i = a; i <= e; i++)); do [[ -f $f/${(l:4::0:)i}.png ]] || m=1; done
  (( m )) && { ./b.sh --gpu shots.py film $p $s $a $e > ../work/film.log 2>&1; echo "frames $a to $e: $(ls $f | wc -l) of $n"; }
done; done
(( $(ls $f | wc -l) == n )) || { echo "film is not complete"; exit 1; }
ffmpeg -v error -y -threads 3 -loop 1 -framerate 30 -i ../work/plate.png -framerate 30 -i $f/%04d.png -filter_complex "[0][1]overlay=shortest=1:format=auto,format=yuv420p" -c:v libx264 -crf 17 -threads 3 -movflags +faststart ../renders/crowd-run.mp4 && ls -la ../renders/crowd-run.mp4
