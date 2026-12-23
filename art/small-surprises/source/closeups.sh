#!/bin/sh
# All close-ups. sh closeups.sh [pixels] [samples] [picture ...]   ->   ../work/close-*.png
cd "$(dirname "$0")"; PX=${1:-2000}; SPP=${2:-40}; shift 2; WANT=" ${*:-horn lunch burps nest dive derby numbers inspection hats} "
want() { case "$WANT" in *" $1 "*) return 0;; esac; return 1; }
T=../wildlife/Tumbleweed; B=../wildlife/Beaver; Q="px=$PX spp=$SPP"
want horn && python3 look.py lunch-break close-horn LunchHorn:Horn_Idle:1@0,0,0 LunchHorn:Horn_Blow:13@3.6,0,0 LunchHorn:Horn_Blow:19@7.2,0,0 side=28 up=3 asp=1.35 $Q
want lunch && python3 people.py lunch-break close-lunch kip:Lunch_Sit:14@0,0,8 june:Lunch_Chew:12:SandwichBite@1.9,.1,5 bo:Lunch_Chew:40:SandwichBite@3.8,0,-12 coco:Lunch_ChewFast:8:SandwichBite@5.7,.1,-8 finn:Lunch_GetUp:20@7.6,0,-14 side=12 up=8 asp=2.6 $Q
want burps && python3 look.py plughole-burps close-burps Piano@0,0,2.6 Fridge@3.3,0,2.8 TelephoneBox@6.0,0,3.3 LeftBoot@9.0,0,3.0 Bathtub@.4,-4.6,.9,25 Sofa@4.0,-4.6,.9 FishingRod@7.0,-4.8,1.6,60 WeedyChest@10.2,-4.4,1.0,-20 side=8 up=12 asp=1.7 $Q
want nest && python3 look.py gull-heist close-nest Nest:Nest_Sway:1 side=20 up=20 asp=1.9 $Q
want dive && python3 people.py mirage/mirage-dive close-dive kip:Mirage_Dive:8@0,0,0 coco:Mirage_Dive:14@2.2,0,0 finn:Mirage_Dive:19@4.4,0,0 luna:Mirage_Stuck:6@6.6,0,0 DiveHeap@6.6,0,0 bo:Mirage_Stuck:14@8.8,0,30 DiveHeap@8.8,0,70 june:Mirage_Out:17@11,0,0 kip:Mirage_Out:29@13.2,0,0 side=22 up=7 asp=3.2 $Q
want derby && python3 look.py tumbleweed-derby close-derby $(for q in "RollLoop:1@0" "RollLoop:8@3.2" "Golden_Burst:15@6.8" "Golden_Burst:23@10.8" "Golden_Burst:49@14.6"; do for n in GoldenTumbleweed ChestInside; do echo "$n:${q%@*}@${q#*@},0,1.2,20"; done; done) side=0 up=8 asp=3 $Q
want numbers && python3 look.py tumbleweed-derby,$T close-numbers $(i=0; for n in 07 03 11 05; do echo "StartNumber_$n:RollLoop:$((1+i*7))@$((i*3)),0,1.2,75 Tumbleweed:RollLoop:$((i*7))@$((i*3)),0,1.2,75"; i=$((i+1)); done) side=0 up=6 asp=3 $Q
want inspection && python3 look.py safety-inspection/beaver-inspector,$B close-inspection $(i=0; for f in Whistle:1 Whistle:12 Whistle:29 Point:20 Point:57; do for n in Beaver Checklist Whistle; do echo "$n:Beaver_$f@$i,0,0"; done; i=$(python3 -c "print($i+1.8)"); done) asp=3 side=12 up=7 $Q
want hats && MAP=dam python3 people.py safety-inspection close-hats InspectionSign@-1,1.4,8 kip:Idle:1:HardHat@1.6,0,8 coco:Idle:9:HardHat@3.3,0,4 finn:Idle:20:HardHat@5,0,0 luna:Idle:30:HardHat@6.7,0,-4 bo:Idle:40:HardHat@8.4,0,-8 june:Idle:15:HardHat@10.1,0,-12 HatCrate@12.3,0,-10 side=10 up=7 asp=2.7 $Q
exit 0
