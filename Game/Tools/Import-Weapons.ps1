<#
.SYNOPSIS
  Rebuilds the models, movements and sounds of the car's weapons and the loot from the art. Import-Art.ps1 has to have run once before.
.PARAMETER Anew
  Imports everything again, not only what is new. For when the import itself has changed.
.EXAMPLE
  .\Import-Weapons.ps1               # everything that changed
  .\Import-Weapons.ps1 -Step export  # only one of: export (Blender), bake (Python), import (Unreal)
#>
param([ValidateSet('all', 'export', 'bake', 'import')][string]$Step = 'all', [string]$Art, [string]$Blender = 'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe', [string]$Engine = $env:UE_ROOT, [string[]]$Files = @(), [string]$Stages = 'weapons,sounds,finds,tricks', [switch]$Anew)
$ErrorActionPreference = 'Stop'
. (Join-Path $PSScriptRoot 'Common.ps1')
if (-not $Art) { $Art = Join-Path $PSScriptRoot '..\..\art' }
$Art = (Resolve-Path $Art).Path
$cache = Join-Path $Game 'ArtCache'; $glb = Join-Path $cache 'weapons\glb'
New-Item -ItemType Directory -Force $glb | Out-Null
if ($Step -in 'all', 'export') {
  Wait-Tool (Start-Tool $Blender (@('-b', '--factory-startup', '-t', '2', '--python-exit-code', '1', '-P', (Join-Path $PSScriptRoot 'export_weapons.py'), '--', $Art, $glb) + $Files) 'export-weapons')
  Wait-Tool (Start-Tool $Blender @('-b', '--factory-startup', '-t', '2', '--python-exit-code', '1', '-P', (Join-Path $PSScriptRoot 'export_finds.py'), '--', $Art, (Join-Path $cache 'finds')) 'export-finds')
  Wait-Tool (Start-Tool $Blender @('-b', '--factory-startup', '-t', '2', '--python-exit-code', '1', '-P', (Join-Path $PSScriptRoot 'export_tricks.py'), '--', $Art, (Join-Path $cache 'tricks')) 'export-tricks')
  # Whistler's lifeguards write their own files, next to their .blend.
  $crew = Join-Path $Art 'lifeguard-tower'; $names = 'lifeguard', 'lifeguard-muscle', 'lifeguard-hunk'
  if ($names | Where-Object { -not (Test-Path "$crew\$_.glb") -or (Get-Item "$crew\$_.glb").LastWriteTime -lt (Get-Item "$crew\lifeguards.blend").LastWriteTime }) {
    Wait-Tool (Start-Tool $Blender @('-b', "$crew\lifeguards.blend", '--factory-startup', '-t', '2', '--python-exit-code', '1', '-P', "$crew\source\export.py") 'export-lifeguards')
  }
  $names | ForEach-Object { Copy-Item "$crew\$_.glb" $glb -Force }
  # So do Auntie Ouch's children, her beanbag and the surfer who hops on one foot.
  $kids = Join-Path $Art 'urchin-tower'; $names = 'urchin-small', 'urchin-sister', 'urchin-beanbag', 'urchin-seatbelt', 'surfer-hop'
  $newest = (Get-Item "$kids\urchins.blend", "$kids\surfer-hop.blend" | Sort-Object LastWriteTime | Select-Object -Last 1).LastWriteTime
  if ($names | Where-Object { -not (Test-Path "$kids\$_.glb") -or (Get-Item "$kids\$_.glb").LastWriteTime -lt $newest }) {
    Wait-Tool (Start-Tool $Blender @('-b', '--factory-startup', '-t', '2', '--python-exit-code', '1', '-P', "$kids\source\export.py") 'export-urchins')
  }
  $names | ForEach-Object { Copy-Item "$kids\$_.glb" $glb -Force }
  Export-BigMoves $Blender $Art | ForEach-Object { Copy-Item $_.FullName $glb -Force }
  Get-Content (Join-Path $Game 'Saved\Logs\export-weapons.out.txt') | Select-String '^WEAPONS' | ForEach-Object { $_.Line }
}
if ($Step -in 'all', 'bake') {
  python -X utf8 (Join-Path $PSScriptRoot 'bake_props.py') $glb (Join-Path $cache 'weapons\baked'); if ($LASTEXITCODE) { throw 'Could not bake the weapons.' }
  # A boss who isn't in the crowd yet comes first, so the reactions find him.
  $bosses = @(if (Test-Path (Join-Path $cache 'crowd\crowd.json')) { Get-BossLooks $Art $cache })
  if ($bosses) { python -X utf8 (Join-Path $PSScriptRoot 'bake_crowd.py') $cache --add @bosses; if ($LASTEXITCODE) { throw 'Could not bake the bosses.' } }
  python -X utf8 (Join-Path $PSScriptRoot 'bake_reactions.py') $cache $Art $glb; if ($LASTEXITCODE) { throw 'Could not bake the reactions.' }
  python -X utf8 (Join-Path $PSScriptRoot 'bake_worn.py') $cache $Art $glb; if ($LASTEXITCODE) { throw 'Could not bake what enemies wear.' }
  if (Test-Path (Join-Path $cache 'enemies\*.glb')) { & (Join-Path $PSScriptRoot 'Import-Enemies.ps1') -Step bake -Art $Art }
}
if ($Step -in 'all', 'import') {
  $env:WB_ANEW = if ($Anew) { '1' } else { '' }
  $Engine = Find-Engine $Engine
  Build-Content $Engine $Art $Stages 'ImportWeapons'
}
Write-Host 'Done.'
