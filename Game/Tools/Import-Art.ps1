<#
.SYNOPSIS
  Rebuilds all game content from the art folder. Run it again whenever the art changes.
.EXAMPLE
  .\Import-Art.ps1                 # everything
  .\Import-Art.ps1 -Only map       # just the map: export, meshes and level
  .\Import-Art.ps1 -Only round     # surfers, towers, tank, items, screens and sounds
  .\Import-Art.ps1 -Only cars      # every car besides the buggy
  .\Import-Art.ps1 -Only screens   # only pictures for screens and menus, and sounds. Needs no Blender
  .\Import-Art.ps1 -Only look      # materials, light and level, without exporting or importing meshes
#>
param(
  [ValidateSet('all', 'map', 'plants', 'car', 'cars', 'driver', 'round', 'screens', 'look')][string]$Only = 'all',
  [string]$Art = (Join-Path $PSScriptRoot '..\..\art'),
  [string]$Blender = 'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe',
  [string]$Engine = $env:UE_ROOT
)
$ErrorActionPreference = 'Stop'
. (Join-Path $PSScriptRoot 'Common.ps1')
$Engine = Find-Engine $Engine
$Art = (Resolve-Path $Art).Path
$cache = Join-Path $Game 'ArtCache'
New-Item -ItemType Directory -Force $cache | Out-Null

