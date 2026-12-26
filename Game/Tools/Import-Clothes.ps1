<#
.SYNOPSIS
  Brings the desert and dam clothes of the basic enemies into the game: six surfers, breaker, hunter, kite, carrier, small ones, rubber surfer, leader and the tough ones' gear.
  Import-Art.ps1 and Import-Enemies.ps1 have to have run once before, because the clothes use the coast's movements. It changes nothing of theirs.
.PARAMETER Anew
  Imports everything again, not only what is new. For when the import itself has changed.
.EXAMPLE
  .\Import-Clothes.ps1               # everything that changed
  .\Import-Clothes.ps1 -Step export  # only one of: export (Blender), bake (Python), import (Unreal)
#>
param([ValidateSet('all', 'export', 'bake', 'import')][string]$Step = 'all', [string]$Art, [string]$Blender = 'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe', [string]$Engine = $env:UE_ROOT, [switch]$Anew)
$ErrorActionPreference = 'Stop'
. (Join-Path $PSScriptRoot 'Common.ps1')
if (-not $Art) { $Art = Join-Path $PSScriptRoot '..\..\art' }
$Art = (Resolve-Path $Art).Path
$cache = Join-Path $Game 'ArtCache'; $glb = Join-Path $cache 'clothes\glb'
New-Item -ItemType Directory -Force $glb | Out-Null
if ($Step -in 'all', 'export') {
  Wait-Tool (Start-Tool $Blender @('-b', '--factory-startup', '-t', '2', '--python-exit-code', '1', '-P', (Join-Path $PSScriptRoot 'export_clothes.py'), '--', $Art, $glb) 'export-clothes')
}
if ($Step -in 'all', 'bake') {
  python -X utf8 (Join-Path $PSScriptRoot 'bake_clothes.py') $cache $Art; if ($LASTEXITCODE) { throw 'Could not bake the clothes.' }
}
if ($Step -in 'all', 'import') {
  $env:WB_ANEW = if ($Anew) { '1' } else { '' }
  $Engine = Find-Engine $Engine
  Build-Content $Engine $Art 'clothes' 'ImportClothes'
}
Write-Host 'Done.'
