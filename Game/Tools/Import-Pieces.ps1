<#
.SYNOPSIS
  Brings the maps' own models into the game: what only one map shows, and the tank hats that are won there. See docs\map-pieces.md.
.PARAMETER Map
  Only these maps, by the names of their levels. Without it all that have a list in Tools\pieces.
.PARAMETER Anew
  Imports everything again, not only what is new. For when the import itself has changed.
.EXAMPLE
  .\Import-Pieces.ps1 -Map Airport               # everything that changed for the airport
  .\Import-Pieces.ps1 -Map Airport -Step bake    # only one of: export (Blender), bake (Python), import (Unreal)
#>
param([string[]]$Map = @(), [ValidateSet('all', 'export', 'bake', 'import')][string]$Step = 'all', [string]$Art, [string]$Blender = 'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe', [string]$Engine = $env:UE_ROOT, [switch]$Anew)
$ErrorActionPreference = 'Stop'
. (Join-Path $PSScriptRoot 'Common.ps1')
if (-not $Art) { $Art = Join-Path $PSScriptRoot '..\..\art' }
$Art = (Resolve-Path $Art).Path
$cache = Join-Path $Game 'ArtCache'
New-Item -ItemType Directory -Force $cache | Out-Null
# Blender only starts for art without its .glb beside it. The maps bring theirs along.
$missing = python -X utf8 -c "import sys; sys.path.insert(0, sys.argv[1]); import map_pieces; print(len(map_pieces.without_glb(sys.argv[2])))" $PSScriptRoot $Art
if ($LASTEXITCODE) { throw 'Could not read the lists in Tools\pieces.' }
if ($Step -in 'all', 'export' -and [int]$missing) {
  Wait-Tool (Start-Tool $Blender (@('-b', '--factory-startup', '-t', '2', '--python-exit-code', '1', '-P', (Join-Path $PSScriptRoot 'export_pieces.py'), '--', $Art, $cache) + $Map) 'export-pieces')
}
if ($Step -in 'all', 'bake') {
  python -X utf8 (Join-Path $PSScriptRoot 'bake_pieces.py') $Art $cache @Map; if ($LASTEXITCODE) { throw 'Could not bake the pieces.' }
}
if ($Step -in 'all', 'import') {
  $env:WB_ANEW = if ($Anew) { '1' } else { '' }
  $env:WB_PIECES = $Map -join ','
  $Engine = Find-Engine $Engine
  Build-Content $Engine $Art 'pieces' 'ImportPieces'
}
Write-Host 'Done.'
