<#
.SYNOPSIS
  Rebuilds the models, movements and sounds of the car's weapons and the loot from the art. Import-Art.ps1 has to have run once before.
.EXAMPLE
  .\Import-Weapons.ps1               # everything that changed
  .\Import-Weapons.ps1 -Step export  # only one of: export (Blender), bake (Python), import (Unreal)
#>
param([ValidateSet('all', 'export', 'bake', 'import')][string]$Step = 'all', [string]$Art, [string]$Blender = 'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe', [string]$Engine = $env:UE_ROOT, [string[]]$Files = @(), [string]$Stages = 'weapons,sounds,finds,tricks')
$ErrorActionPreference = 'Stop'
. (Join-Path $PSScriptRoot 'Common.ps1')
if (-not $Art) { $Art = Join-Path $PSScriptRoot '..\..\art' }
$Art = (Resolve-Path $Art).Path
$cache = Join-Path $Game 'ArtCache'; $glb = Join-Path $cache 'weapons\glb'
New-Item -ItemType Directory -Force $glb | Out-Null
if ($Step -in 'all', 'export') {
  Wait-Tool (Start-Tool $Blender (@('-b', '--factory-startup', '-t', '2', '--python-exit-code', '1', '-P', (Join-Path $PSScriptRoot 'export_weapons.py'), '--', $Art, $glb) + $Files) 'export-weapons')
  Wait-Tool (Start-Tool $Blender @('-b', '--factory-startup', '--python-exit-code', '1', '-P', (Join-Path $PSScriptRoot 'export_finds.py'), '--', $Art, (Join-Path $cache 'finds')) 'export-finds')
  Wait-Tool (Start-Tool $Blender @('-b', '--factory-startup', '-t', '2', '--python-exit-code', '1', '-P', (Join-Path $PSScriptRoot 'export_tricks.py'), '--', $Art, (Join-Path $cache 'tricks')) 'export-tricks')
  Get-Content (Join-Path $Game 'Saved\Logs\export-weapons.out.txt') | Select-String '^WEAPONS' | ForEach-Object { $_.Line }
}
if ($Step -in 'all', 'bake') {
  python -X utf8 (Join-Path $PSScriptRoot 'bake_props.py') $glb (Join-Path $cache 'weapons\baked'); if ($LASTEXITCODE) { throw 'Could not bake the weapons.' }
  python -X utf8 (Join-Path $PSScriptRoot 'bake_reactions.py') $cache $Art $glb; if ($LASTEXITCODE) { throw 'Could not bake the reactions.' }
  python -X utf8 (Join-Path $PSScriptRoot 'bake_worn.py') $cache $Art $glb; if ($LASTEXITCODE) { throw 'Could not bake what enemies wear.' }
}
if ($Step -in 'all', 'import') {
  $Engine = Find-Engine $Engine
  Build-Content $Engine $Art $Stages 'ImportWeapons'
}
Write-Host 'Done.'
