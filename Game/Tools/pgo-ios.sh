#!/bin/zsh
# Profile-Guided Optimization (PGO) helper for iOS builds on a Mac using the installed UE 5.9 engine.
#
# What this optimizes on an installed engine:
#   - Compiles and links the WipeoutBuggy game C++ module with LLVM PGO (-fprofile-generate / -fprofile-use).
#   - Precompiled Engine static libraries (Core, Engine, Renderer, Chaos) are NOT recompiled by an installed
#     engine, so PGO covers our own hot game code (Crowd, TowerActor, Arsenal, BuggyPawn, RaceDirector, HUD)
#     — typically ~3-6% CPU reduction rather than the full 6-10% of a source-built engine.
#   - PhonePgo.cpp writes .profraw files into Documents/WipeoutBuggy/Saved/PGO/ on app background/exit
#     (because the installed engine's precompiled Core has ENABLE_PGO_PROFILE=0).
#   - NEVER use ThinLTO here (1-2 hour link times on iOS).
#
# Usage:
#   Game/Tools/pgo-ios.sh profile [Coast]            1. Build & package instrumented Shipping IPA (-PGOProfile)
#   Game/Tools/pgo-ios.sh pull <udid> <bundle-id>    2. Copy .profraw files off iPhone & merge to .profdata
#   Game/Tools/pgo-ios.sh merge <profraw-dir>        2b. Or merge .profraw files already copied to a local folder
#   Game/Tools/pgo-ios.sh optimize [Coast]           3. Build & package PGO-optimized Shipping IPA (-PGOOptimize)
#
# Optional env:
#   IOS_CONFIG=Shipping (default; Development also works for profiling)
#   UE_ROOT=...         (auto-detected from /Users/*/Epic Games/UE_5.9)
setopt err_exit pipe_fail

game=${0:A:h:h}
found=(/Users/*/"Epic Games/UE_5.9"(N))
ue=${UE_ROOT:-$found[1]}
config=${IOS_CONFIG:-Shipping}
pgo_dir="$game/Platforms/IOS/Build/PGO"
profdata="$pgo_dir/WipeoutBuggy-IOS.profdata"
raw_dir="${PGO_RAW_DIR:-$HOME/Library/Caches/wipeout-ios/pgo-raw}"

die() { print -u2 "pgo-ios.sh: $*"; exit 1; }

require_ue() {
  [[ -n $ue && -x "$ue/Engine/Build/BatchFiles/Mac/Build.sh" ]] || die "UE_5.9 not found (set UE_ROOT)"
}

build_and_repack() {
  local pgo_flag=$1
  local map_arg=$2
  require_ue
  print "==> Building WipeoutBuggy IOS $config $pgo_flag"
  "$ue/Engine/Build/BatchFiles/Mac/Build.sh" WipeoutBuggy IOS $config \
    -Project="$game/WipeoutBuggy.uproject" -WaitMutex "$pgo_flag"
  print "==> Repackaging IOS $config (reusing cooked data)"
  cp $game/../data/*.csv $game/../data/*.bin.gz $game/Content/Data/
  python3 $game/Tools/phone_licenses.py --engine "$ue" # the texts under Credits
  python3 "$game/Tools/ios_parts.py"
  local maps=()
  [[ -n $map_arg ]] && maps=(-map="$map_arg")
  "$ue/Engine/Build/BatchFiles/RunUAT.sh" BuildCookRun \
    -project="$game/WipeoutBuggy.uproject" -noP4 -platform=IOS -clientconfig=$config \
    -skipbuild -nocompileeditor -skipcook -stage -pak -iostore -package -distribution \
    -nodebuginfo -unattended -utf8output -manifests $maps
}

merge_raws() {
  local src_dir=$1
  [[ -d $src_dir ]] || die "profraw folder not found: $src_dir"
  local raws=("$src_dir"/**/*.profraw(N))
  (( ${#raws} > 0 )) || die "no .profraw files found under $src_dir"
  mkdir -p "$pgo_dir"
  print "==> Merging ${#raws} .profraw file(s) into $profdata"
  xcrun llvm-profdata merge -sparse -output="$profdata" "${raws[@]}"
  print "==> Merged profile summary:"
  xcrun llvm-profdata show --topn=15 "$profdata" | head -40 || true
  print "==> Ready! Now run: Game/Tools/pgo-ios.sh optimize"
}

case ${1:-} in
profile)
  build_and_repack -PGOProfile "${2:-}"
  print ""
  print "Next steps:"
  print "  1. Install and run this instrumented build on the iPhone."
  print "  2. Play 1-2 representative late waves (e.g. wave 20-27 with ~30 towers) and a race, then swipe app to background."
  print "  3. Pull & merge profiles: Game/Tools/pgo-ios.sh pull <device-udid> <bundle-id>"
  ;;
pull)
  local udid=${2:-}
  local bundle=${3:-}
  [[ -n $udid && -n $bundle ]] || die "usage: pgo-ios.sh pull <device-udid> <bundle-id>"
  rm -rf "$raw_dir" && mkdir -p "$raw_dir"
  print "==> Pulling Saved/PGO from device $udid ($bundle)"
  xcrun devicectl device copy from \
    --device "$udid" \
    --domain-type appDataContainer \
    --domain-identifier "$bundle" \
    --source "Documents/WipeoutBuggy/Saved/PGO" \
    --destination "$raw_dir"
  merge_raws "$raw_dir"
  ;;
merge)
  merge_raws "${2:-$raw_dir}"
  ;;
optimize)
  [[ -f $profdata ]] || die "missing $profdata — run 'profile' and 'pull'/'merge' first"
  build_and_repack -PGOOptimize "${2:-}"
  print "==> PGO-optimized IPA built using $profdata"
  ;;
*)
  print "Usage: Game/Tools/pgo-ios.sh {profile [maps] | pull <udid> <bundle-id> | merge <dir> | optimize [maps]}"
  exit 2
  ;;
esac
