#!/bin/bash
# film.sh tide|trip|stuff: a silent film of one mode, apart from the speed runs. Start it through the line:
#   LATER=1 bash /d/UnrealSetup/turn.sh unreal 4100 bash Game/Tools/modes-pc/film.sh tide
export MSYS_NO_PATHCONV=1 MSYS2_ARG_CONV_EXCL='*'
E="${UE_ROOT:-D:/Epic Games/UE_5.9}"; F=${FFMPEG:-D:/UnrealSetup/ffmpeg/ffmpeg-9.1-essentials_build/bin/ffmpeg.exe}
case $1 in tide) map=Tide; more=(-MenuTest=tidefilm);; trip) map=Coast; more=(-MenuTest=trip -TripLands=0 -TripFight=10);; stuff) map=Coast; more=(-MenuTest=trip -TripStuff -TripLands=0 -TripFight=6);; *) echo "tide, trip or stuff"; exit 64;; esac
G=$(cygpath -m "$(cd "$(dirname "$0")/../.." && pwd)"); U=$G/Saved/modes-films/$1; mkdir -p "$U/save"
{ printf '[ScalabilityGroups]\nsg.ResolutionQuality=100\n'; for q in ViewDistance AntiAliasing Shadow GlobalIllumination Reflection PostProcess Texture Effects Foliage Shading Landscape; do echo "sg.${q}Quality=3"; done; } > "$U/s.ini"
timeout -k 10 2400 "$E/Engine/Binaries/Win64/UnrealEditor-Cmd.exe" "$G/WipeoutBuggy.uproject" /Game/Maps/$map -game -unattended -nosplash -nosound -RenderOffscreen -windowed -ResX=1920 -ResY=1080 -benchmark -UseFixedTimeStep -FPS=30 "-ProfileDir=$U/save" "-TuneFile=$U/f1.json" "-GameUserSettingsINI=$U/s.ini" "-abslog=$U/log.txt" "-MenuTag=film-$1" "-MenuVideo=$U/$1.mp4" "-FFmpeg=$F" "${more[@]}" > /dev/null 2>&1; r=$?
grep -E 'MENU: (ALL GOOD|FAILED)|Fatal|Ensure cond' "$U/log.txt" | tail -n 5; [ -s "$U/$1.mp4" ] && echo "$U/$1.mp4, exit $r" || { echo "no film, exit $r"; exit 1; }
