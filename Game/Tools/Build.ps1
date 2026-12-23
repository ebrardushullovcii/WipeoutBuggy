<#
.SYNOPSIS
  Compiles the game code. Add -Package to also make the playable build and the desktop shortcut.
  With -NoSwap the new build waits in PackagedNew and the desktop version stays as it is.
#>
param([switch]$Package, [switch]$NoSwap, [int]$Jobs = 3, [string]$Engine = $env:UE_ROOT)
$ErrorActionPreference = 'Stop'
. (Join-Path $PSScriptRoot 'Common.ps1')
$Engine = Find-Engine $Engine
$batch = "$Engine\Engine\Build\BatchFiles"
# A few compile jobs at a time keep a 16 GB PC usable.
& "$batch\Build.bat" WipeoutBuggyEditor Win64 Development "-Project=$Project" -WaitMutex -NoUBA -DisableAdaptiveUnity "-MaxParallelActions=$Jobs"
if ($LASTEXITCODE) { throw 'Compile failed.' }
if ($Package) {
  # Build next to the playable version, drive the new one for a few seconds, and only then swap them. There is always a working game.
  $out = Join-Path $Game 'Packaged'
  $new = Join-Path $Game 'PackagedNew'
  # The numbers travel with the game. On this PC it still reads the data folder itself, so an edited CSV counts right away.
  New-Item -ItemType Directory -Force (Join-Path $Game 'Content\Data') | Out-Null
  Copy-Item (Join-Path $Game '..\data\*.csv') (Join-Path $Game 'Content\Data') -Force
  if (Test-Path $new) { Remove-Item $new -Recurse -Force }
  & "$batch\RunUAT.bat" BuildCookRun "-project=$Project" -noP4 -platform=Win64 -clientconfig=Development -build -cook -stage -pak -iostore -archive "-archivedirectory=$new" -unattended -utf8output "-ubtargs=-NoUBA -DisableAdaptiveUnity -MaxParallelActions=$Jobs"
  if ($LASTEXITCODE) { throw 'Packaging failed.' }
  $try = Start-Process (Join-Path $new 'Windows\WipeoutBuggy.exe') @('-RenderOffscreen', '-unattended', '-nosound', '-windowed', '-ResX=1280', '-ResY=720', '-DriveTest=garage+weave_keys+trick_backflip', "-DriveFile=$(Join-Path $Game 'Tests\drives.json')", '-DriveTag=package') -PassThru
  if (-not $try.WaitForExit(240000)) { $try.Kill(); throw 'The new version did not finish its test drive.' }
  if ($try.ExitCode) { throw "The new version stopped with code $($try.ExitCode)." }
  $drove = Get-ChildItem $new -Recurse -Filter package.json
  if (-not $drove -or (Get-Content $drove.FullName -Raw | ConvertFrom-Json).runs.Count -ne 3) { throw 'The new version did not drive its test.' }
  # And a piece of a round, with towers, crowd and screens.
  $try = Start-Process (Join-Path $new 'Windows\WipeoutBuggy.exe') @('-RenderOffscreen', '-unattended', '-nosound', '-windowed', '-ResX=1280', '-ResY=720', '-RoundTest=mixed', '-RoundTag=package', '-FromWave=4', '-Xp=900', '-Seconds=45') -PassThru
  if (-not $try.WaitForExit(240000)) { $try.Kill(); throw 'The new version did not finish its test round.' }
  if ($try.ExitCode) { throw "The new version stopped with code $($try.ExitCode) in its test round." }
  if (-not (Get-ChildItem $new -Recurse -Directory -Filter RoundTests)) { throw 'The new version did not play its test round.' }
  if ($NoSwap) { Write-Host "Ready beside the current version: $new\Windows\WipeoutBuggy.exe"; return }
  if (Get-Process WipeoutBuggy* -ErrorAction SilentlyContinue) { throw "The game is open, so the old version stays. The new one is ready in $new." }
  $old = Join-Path $Game 'PackagedOld'
  if (Test-Path $old) { Remove-Item $old -Recurse -Force }
  if (Test-Path $out) { Rename-Item $out 'PackagedOld' }
  Rename-Item $new 'Packaged'
  $exe = Join-Path $out 'Windows\WipeoutBuggy.exe'
  $link = (New-Object -ComObject WScript.Shell).CreateShortcut((Join-Path ([Environment]::GetFolderPath('Desktop')) 'Wipeout Buggy.lnk'))
  $link.TargetPath = $exe
  $link.WorkingDirectory = Split-Path $exe
  $link.Save()
  Write-Host "Ready: $exe"
}
