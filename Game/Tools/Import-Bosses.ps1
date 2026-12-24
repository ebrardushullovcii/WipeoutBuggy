<#
.SYNOPSIS
  Brings the loose pieces of the bosses on the new maps into the game: Thermidor's butter, Brenda's eggs and her judge, Baggage's suitcases and the old lady, Klaus's clock hands and Gouda's ring. Import-Art.ps1 has to have run once before.
.DESCRIPTION
  The bosses themselves are part of the crowd and come with Import-Weapons.ps1, or with Import-Art.ps1.
  The .glb files lie next to their .blend files in art\bosses. Git doesn't have them. Without Blender, copy them there from another computer and leave out the step export.
.PARAMETER Anew
  Imports everything again, not only what is new. For when the import itself has changed.
.EXAMPLE
  .\Import-Bosses.ps1                 # everything. Exports only what is missing or older than its .blend
  .\Import-Bosses.ps1 -Step bake     # only one of: export (Blender), bake (Python), import (Unreal)
#>
param([ValidateSet('all', 'export', 'bake', 'import')][string]$Step = 'all', [string]$Art, [string]$Engine = $env:UE_ROOT, [string]$Blender = 'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe', [switch]$Anew)
$ErrorActionPreference = 'Stop'
. (Join-Path $PSScriptRoot 'Common.ps1')
if (-not $Art) { $Art = Join-Path $PSScriptRoot '..\..\art' }
$Art = (Resolve-Path $Art).Path
$cache = Join-Path $Game 'ArtCache\bosses'
if ($Step -in 'all', 'export') {
  foreach ($b in 'lord-thermidor\thermidor-props', 'big-brenda\brenda-props', 'big-brenda\brenda-judge', 'excess-baggage\baggage-props', 'cuckoo-klaus\klaus-props', 'planet-gouda\gouda-props') {
    $blend = Join-Path $Art "bosses\$b.blend"; $g = Join-Path $Art "bosses\$b.glb"
    if (-not (Test-Path $blend) -or ((Test-Path $g) -and (Get-Item $g).LastWriteTime -ge (Get-Item $blend).LastWriteTime)) { continue }
    if (-not (Test-Path $Blender)) { throw "$g is missing or older than its .blend, and Blender isn't here. Copy it from another computer, then run -Step bake and -Step import." }
    Wait-Tool (Start-Tool $Blender @('-b', '-t', '2', $blend, '--factory-startup', '--python-exit-code', '1', '-P', (Join-Path $PSScriptRoot 'export_boss.py')) "export-$(Split-Path $b -Leaf)")
  }
}
if ($Step -in 'all', 'bake') {
  New-Item -ItemType Directory -Force $cache | Out-Null
  python -X utf8 (Join-Path $PSScriptRoot 'bake_bosses.py') (Join-Path $Art 'bosses') (Join-Path $cache 'baked'); if ($LASTEXITCODE) { throw 'Could not bake the pieces.' }
}
if ($Step -in 'all', 'import') {
  $env:WB_ANEW = if ($Anew) { '1' } else { '' }
  if (-not (Test-Path (Join-Path $cache 'baked\boss_props.json'))) { throw 'Nothing is baked yet. Start with -Step bake.' }
  $Engine = Find-Engine $Engine
  Build-Content $Engine $Art 'bosses' 'ImportBosses'
}
Write-Host 'Done.'
