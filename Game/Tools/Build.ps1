<#
.SYNOPSIS
  Compiles the game code. Add -Package to also make the playable build and the desktop shortcut.
  With -NoSwap the new build waits in PackagedNew and the desktop version stays as it is.
  -Swap only puts that waiting build behind the shortcut, after you have tried it.
  On a shared PC, packaging can be split into a step that only compiles and one that never does: -GameOnly, then -Package -SkipCompile.
#>
param([switch]$Package, [switch]$NoSwap, [switch]$Swap, [switch]$GameOnly, [switch]$SkipCompile, [int]$Jobs = 3, [string]$Engine = $env:UE_ROOT)
$ErrorActionPreference = 'Stop'
. (Join-Path $PSScriptRoot 'Common.ps1')
$Engine = Find-Engine $Engine
$batch = "$Engine\Engine\Build\BatchFiles"
# A few compile jobs at a time keep a 16 GB PC usable. Each one needs up to 1 GB.
# Without -UBADisableWaitOnMem, Unreal runs only one at a time as soon as the page file is 80% full, and here it nearly always is.
# Only one compiler can run at a time, across all checkouts. -WaitMutex waits for the other one, the compile inside RunUAT would just fail.
$targets = if ($SkipCompile -or ($Swap -and -not $Package)) { @() } elseif ($GameOnly) { @('WipeoutBuggy') } elseif ($Package) { @('WipeoutBuggyEditor', 'WipeoutBuggy') } else { @('WipeoutBuggyEditor') }
foreach ($target in $targets) {
  & "$batch\Build.bat" $target Win64 Development "-Project=$Project" -WaitMutex -NoUBA -DisableAdaptiveUnity "-MaxParallelActions=$Jobs" -UBADisableWaitOnMem
  if ($LASTEXITCODE) { throw "Compiling $target failed." }
}
$out = Join-Path $Game 'Packaged'
$new = Join-Path $Game 'PackagedNew'
if ($Package) {
  # Build next to the playable version, drive the new one for a few seconds, and only then swap them. There is always a working game.
  # The numbers travel with the game, and it only reads that copy. Start it with -DataDir=<folder> to try others.
  New-Item -ItemType Directory -Force (Join-Path $Game 'Content\Data') | Out-Null
  Copy-Item (Join-Path $Game '..\data\*.csv') (Join-Path $Game 'Content\Data') -Force
  Copy-Item (Join-Path $Game '..\data\ground-*.bin.gz') (Join-Path $Game 'Content\Data') -Force # where surfers can walk
  if (Test-Path $new) { Remove-Item $new -Recurse -Force }
  & "$batch\RunUAT.bat" BuildCookRun "-project=$Project" -noP4 -platform=Win64 -clientconfig=Development -skipbuild -nocompileeditor -cook -stage -pak -iostore -archive "-archivedirectory=$new" -unattended -utf8output
  if ($LASTEXITCODE) { throw 'Packaging failed.' }
  # Much is loaded by name, so nothing warns when a folder was left out of the package. Compare what is there with what got cooked.
  $listed = Get-Content (Join-Path $new 'Windows\Manifest_UFSFiles_Win64.txt') -Raw
  foreach ($folder in Get-ChildItem (Join-Path $Game 'Content\Art') -Directory | Where-Object Name -notin 'Parts', 'Map', 'Plants', 'Water', 'Birds') {
    if ((Get-ChildItem $folder.FullName -Recurse -Filter *.uasset | Select-Object -First 1) -and $listed -notmatch "Art/$($folder.Name)/") { throw "Content\Art\$($folder.Name) did not get into the package. Add it to DefaultGame.ini." }
  }
  $try = Start-Process (Join-Path $new 'Windows\WipeoutBuggy.exe') @('-RenderOffscreen', '-unattended', '-nosound', '-windowed', '-ResX=1280', '-ResY=720', '-DriveTest=garage+weave_keys+trick_backflip', "-DriveFile=$(Join-Path $Game 'Tests\drives.json')", '-DriveTag=package') -PassThru
  if (-not $try.WaitForExit(240000)) { $try.Kill(); throw 'The new version did not finish its test drive.' }
  if ($try.ExitCode) { throw "The new version stopped with code $($try.ExitCode)." }
  $drove = Get-ChildItem $new -Recurse -Filter package.json
  if (-not $drove -or (Get-Content $drove.FullName -Raw | ConvertFrom-Json).runs.Count -ne 3) { throw 'The new version did not drive its test.' }
  # And a piece of a round, with towers, crowd and screens.
  $try = Start-Process (Join-Path $new 'Windows\WipeoutBuggy.exe') @('-RenderOffscreen', '-unattended', '-nosound', '-windowed', '-ResX=1280', '-ResY=720', '-RoundTest=mixed', '-RoundTag=package', '-FromWave=4', '-Xp=900', '-RoundSeconds=45') -PassThru
  if (-not $try.WaitForExit(240000)) { $try.Kill(); throw 'The new version did not finish its test round.' }
  if ($try.ExitCode) { throw "The new version stopped with code $($try.ExitCode) in its test round." }
  if (-not (Get-ChildItem $new -Recurse -Directory -Filter RoundTests)) { throw 'The new version did not play its test round.' }
  if ($NoSwap) { Write-Host "Ready beside the current version: $new\Windows\WipeoutBuggy.exe"; return }
}
if ($Package -or $Swap) {
  if (-not (Test-Path (Join-Path $new 'Windows\WipeoutBuggy.exe'))) { throw 'There is no new version waiting in PackagedNew.' }
  if (Get-Process WipeoutBuggy* -ErrorAction SilentlyContinue) { throw "The game is open, so the old version stays. The new one is ready in $new." }
  $old = Join-Path $Game 'PackagedOld'
  if (Test-Path $old) { Remove-Item $old -Recurse -Force }
  if (Test-Path $out) { Rename-Item $out 'PackagedOld' }
  Rename-Item $new 'Packaged'
  $exe = Join-Path $out 'Windows\WipeoutBuggy.exe'
  $link = (New-Object -ComObject WScript.Shell).CreateShortcut((Join-Path ([Environment]::GetFolderPath('Desktop')) 'Wipeout Buggy.lnk'))
  $link.TargetPath = $exe
  $link.WorkingDirectory = Split-Path $exe
  $link.Arguments = ''
  $link.Save()
  Write-Host "Ready: $exe"
}
