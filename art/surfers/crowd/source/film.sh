#!/bin/zsh
# The crowd film: one still backdrop, then the running crowd over it. Picks up where it stopped if a try fails. Delete ../work/film to start over.
# ./film.sh [percent] [samples] [frames]
cd "${0:A:h}"; p=${1:-100}; s=${2:-8}; n=${3:-135}; f=../work/film; mkdir -p $f
[[ -f ../work/plate.png ]] || ./b.sh shots.py plate $p 64 | grep -E "Error|SHOT"
for try in {1..12}; do
  (( $(ls $f | wc -l) >= n )) && break
  ./b.sh shots.py film $p $s 0 $((n-1)) > ../work/film.log 2>&1; echo "try $try: $(ls $f | wc -l) frames"
done
(( $(ls $f | wc -l) >= n )) || { echo "film is not complete"; exit 1; }
ffmpeg -v error -y -loop 1 -framerate 30 -i ../work/plate.png -framerate 30 -i $f/%04d.png -filter_complex "[0][1]overlay=shortest=1:format=auto,format=yuv420p" -c:v libx264 -crf 17 -movflags +faststart ../renders/crowd-run.mp4 && ls -la ../renders/crowd-run.mp4
