<#
.SYNOPSIS
  Brings the models of the storm tide on the coast and of The Drop in Redwater into the game. Import-Art.ps1 has to have run once before. Touches nothing else.
.PARAMETER Anew
  Imports everything again, not only what is new. For when the import itself has changed.
.EXAMPLE
  .\Import-Shows.ps1 -Baked shows-baked.zip   # what the cloud or the Mac exported and baked goes into the game. Needs no Blender
  .\Import-Shows.ps1                           # the same once more, with what came the last time
  .\Import-Shows.ps1 -Step all                 # everything from the start. Only one of them: export (Blender), bake (Python), import (Unreal)
#>
param([ValidateSet('all', 'export', 'bake', 'import')][string]$Step = 'import', [string]$Baked, [string]$Art, [string]$Blender = 'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe', [string]$Engine = $env:UE_ROOT, [switch]$Anew)
$ErrorActionPreference = 'Stop'
. (Join-Path $PSScriptRoot 'Common.ps1')
if (-not $Art) { $Art = Join-Path $PSScriptRoot '..\..\art' }
$Art = (Resolve-Path $Art).Path
$cache = Join-Path $Game 'ArtCache\shows'; $glb = Join-Path $cache 'glb'
New-Item -ItemType Directory -Force $glb | Out-Null
if ($Baked) {
  $old = Join-Path $cache 'baked'
  if (Test-Path $old) { Remove-Item $old -Recurse }
  Expand-Archive $Baked $cache
}
if ($Step -in 'all', 'export') {
  Wait-Tool (Start-Tool $Blender @('-b', '--factory-startup', '-t', '2', '--python-exit-code', '1', '-P', (Join-Path $PSScriptRoot 'export_shows.py'), '--', $Art, $glb) 'export-shows')
  Get-Content (Join-Path $Game 'Saved\Logs\export-shows.out.txt') | Select-String '^SHOWS' | ForEach-Object { $_.Line }
}
if ($Step -in 'all', 'bake') {
  python -X utf8 (Join-Path $PSScriptRoot 'bake_shows.py') $glb (Join-Path $cache 'baked'); if ($LASTEXITCODE) { throw 'Could not bake the shows.' }
}
if ($Step -in 'all', 'import') {
  $env:WB_ANEW = if ($Anew) { '1' } else { '' }
  if (-not (Test-Path (Join-Path $cache 'baked\storm.json'))) { throw 'Nothing is baked yet. Give me the zip with -Baked, see docs/water-shows.md.' }
  # The same as Build-Content in Common.ps1, but with a script of its own.
  $Engine = Find-Engine $Engine
  $env:WB_ART = $Art
  $log = Join-Path $Game 'Saved\Logs\ImportShows.log'
  if (Test-Path $log) { Remove-Item $log }
  $p = Start-Tool "$Engine\Engine\Binaries\Win64\UnrealEditor-Cmd.exe" @($Project, "-ExecutePythonScript=$(Join-Path $PSScriptRoot 'build_shows.py')", '-ini:Engine:[/Script/EngineSettings.GameMapsSettings]:EditorStartupMap=/Engine/Maps/Entry', '-unattended', '-nosplash', '-RenderOffscreen', '-nosound', "-abslog=$log") 'ImportShows-content'
  $p.Process.WaitForExit()
  if (-not (Test-Path $log)) { throw "Unreal didn't start. See $($p.Log)" }
  $lines = @(Get-Content $log | Select-String 'WB:|LogPython: Error' | ForEach-Object { $_.Line })
  $lines
  if (-not ($lines -match 'WB: OK shows')) { throw "Not finished. See $log" }
}
Write-Host 'Done.'
