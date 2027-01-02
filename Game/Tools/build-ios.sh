#!/bin/zsh
# Builds the iPhone version on a Mac. Needs Xcode, Unreal's iOS part and Config/UserEngine.ini (team, bundle ID, upload key; Git ignores it).
#   Tools/build-ios.sh compile           only the program
#   Tools/build-ios.sh pack Coast        cook and package with one map (several: Coast+Dam). Without a name: the whole game
#   Tools/build-ios.sh repack Coast      packages again with what was cooked before, after a change to the program only
#   Tools/build-ios.sh upload            sends the newest archive to TestFlight
# IOS_FULLCOOK=1 cooks everything anew, needed after a change to PhoneMeshes.cpp. Compile the Mac editor first, because that code runs in the cook.
# IOS_CONFIG=Shipping makes the version for players. The other one can crash at the start: Unreal's profiler reads a list that iOS is still changing.
setopt err_exit pipe_fail
game=${0:A:h:h}; found=(/Users/*/"Epic Games/UE_5.9"(N)); ue=${UE_ROOT:-$found[1]}; config=${IOS_CONFIG:-Development}
out=${IOS_OUT:-$HOME/Library/Caches/wipeout-ios}; mkdir -p $out/logs
case $1 in
compile)
  "$ue/Engine/Build/BatchFiles/Mac/Build.sh" WipeoutBuggy IOS $config -Project="$game/WipeoutBuggy.uproject" -WaitMutex ;;
pack|repack)
  cp $game/../data/*.csv $game/../data/*.bin.gz $game/Content/Data/
  python3 $game/Tools/ios_parts.py
  cook=(-cook -iterativecooking); [[ $1 == repack ]] && cook=(-skipcook)
  [[ -n $IOS_FULLCOOK ]] && cook=(-cook -AdditionalCookerOptions=-fullcook)
  maps=(); [[ -n $2 ]] && maps=(-map=$2)
  "$ue/Engine/Build/BatchFiles/RunUAT.sh" BuildCookRun -project="$game/WipeoutBuggy.uproject" -noP4 -platform=IOS -clientconfig=$config \
    -skipbuild -nocompileeditor $cook -stage -pak -iostore -package -distribution -nodebuginfo -unattended -utf8output -manifests $maps ;;
upload)
  read_ini() { sed -n "s/^$1=//p" $game/Config/UserEngine.ini | head -1; }
  archive=$(command ls -td $HOME/Library/Developer/Xcode/Archives/*/WipeoutBuggy*.xcarchive | head -1); print "Archive: $archive"
  plist=$out/export.plist
  cat > $plist <<P
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict>
<key>method</key><string>app-store-connect</string>
<key>destination</key><string>upload</string>
<key>signingStyle</key><string>automatic</string>
<key>teamID</key><string>$(read_ini CodeSigningTeam)</string>
<key>testFlightInternalTestingOnly</key><true/>
<key>manageAppVersionAndBuildNumber</key><true/>
<key>uploadSymbols</key><false/>
</dict></plist>
P
  # As long as the line testFlightInternalTestingOnly stands above, Apple never lets this upload into the shop. Without it the songs are checked first.
  grep -q "testFlightInternalTestingOnly</key><true/>" $plist || python3 $game/Tools/check_songs.py $archive
  # Signs with the Apple account in Xcode: an App Manager key may not make App Store signatures.
  xcodebuild -exportArchive -archivePath "$archive" -exportOptionsPlist $plist -exportPath $out/export -allowProvisioningUpdates ;;
*) print "compile, pack [maps], repack [maps] or upload"; exit 2 ;;
esac
