<#
.SYNOPSIS
  Road Trip on this computer: how fast it is on the graphics card, or one whole trip with real keys and a picture of every stop.
  Builds the trip's own level (Content\Maps\Blank) first if it isn't there or its recipes changed. That needs the art of all maps to be imported already.
.EXAMPLE
  .\Test-Trip.ps1                       # the speed: two minutes with 600 people around the car, at 1920 x 1080
  .\Test-Trip.ps1 -Crowd 0 -Seconds 300 # an ordinary trip with a car that nobody repairs
  .\Test-Trip.ps1 -Walk                 # title, garage, all eight lands, cards, a boss, the end, back to the title. Pictures land in Saved\MenuTests
  .\Test-Trip.ps1 -Walk -Video D:\trip.mp4
  .\Test-Trip.ps1 -NewLevel             # builds the level again
#>
param([int]$Seconds = 120, [int]$Crowd = 600, [int]$Seed = 7, [int]$Width = 1920, [int]$Height = 1080, [switch]$Walk, [switch]$NewLevel, [string]$Video, [string]$FFmpeg = $(if ($env:FFMPEG) { $env:FFMPEG } else { 'ffmpeg' }), [string]$Engine = $env:UE_ROOT)
$ErrorActionPreference = 'Stop'
. (Join-Path $PSScriptRoot 'Common.ps1')
$Engine = Find-Engine $Engine
$exe = "$Engine\Engine\Binaries\Win64\UnrealEditor-Cmd.exe"
$level = Join-Path $Game 'Content\Maps\Blank.umap'
# Its ground, water and sky are made together with the level, so it's built again when one of their recipes is newer.
$recipes = @('build_blank.py', 'build_trip.py') + @('trip', 'desert', 'moon', 'ski', 'deck' | ForEach-Object { "shaders\${_}_ground.hlsl" }) + @('shaders\trip_park.hlsl', 'shaders\trip_city.hlsl', 'shaders\trip_nap.hlsl')
$newest = ($recipes | ForEach-Object { (Get-Item (Join-Path $PSScriptRoot $_)).LastWriteTime } | Measure-Object -Maximum).Maximum
if ($NewLevel -or -not (Test-Path $level) -or -not (Test-Path (Join-Path $Game 'Content\Art\Materials\M_TripGround.uasset')) -or (Get-Item $level).LastWriteTime -lt $newest) {
  Write-Host 'Building the level...'
  $log = Join-Path $Game 'Saved\Logs\BuildBlank.log'
  Wait-Tool (Start-Tool $exe @($Project, "-ExecutePythonScript=$(Join-Path $PSScriptRoot 'build_blank.py')", '-ini:Engine:[/Script/EngineSettings.GameMapsSettings]:EditorStartupMap=/Engine/Maps/Entry', '-unattended', '-nosplash', '-RenderOffscreen', '-nosound', "-abslog=$log") 'build-blank')
  if (-not (Test-Path $level) -or (Select-String -Path $log -Pattern 'LogPython: Error' -Quiet)) { throw "The level wasn't built. See $log" }
}
$a = @($Project, $(if ($Walk) { '/Game/Maps/Coast' } else { '/Game/Maps/Blank' }), '-game', '-unattended', '-nosplash', '-nosound', '-RenderOffscreen', '-windowed', "-ResX=$Width", "-ResY=$Height", "-TripSeed=$Seed")
if ($Walk) {
  $result = Join-Path $Game 'Saved\MenuTests\trip.json'
  $a += '-MenuTest=trip', '-MenuTag=trip', "-MenuResult=$result", '-benchmark', '-UseFixedTimeStep', '-FPS=30'
  if ($Video) { $a += "-MenuVideo=$Video", "-FFmpeg=$FFmpeg" }
} else {
  $result = Join-Path $Game 'Saved\TripTests\drive.json'
  $a += "-TripTest=$Seconds", "-TripCrowd=$Crowd", '-ExecCmds=r.VSync 0,t.MaxFPS 0'
}
New-Item -ItemType Directory -Force (Split-Path $result) | Out-Null
if (Test-Path $result) { Remove-Item $result }
Wait-Tool (Start-Tool $exe $a 'trip')
if (-not (Test-Path $result)) { throw "No result. See Saved\Logs." }
Get-Content $result
