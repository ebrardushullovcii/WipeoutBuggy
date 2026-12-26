<#
.SYNOPSIS
  Goes once through the whole game by itself, from the coast to the last map and through every race between, in the order in which things open. Never touches your saved game.
  In each map it starts the first wave, in each race it lets the rivals drive, and it says what's missing or locked. Takes about ten minutes, without a window.
.EXAMPLE
  .\Test-Tour.ps1
  .\Test-Tour.ps1 -Exe ..\Packaged\Windows\WipeoutBuggy.exe   # a packaged game, Shipping too
#>
param([string]$Exe, [string]$Engine = $env:UE_ROOT)
$ErrorActionPreference = 'Stop'
. (Join-Path $PSScriptRoot 'Common.ps1')
if (-not $Exe) { $Engine = Find-Engine $Engine }
$dir = Join-Path $Game 'Saved\MapTour'
if (Test-Path $dir) { Remove-Item $dir -Recurse -Force }
$log = Join-Path $Game 'Saved\Logs\tour.log'
if (Test-Path $log) { Remove-Item $log }
# The game writes this one itself, after every step. Shipping has no log, so it's what counts.
$file = "$log.json"
if (Test-Path $file) { Remove-Item $file }
$a = @('-unattended', '-nosplash', '-nosound', '-benchmark', '-UseFixedTimeStep', '-FPS=60', '-nullrhi', '-MapTour', "-TourResult=$file", "-ProfileDir=$dir", "-abslog=$log")
$job = if ($Exe) { Start-Tool $Exe $a 'tour' }
else { Start-Tool "$Engine\Engine\Binaries\Win64\UnrealEditor-Cmd.exe" (@($Project, '/Game/Maps/Coast', '-game') + $a) 'tour' }
$job.Process.WaitForExit()
$lines = @(if (Test-Path $log) { Get-Content $log | Select-String 'MapTour:' | ForEach-Object { $_.Line -replace '^.*?MapTour: ', '' } })
$lines | ForEach-Object { Write-Host $_ }
if (-not (Test-Path $file)) { throw "The game wrote no result ($file)." }
$result = Get-Content -Raw $file | ConvertFrom-Json
Write-Host "Ran $($result.maps.Count) of $($result.maps_in_all) maps: $($result.maps -join ', ')"
Write-Host "Ran $($result.races.Count) of $($result.races_in_all) races: $($result.races -join ', ')"
if (-not $lines) { $result.failed | ForEach-Object { Write-Host "WRONG $_" } } # with a log they are listed above
if (-not $result.finished) { throw "The tour didn't get to the end, the last stop was the $($result.last). See $file" }
if ($result.failed.Count -or $result.maps.Count -ne $result.maps_in_all -or $result.races.Count -ne $result.races_in_all) { throw 'Something is wrong, see above.' }
if ($job.Process.ExitCode) { throw "The tour got to the end, but the game ended with $($job.Process.ExitCode)." }
