<#
.SYNOPSIS
  Rebuilds the race level, rivals and items from the private art repo. Needs Build.ps1 and Import-Art.ps1 to have run once.
.EXAMPLE
  .\Import-Race.ps1                      # everything
  .\Import-Race.ps1 -Only track,map      # just the track
  .\Import-Race.ps1 -Only map -NoExport  # place the level again without opening Blender
#>
param(
  [string[]]$Only = @('track', 'rivals', 'items', 'map'),
  [switch]$NoExport,
  [switch]$ExportOnly,
  [string]$Art = (Join-Path $PSScriptRoot '..\..\..\WipeoutBuggy-art'),
  [string]$Blender = 'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe',
  [string]$Engine = $env:UE_ROOT
)
$ErrorActionPreference = 'Stop'
. (Join-Path $PSScriptRoot 'Common.ps1')
. (Join-Path $PSScriptRoot 'Wait-Turn.ps1')
$Engine = Find-Engine $Engine
$Art = (Resolve-Path $Art).Path
$cache = Join-Path $Game 'ArtCache'
if (-not $NoExport) {
  $jobs = @()
  if ($Only -contains 'track') { $jobs += , @('race_track', 'race-coast\race-coast.blend') }
  if ($Only -contains 'rivals') { foreach ($f in 'dart', 'float', 'tug') { $jobs += , @('race_rivals', "rivals\$f.blend") } }
  if ($Only -contains 'items') { $jobs += , @('race_items', 'weapons-and-items\items.blend') }
  foreach ($kind in ($jobs | ForEach-Object { $_[0] } | Select-Object -Unique)) {
    $out = Join-Path $cache $kind
    if (Test-Path $out) { Remove-Item $out -Recurse -Force }
  }
  # One Blender at a time on this PC.
  foreach ($j in $jobs) {
    Wait-Turn -FreeGB 4 -Blender
    Write-Host "Exporting $($j[1])..."
    Wait-Tool (Start-Tool $Blender @('-b', '-noaudio', '-t', '4', (Join-Path $Art $j[1]), '--python-exit-code', '1', '-P', (Join-Path $PSScriptRoot 'export_race.py'), '--', $j[0], $cache) "export-$([IO.Path]::GetFileNameWithoutExtension($j[1]))")
  }
}
if ($ExportOnly) { return }
$env:WB_RACE = $Only -join ','
Wait-Turn -FreeGB 4
Write-Host "Building Unreal content ($env:WB_RACE)..."
$log = Join-Path $Game 'Saved\Logs\ImportRace.log'
$p = Start-Tool "$Engine\Engine\Binaries\Win64\UnrealEditor-Cmd.exe" @($Project, "-ExecutePythonScript=$(Join-Path $PSScriptRoot 'build_race.py')", '-unattended', '-nosplash', '-RenderOffscreen', '-nosound', "-abslog=$log") 'race-content'
$p.Process.WaitForExit()
$lines = Get-Content $log | Select-String 'WB:|LogPython: Error|Traceback|  File '
$lines | ForEach-Object { $_.Line }
if ($lines -match 'FAILED' -or -not ($lines -match 'WB: OK')) { throw "Content build failed. See $log" }
Write-Host 'Done.'
