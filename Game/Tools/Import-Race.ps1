<#
.SYNOPSIS
  Rebuilds the race level, rivals and items from the art folder. Needs Build.ps1 and Import-Art.ps1 to have run once.
.EXAMPLE
  .\Import-Race.ps1                      # everything
  .\Import-Race.ps1 -Only track,map      # just the track
  .\Import-Race.ps1 -Only track,map -Track SaltRush  # a certain track from data\race_tracks.csv. What it needs beyond the coast's is in races\<Track>.json
  .\Import-Race.ps1 -Only map -NoExport  # place the level again without opening Blender
  .\Import-Race.ps1 -Only track,map -Track SaltRush -Long 4140  # the longer version for faster races
#>
param(
  [string[]]$Only = @('track', 'rivals', 'items', 'screens', 'map'),
  [string]$Track = 'SaltRush',
  [int]$Long = 0,  # metres: makes the longer version of the track instead, as a level of its own called <Track>Long. See stretch_race.py
  [switch]$NoExport,
  [switch]$ExportOnly,
  [string]$Art = (Join-Path $PSScriptRoot '..\..\art'),
  [string]$Blender = 'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe',
  [string]$Engine = $env:UE_ROOT
)
$ErrorActionPreference = 'Stop'
. (Join-Path $PSScriptRoot 'Common.ps1')
$Engine = Find-Engine $Engine
$Art = (Resolve-Path $Art).Path
$cache = Join-Path $Game 'ArtCache'
if (-not $NoExport) {
  $jobs = @()
  if ($Only -contains 'track') {
    $row = Import-Csv (Join-Path $Game '..\data\race_tracks.csv') | Where-Object Name -eq $Track
    if (-not $row) { throw "No track $Track in data\race_tracks.csv" }
    $jobs += , @("race_$Track", $row.Art)
  }
  if ($Only -contains 'rivals') { foreach ($f in 'dart', 'float', 'tug') { $jobs += , @('race_rivals', "rivals\$f.blend") } }
  if ($Only -contains 'items') { $jobs += , @('race_items', 'weapons-and-items\items.blend') }
  foreach ($kind in ($jobs | ForEach-Object { $_[0] } | Select-Object -Unique)) {
    $out = Join-Path $cache $kind
    if (Test-Path $out) { Remove-Item $out -Recurse -Force }
  }
  foreach ($j in $jobs) {
    Write-Host "Exporting $($j[1])..."
    Wait-Tool (Start-Tool $Blender @('-b', '-noaudio', '-t', '4', (Join-Path $Art $j[1]), '--python-exit-code', '1', '-P', (Join-Path $PSScriptRoot 'export_race.py'), '--', $j[0], $cache) "export-$([IO.Path]::GetFileNameWithoutExtension($j[1]))")
  }
  # A race can bring its own plants, from the folders of the maps it runs through.
  $own = Join-Path $PSScriptRoot "races\$Track.json"
  if ($Only -contains 'track' -and (Test-Path $own)) {
    $from = (Get-Content $own -Raw -Encoding UTF8 | ConvertFrom-Json).plants_from
    if ($from) {
      $out = Join-Path $cache "plants-$Track"
      if (Test-Path $out) { Remove-Item $out -Recurse -Force }
      Write-Host 'Exporting the plants of the race...'
      Wait-Tool (Start-Tool $Blender @('-b', '--factory-startup', '-t', '2', '--python-exit-code', '1', '-P', (Join-Path $PSScriptRoot 'export_plants.py'), '--', (($from | ForEach-Object { Join-Path $Art $_ }) -join '|'), $cache, $Track, "race_$Track") "export-plants-$Track")
    }
  }
}
if ($Only -contains 'screens') { python -X utf8 (Join-Path $PSScriptRoot 'race_faces.py') (Join-Path $Art 'screens\img\rivals') (Join-Path $cache 'race_screens'); if ($LASTEXITCODE) { throw 'No faces.' } }
if ($ExportOnly) { return }
$env:WB_ART = $Art; $env:WB_TRACK = $Track; $env:WB_LONG = ''
if ($Long) {
  $env:WB_LONG = 'Long'
  if ($Only -contains 'track') {
    $row = Import-Csv (Join-Path $Game '..\data\race_tracks.csv') | Where-Object Name -eq $Track
    $route = Join-Path (Split-Path (Join-Path $Art $row.Art)) 'source\route.py'
    python -X utf8 (Join-Path $PSScriptRoot 'stretch_race.py') (Join-Path $cache "race_$Track") (Join-Path $cache "race_${Track}Long") $Long --route $route
    if ($LASTEXITCODE) { throw 'The track could not be made longer.' }
    if ($Track -eq 'AbandonShip' -and $Long -eq 4200) {
      python -X utf8 (Join-Path $PSScriptRoot 'car_deck.py') (Join-Path $cache 'race_AbandonShipLong')
      if ($LASTEXITCODE) { throw 'Could not place the passengers on the car deck.' }
    }
  }
}
$env:WB_RACE = $Only -join ','
Write-Host "Building Unreal content ($env:WB_RACE)..."
$log = Join-Path $Game 'Saved\Logs\ImportRace.log'
# Starts in an empty level. Opening the whole coast first would take several GB of memory for nothing.
$p = Start-Tool "$Engine\Engine\Binaries\Win64\UnrealEditor-Cmd.exe" @($Project, "-ExecutePythonScript=$(Join-Path $PSScriptRoot 'build_race.py')", '-ini:Engine:[/Script/EngineSettings.GameMapsSettings]:EditorStartupMap=/Engine/Maps/Entry', '-unattended', '-nosplash', '-RenderOffscreen', '-nosound', "-abslog=$log") 'race-content'
$p.Process.WaitForExit()
$lines = Get-Content $log | Select-String 'WB:|LogPython: Error|Traceback|  File '
$lines | ForEach-Object { $_.Line }
if ($lines -match 'FAILED' -or -not ($lines -match 'WB: OK')) { throw "Content build failed. See $log" }
Write-Host 'Done.'
