<#
.SYNOPSIS
  Goes once through the whole game by itself, from the coast to the last map and through every race between, in the order in which things open. Never touches your saved game.
  In each map it starts the first wave, in each race it lets the rivals drive, and it says what's missing or locked. Takes about ten minutes, without a window.
.EXAMPLE
  .\Test-Tour.ps1
#>
param([string]$Engine = $env:UE_ROOT)
$ErrorActionPreference = 'Stop'
. (Join-Path $PSScriptRoot 'Common.ps1')
$Engine = Find-Engine $Engine
$dir = Join-Path $Game 'Saved\MapTour'
if (Test-Path $dir) { Remove-Item $dir -Recurse -Force }
$log = Join-Path $Game 'Saved\Logs\tour.log'
if (Test-Path $log) { Remove-Item $log }
$a = @($Project, '/Game/Maps/Coast', '-game', '-unattended', '-nosplash', '-nosound', '-benchmark', '-UseFixedTimeStep', '-FPS=60', '-nullrhi', '-MapTour', "-ProfileDir=$dir", "-abslog=$log")
$job = Start-Tool "$Engine\Engine\Binaries\Win64\UnrealEditor-Cmd.exe" $a 'tour'
$job.Process.WaitForExit()
$lines = @(if (Test-Path $log) { Get-Content $log | Select-String 'MapTour:' | ForEach-Object { $_.Line -replace '^.*?MapTour: ', '' } })
$lines | ForEach-Object { Write-Host $_ }
if (-not ($lines -match '^finished')) { throw "The tour didn't get to the end. See $log" }
if ($lines -match '^WRONG') { throw 'Something is wrong, see above.' }
