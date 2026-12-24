<#
.SYNOPSIS
  Films the same flight over the towers twice, with two sets of console settings, and lays both next to each other: before on the left, after on the right.
.EXAMPLE
  .\Film-Look.ps1 -Before 'wb.TowerSkins 0' -After 'wb.TowerSkins 1'
.EXAMPLE
  .\Film-Look.ps1 -Scene merged_14 -Before 'wb.TowerShadowRate 0' -After 'wb.TowerShadowRate 30' -Name shadows-30
#>
param([Parameter(Mandatory)][string]$Before, [Parameter(Mandatory)][string]$After, [string]$Scene = 'towers_35', [string]$Map = 'Coast', [string]$Name = 'look', [int]$Seconds = 8, [int]$Wait = 40,
  [string]$FFmpeg = $(if ($env:FFMPEG) { $env:FFMPEG } else { 'ffmpeg' }), [string]$Engine = $env:UE_ROOT, [string]$ProfileDir = $env:WB_PROFILE_DIR)
$ErrorActionPreference = 'Stop'
. (Join-Path $PSScriptRoot 'Common.ps1')
$Engine = Find-Engine $Engine
$dir = Join-Path $Game "Saved\LookFilm\$Name"
$settings = @{ before = $Before; after = $After }
foreach ($side in 'before', 'after') {
  $to = Join-Path $dir $side
  if (Test-Path $to) { Remove-Item (Join-Path $to '*.png') -Force -ErrorAction SilentlyContinue }
  New-Item -ItemType Directory -Force $to | Out-Null
  $log = Join-Path $Game "Saved\Logs\look-$side.log"
  $a = @($Project, "/Game/Maps/$Map", '-game', '-RenderOffscreen', '-windowed', '-ForceRes', '-ResX=1920', '-ResY=1080', '-unattended', '-nosplash', '-nosound', '-benchmark', '-UseFixedTimeStep', '-FPS=60', '-Seed=1',
    "-SpeedTest=$Scene", '-SpeedTag=look', '-SpeedSeconds=180', "-LookFilm=$($to -replace '\\', '/')", "-LookSeconds=$Seconds", "-LookWait=$Wait", "-ExecCmds=sg.ResolutionQuality 100, r.ScreenPercentage 100, $($settings[$side])", "-abslog=$log")
  if ($ProfileDir) { $a += "-ProfileDir=$ProfileDir"; $a += "-TuneFile=$ProfileDir/no-tune.json" }
  Wait-Tool (Start-Tool "$Engine\Engine\Binaries\Win64\UnrealEditor-Cmd.exe" $a "look-$side")
  if (-not (Get-Content $log | Select-String 'LookFilm: done')) { throw "The flight didn't get to the end. See $log" }
}
$film = "$dir.mp4"
$codec = Get-FilmCodec $FFmpeg 12M 24M
& $FFmpeg -y -loglevel error -framerate 60 -i "$dir\before\%05d.png" -framerate 60 -i "$dir\after\%05d.png" -filter_complex '[0]scale=1280:-2[a];[1]scale=1280:-2[b];[a][b]hstack' @codec -movflags +faststart $film
if ($LASTEXITCODE) { throw "ffmpeg could not write $film" }
Write-Host "Before on the left, after on the right: $film"
