<#
.SYNOPSIS
  Brings the rubber surfer, the leader, the chain's movements, the gear of the tough surfers and the enemies with a job of their own into the game. Import-Art.ps1 and Import-Weapons.ps1 have to have run once before.
  Run it again after Import-Art.ps1 -Only round and after Import-Weapons.ps1, because both write the surfers' movements anew.
.PARAMETER Anew
  Imports everything again, not only what is new. For when the import itself has changed.
.EXAMPLE
  .\Import-Enemies.ps1               # everything that changed
  .\Import-Enemies.ps1 -Step export  # only one of: export (Blender), bake (Python), import (Unreal)
#>
param([ValidateSet('all', 'export', 'bake', 'import')][string]$Step = 'all', [string]$Art, [string]$Blender = 'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe', [string]$Engine = $env:UE_ROOT, [switch]$Anew)
$ErrorActionPreference = 'Stop'
. (Join-Path $PSScriptRoot 'Common.ps1')
if (-not $Art) { $Art = Join-Path $PSScriptRoot '..\..\art' }
$Art = (Resolve-Path $Art).Path
$cache = Join-Path $Game 'ArtCache'; $glb = Join-Path $cache 'enemies'; $props = Join-Path $cache 'weapons\glb'
New-Item -ItemType Directory -Force $glb | Out-Null
if ($Step -in 'all', 'export') {
  Wait-Tool (Start-Tool $Blender @('-b', '--factory-startup', '-t', '2', '--python-exit-code', '1', '-P', (Join-Path $PSScriptRoot 'export_enemies.py'), '--', $Art, $glb, $props) 'export-newer-enemies')
  # Melons, castles and the nightcap share a picture of movements with the weapons. This bakes both, and the enemies with them.
  if ($Step -eq 'all') { & (Join-Path $PSScriptRoot 'Import-Weapons.ps1') -Step bake -Art $Art }
}
if ($Step -eq 'bake') {
  python -X utf8 (Join-Path $PSScriptRoot 'bake_enemies.py') $cache $glb; if ($LASTEXITCODE) { throw 'Could not bake the enemies.' }
}
if ($Step -in 'all', 'import') {
  $env:WB_ANEW = if ($Anew) { '1' } else { '' }
  $Engine = Find-Engine $Engine
  Build-Content $Engine $Art 'weapons,enemies,screens' 'ImportEnemies'
}
Write-Host 'Done.'
