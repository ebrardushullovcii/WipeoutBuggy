<#
.SYNOPSIS
  Brings the rubber surfer, the leader, the chain's movements and the gear of the tough surfers into the game. Import-Art.ps1 has to have run once before.
  Run it again after Import-Art.ps1 -Only round and after Import-Weapons.ps1, because both write the surfers' movements anew.
.EXAMPLE
  .\Import-Enemies.ps1               # everything that changed
  .\Import-Enemies.ps1 -Step export  # only one of: export (Blender), bake (Python), import (Unreal)
#>
param([ValidateSet('all', 'export', 'bake', 'import')][string]$Step = 'all', [string]$Art, [string]$Blender = 'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe', [string]$Engine = $env:UE_ROOT)
$ErrorActionPreference = 'Stop'
. (Join-Path $PSScriptRoot 'Common.ps1')
if (-not $Art) { $Art = Join-Path $PSScriptRoot '..\..\art' }
$Art = (Resolve-Path $Art).Path
$cache = Join-Path $Game 'ArtCache'; $glb = Join-Path $cache 'enemies'
New-Item -ItemType Directory -Force $glb | Out-Null
if ($Step -in 'all', 'export') {
  Wait-Tool (Start-Tool $Blender @('-b', '--factory-startup', '-t', '2', '--python-exit-code', '1', '-P', (Join-Path $PSScriptRoot 'export_enemies.py'), '--', $Art, $glb) 'export-newer-enemies')
}
if ($Step -in 'all', 'bake') {
  python -X utf8 (Join-Path $PSScriptRoot 'bake_enemies.py') $cache $glb; if ($LASTEXITCODE) { throw 'Could not bake the enemies.' }
}
if ($Step -in 'all', 'import') {
  $Engine = Find-Engine $Engine
  Build-Content $Engine $Art 'enemies,screens' 'ImportEnemies'
}
Write-Host 'Done.'
