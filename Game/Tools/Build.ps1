<#
.SYNOPSIS
  Compiles the game code. Add -Package to also make the playable build and the desktop shortcut.
#>
param([switch]$Package, [string]$Engine = $env:UE_ROOT)
$ErrorActionPreference = 'Stop'
. (Join-Path $PSScriptRoot 'Common.ps1')
$Engine = Find-Engine $Engine
$batch = "$Engine\Engine\Build\BatchFiles"
# Four compile jobs at a time keeps a 16 GB PC usable.
& "$batch\Build.bat" WipeoutBuggyEditor Win64 Development "-Project=$Project" -WaitMutex -NoUBA -DisableAdaptiveUnity -MaxParallelActions=4
if ($LASTEXITCODE) { throw 'Compile failed.' }
if ($Package) {
  $out = Join-Path $Game 'Packaged'
  & "$batch\RunUAT.bat" BuildCookRun "-project=$Project" -noP4 -platform=Win64 -clientconfig=Development -build -cook -stage -pak -iostore -archive "-archivedirectory=$out" -unattended -utf8output "-ubtargs=-NoUBA -DisableAdaptiveUnity -MaxParallelActions=4"
  if ($LASTEXITCODE) { throw 'Packaging failed.' }
  $exe = Join-Path $out 'Windows\WipeoutBuggy.exe'
  $link = (New-Object -ComObject WScript.Shell).CreateShortcut((Join-Path ([Environment]::GetFolderPath('Desktop')) 'Wipeout Buggy.lnk'))
  $link.TargetPath = $exe
  $link.WorkingDirectory = Split-Path $exe
  $link.Save()
  Write-Host "Ready: $exe"
}
