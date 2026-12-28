<#
.SYNOPSIS
  Races by itself and prints what happened: places, times, overtakes, falls, stuck racers and how often the player wins.
.EXAMPLE
  .\Test-Race.ps1 -Races 6                    # six races with a simulated average player, no window
  .\Test-Race.ps1 -Races 4 -Player none       # only the rivals
  .\Test-Race.ps1 -Set 'LevelPace:1.02'       # try a rule without changing the file
  .\Test-Race.ps1 -Player steady -Rivals 0 -Car 1.27  # one car alone, to test the road at 95 km/h
  .\Test-Race.ps1 -Garage Buggy:new           # the player in a brand new buggy, with its grip, steering and health. Or :full
  .\Test-Race.ps1 -FullBoost -Stand 40-60    # a player with endless boost, who stands still for 20 seconds
  .\Test-Race.ps1 -Races 1 -Video D:\race.mp4 -Film 0-60
  .\Test-Race.ps1 -Track PipeDream -Races 1 -ShotsAt 795+905  # pictures at these metres along the road, and of every falling bridge. -Size 1280x720 for a small screen
  .\Test-Race.ps1 -Races 1 -Shots 30+60 -Behind 29-31        # looks behind between these seconds
  .\Test-Race.ps1 -Races 1 -Shots 30 -Views 8.4:4.7+10.4:5.8  # each picture from several camera distances and heights in metres, and one looking behind
#>
param([int]$Races = 4, [ValidateSet('average', 'careful', 'good', 'steady', 'none')][string]$Player = 'average', [int]$Seed = 1, [string]$Tag = 'last', [string]$Set, [double]$Car = 1,
  [string]$Video, [string]$Film, [string]$Shots, [string]$ShotsAt, [string]$Size = '1920x1080', [string]$FFmpeg = $(if ($env:FFMPEG) { $env:FFMPEG } else { 'ffmpeg' }), [string]$Engine = $env:UE_ROOT,
  [string]$Track = 'SaltRush', [switch]$NoBrakes, [int]$From, [int]$Rivals = 7, [switch]$FullBoost, [string]$Stand, [string]$Behind, [string]$Views, [string]$Garage, [string]$Art = $(if ($env:WB_ART) { $env:WB_ART } else { Join-Path $PSScriptRoot '..\..\art' }))
$ErrorActionPreference = 'Stop'
. (Join-Path $PSScriptRoot 'Common.ps1')
$Engine = Find-Engine $Engine
$a = @($Project, "/Game/Maps/$Track", '-game', '-unattended', '-nosplash', '-nosound', '-benchmark', '-UseFixedTimeStep', '-FPS=60', "-RaceTest=$Races", "-RacePlayer=$Player", "-RaceSeed=$Seed", "-RaceTag=$Tag")
if ($Set) { $a += "-RaceSet=$Set" }
if ($From) { $a += "-RaceFrom=$From" }
if ($NoBrakes) { $a += '-RaceNoBrakes' }
if ($Rivals -ne 7) { $a += "-RaceRivals=$Rivals" }
if ($FullBoost) { $a += '-RaceFullBoost' }
if ($Garage) { $a += "-RaceGarage=$Garage" }
if ($Stand) { $a += "-RaceStand=$Stand" }
if ($Behind) { $a += "-RaceBehind=$Behind" }
if ($Views) { $a += "-RaceViews=$Views" }
if ($Car -ne 1) { $a += "-RaceCar=$Car" }
if ($Video -or $Shots -or $ShotsAt) { $a += '-RenderOffscreen', '-windowed', "-ResX=$($Size.Split('x')[0])", "-ResY=$($Size.Split('x')[1])" } else { $a += '-nullrhi' }
if ($Shots) { $a += "-RaceShots=$Shots" }
if ($ShotsAt) { $a += "-RaceShotsAt=$ShotsAt" }
if ($Video) { $raw = [IO.Path]::ChangeExtension($Video, 'raw.mp4'); $a += "-RaceVideo=$raw", "-FFmpeg=$FFmpeg"; if ($Film) { $a += "-RaceFilm=$Film" } }
if ($Tag.IndexOfAny([IO.Path]::GetInvalidFileNameChars()) -ge 0) { throw 'Tag must be a file name.' }
$result = Join-Path $Game "Saved\RaceTests\$Tag.json"
$air = Join-Path $Game "Saved\RaceTests\${Tag}_air.csv"
foreach ($stale in $result, $air) {
  if (Test-Path -LiteralPath $stale -PathType Leaf) { Remove-Item -LiteralPath $stale -Force }
}
$job = Start-Tool "$Engine\Engine\Binaries\Win64\UnrealEditor-Cmd.exe" $a "race-$Tag"
Wait-Tool $job
if (-not (Test-Path -LiteralPath $result -PathType Leaf)) { throw "Missing result $result. See $($job.Log)" }
python -X utf8 (Join-Path $PSScriptRoot 'race_report.py') $Tag "--track=$Track"
if ($LASTEXITCODE) { throw "race_report.py failed ($LASTEXITCODE)." }
if ($Video) {
  $mix = [IO.Path]::ChangeExtension($raw, 'mix.wav')
  python -X utf8 (Join-Path $PSScriptRoot 'race_mix.py') ([IO.Path]::ChangeExtension($raw, 'csv')) ([IO.Path]::ChangeExtension($raw, 'wav')) $mix (Join-Path $Art 'sound')
  if ($LASTEXITCODE) { throw "race_mix.py failed ($LASTEXITCODE)." }
  $codec = Get-FilmCodec $FFmpeg 8M 16M
  & $FFmpeg -y -loglevel error -i $raw -i $mix @codec -af loudnorm=I=-18 -ar 48000 -c:a aac -b:a 160k -movflags +faststart -shortest $Video
  if ($LASTEXITCODE) { throw 'Could not finish the video.' }
  Remove-Item $raw, $mix, ([IO.Path]::ChangeExtension($raw, 'wav')), ([IO.Path]::ChangeExtension($raw, 'csv'))
  Write-Host "Video: $Video"
}