$sources = [ordered]@{ car = 'hero-buggy\buggy.blend'; driver = 'drivers\nana-nitro\nana-nitro.blend'; map = 'map-coast\map-coast.blend' }
# Two Blenders at a time: these files carry large textures and the PC has 16 GB.
$jobs = @()
function Add-Tool([string]$Exe, [string[]]$Arguments, [string]$Name) {
  while (@($script:jobs | Where-Object { -not $_.Process.HasExited }).Count -ge 2) { Start-Sleep -Milliseconds 300 }
  $script:jobs += Start-Tool $Exe $Arguments $Name
}
foreach ($kind in $sources.Keys) {
  if ($Only -notin 'all', $kind) { continue }
  # Clear old files first, so pieces removed from the art don't linger.
  $out = Join-Path $cache $kind
  if (Test-Path $out) { Remove-Item $out -Recurse -Force }
  Write-Host "Exporting $kind from Blender..."
  Add-Tool $Blender @('-b', '-t', '2', (Join-Path $Art $sources[$kind]), '--python-exit-code', '1', '-P', (Join-Path $PSScriptRoot 'export_art.py'), '--', $kind, $cache) "export-$kind"
}
if ($Only -in 'all', 'cars', 'driver') {
  Add-Tool $Blender @('-b', '-t', '2', (Join-Path $Art 'drivers\nana-nitro\nana-nitro.blend'), '--python-exit-code', '1', '-P', (Join-Path $PSScriptRoot 'export_art.py'), '--', 'rider', $cache, (Join-Path $Art 'motorcycle\riding-actions.blend')) 'export-rider'
}
if ($Only -in 'all', 'cars') {
  $jobs | ForEach-Object { Wait-Tool $_ }
  $cars = [ordered]@{ MonsterTruck = 'monster-truck\monster-truck.blend'; Motorcycle = 'motorcycle\motorcycle.blend' }
  foreach ($car in $cars.Keys) {
    Write-Host "Exporting $car from Blender..."
    Wait-Tool (Start-Tool $Blender @('-b', '-t', '2', (Join-Path $Art $cars[$car]), '--factory-startup', '--python-exit-code', '1', '-P', (Join-Path $PSScriptRoot 'export_cars.py'), '--', $car, $cache) "export-$car")
  }
}
if ($Only -in 'all', 'round') {
  # One after the other: these files carry large textures and the PC has 16 GB.
  $pieces = [ordered]@{ 'tower:WaterCannon' = 'water-cannon-upgrades\water-cannon-upgrades.blend'; 'tower:Freezer' = 'freezer\freezer.blend'
    'tower:GiantFan' = 'giant-fan\giant-fan.blend'; 'tower:LightningTower' = 'lightning-tower\lightning-tower.blend'
    'tower:RampTower' = 'ramp-tower\ramp-tower.blend'; 'tower:Decoy' = 'decoy-tower\decoy-tower.blend'; tank = 'water-tank\water-tank.blend'
    weapons = 'weapons-and-items\weapons.blend'; items = 'weapons-and-items\items.blend'; snowman = 'freezer\freezer.blend' }
  foreach ($kind in $pieces.Keys) {
    Write-Host "Exporting $kind from Blender..."
    Wait-Tool (Start-Tool $Blender @('-b', '-t', '2', (Join-Path $Art $pieces[$kind]), '--python-exit-code', '1', '-P', (Join-Path $PSScriptRoot 'export_round.py'), '--', $kind, $cache) "export-$($kind -replace ':', '-')")
  }
  # Six looks on one skeleton. Their file is a build product, so it is written from the .blend first if it is missing or old.
  $crowd = Join-Path $Art 'surfers\crowd'; $glb = Join-Path $crowd 'surfer-crowd.glb'
  if (-not (Test-Path $glb) -or (Get-Item $glb).LastWriteTime -lt (Get-Item "$crowd\surfer-crowd.blend").LastWriteTime) {
    Wait-Tool (Start-Tool $Blender @('-b', '-t', '2', '--python-exit-code', '1', '-P', "$crowd\source\export.py") 'export-crowd')
  }
  $looks = 'Kip', 'Coco', 'Finn', 'Luna', 'Bo', 'June' | ForEach-Object { "$_=$glb#surfer-$($_.ToLower())" }
  # The other enemies, each on a skeleton of its own.
  $more = Join-Path $Art 'more-enemies'; $breaker = Join-Path $Art 'surfers\animated\tower-breaker.glb'
  if (-not (Test-Path "$more\kite-surfer.glb") -or (Get-Item "$more\kite-surfer.glb").LastWriteTime -lt (Get-Item "$more\kite-surfer.blend").LastWriteTime) {
    Wait-Tool (Start-Tool $Blender @('-b', '-t', '2', '--python-exit-code', '1', '-P', "$more\source\export.py", '--', 'kite-surfer', 'car-hunter', 'crowd-carrier', 'small-surfer') 'export-enemies')
  }
  if (-not (Test-Path $breaker)) { Wait-Tool (Start-Tool $Blender @('-b', '-t', '2', '--python-exit-code', '1', '-P', (Join-Path $Art 'surfers\animated\tools\export.py'), '--', 'tower-breaker') 'export-breaker') }
  $looks += "TowerBreaker:Breaker=$breaker"
  foreach ($e in @('CarHunter:Hunter', 'car-hunter'), @('KiteSurfer:Kite', 'kite-surfer'), @('CrowdCarrier:Carrier', 'crowd-carrier'), @('SmallSurfer:SmallA', 'small-surfer')) { $looks += "$($e[0])=$more\$($e[1]).glb+$more\$($e[1])-lod1.glb+$more\$($e[1])-lod2.glb" }
  foreach ($c in 'b', 'c') { $looks += "SmallSurfer:Small$($c.ToUpper())=$more\small-surfer.glb+$more\small-surfer-lod1.glb+$more\small-surfer-lod2.glb@$more\source\maps\small-surfer-color-$c.png" }
  # A boss has one look per damage step.
  foreach ($b in 'surf-van', 'board-giant') {
    $blend = Join-Path $Art "bosses\$b.blend"; $g = Join-Path $Art "bosses\$b.glb"
    if (-not (Test-Path $g) -or (Get-Item $g).LastWriteTime -lt (Get-Item $blend).LastWriteTime) { Wait-Tool (Start-Tool $Blender @('-b', '-t', '2', $blend, '--factory-startup', '--python-exit-code', '1', '-P', (Join-Path $PSScriptRoot 'export_boss.py')) "export-$b") }
  }
  foreach ($b in @('SurfVan:Van', 'surf-van'), @('BoardGiant:Giant', 'board-giant')) { $g = Join-Path $Art "bosses\$($b[1]).glb"; if (Test-Path $g) { 0..3 | ForEach-Object { $looks += "$($b[0])$_=$g#*$_" } } }
  python -X utf8 (Join-Path $PSScriptRoot 'bake_crowd.py') $cache @looks
  if ($LASTEXITCODE) { throw 'Could not bake the surfers.' }
  # That starts their files from nothing, so put their reactions to the car's weapons back in.
  $glbs = Join-Path $cache 'weapons\glb'
  if (Test-Path "$glbs\*.glb") { python -X utf8 (Join-Path $PSScriptRoot 'bake_reactions.py') $cache $Art $glbs; if ($LASTEXITCODE) { throw 'Could not bake the reactions.' } }
}
if ($Only -notin 'look', 'screens' -and -not (Test-Path "$cache\noise.png")) {
  Add-Tool $Blender @('-b', '--python-exit-code', '1', '-P', (Join-Path $PSScriptRoot 'make_noise.py'), '--', "$cache\noise.png") 'noise'
}
if ($Only -ne 'screens') {
  Add-Tool $Blender @('-b', '--python-exit-code', '1', '-P', (Join-Path $PSScriptRoot 'make_water.py'), '--', $cache) 'water'
  Add-Tool $Blender @('-b', '--python-exit-code', '1', '-P', (Join-Path $PSScriptRoot 'make_birds.py'), '--', $cache) 'birds'
}
if ($Only -in 'all', 'map', 'plants') {
  $out = Join-Path $cache 'plants'
  if (Test-Path $out) { Remove-Item $out -Recurse -Force }
  Add-Tool $Blender @('-b', '--factory-startup', '--python-exit-code', '1', '-P', (Join-Path $PSScriptRoot 'export_plants.py'), '--', (Join-Path $Art 'plants'), $cache) 'export-plants'
}
$jobs | ForEach-Object { Wait-Tool $_ }

$stages = @{ all = 'materials,plants,car,cars,driver,meshes,crowd,round,screens,sounds,map'; round = 'crowd,round,screens,sounds'; screens = 'screens,sounds'; map = 'materials,plants,meshes,map'; plants = 'materials,plants,map'; car = 'car'; cars = 'cars,driver'; driver = 'driver'; look = 'materials,map' }[$Only]
# Generated copies of the driver point at each other, so start those from nothing.
if ($stages -match 'driver') {
  $old = Join-Path $Game 'Content\Art\Driver'
  if (Test-Path $old) { Remove-Item $old -Recurse -Force }
}
Write-Host "Building Unreal content ($stages)..."
Build-Content $Engine $Art $stages 'ImportArt'
Write-Host 'Done.'
