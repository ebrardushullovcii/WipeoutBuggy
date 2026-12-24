<#
.SYNOPSIS
  Brings what the car throws into the game: Grandpa, the goat, the springboard, the marks for aiming and their sounds. Import-Art.ps1 has to have run once before.
.DESCRIPTION
  The models come out of art\angry-goat, art\road-items and art\springboard as .glb files. Git doesn't have those, so make them first with the package.py in each source folder, here or on another computer.
.PARAMETER Anew
  Imports everything again, not only what is new. For when the import itself has changed.
.EXAMPLE
  .\Import-Items.ps1                 # everything
  .\Import-Items.ps1 -Step bake     # only one of: collect (from the art folder), bake (Python), import (Unreal)
#>
param([ValidateSet('all', 'collect', 'bake', 'import')][string]$Step = 'all', [string]$Art, [string]$Engine = $env:UE_ROOT, [switch]$Anew)
$ErrorActionPreference = 'Stop'
. (Join-Path $PSScriptRoot 'Common.ps1')
if (-not $Art) { $Art = Join-Path $PSScriptRoot '..\..\art' }
$Art = (Resolve-Path $Art).Path
$cache = Join-Path $Game 'ArtCache\items'
if ($Step -in 'all', 'collect') {
  foreach ($m in @('goat', 'angry-goat', 'angry-goat'), @('grandpa', 'road-items', 'grandpas-nap'), @('springboard', 'springboard', 'springboard'), @('aim', 'springboard', 'aim')) {
    $into = Join-Path $cache $m[0]; $from = Join-Path $Art "$($m[1])\$($m[2]).glb"
    New-Item -ItemType Directory -Force $into | Out-Null
    # Files that came from another computer are fine too.
    if (Test-Path $from) { Copy-Item $from $into -Force } elseif (-not (Test-Path (Join-Path $into "$($m[2]).glb"))) { throw "There is no $($m[2]).glb yet. Make it with: python art\$($m[1])\source\package.py $($m[2])" }
  }
  Copy-Item (Join-Path $Art 'springboard\places.json') (Join-Path $cache 'springboard') -Force
}
if ($Step -in 'all', 'bake') {
  python -X utf8 (Join-Path $PSScriptRoot 'bake_items.py') $cache (Join-Path $cache 'baked'); if ($LASTEXITCODE) { throw 'Could not bake the items.' }
}
if ($Step -in 'all', 'import') {
  $env:WB_ANEW = if ($Anew) { '1' } else { '' }
  if (-not (Test-Path (Join-Path $cache 'baked\items.json'))) { throw 'Nothing is baked yet. Start with -Step bake.' }
  $Engine = Find-Engine $Engine
  Build-Content $Engine $Art 'items,sounds' 'ImportItems'
}
Write-Host 'Done.'
