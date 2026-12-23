<#
.SYNOPSIS
  Rebuilds all game content from the art folder. Run it again whenever the art changes.
.EXAMPLE
  .\Import-Art.ps1                 # everything
  .\Import-Art.ps1 -Only map       # just the map: export, meshes and level
  .\Import-Art.ps1 -Only round     # surfers, towers, tank, items, screens and sounds
  .\Import-Art.ps1 -Only drivers   # everybody who can sit in the buggy besides Nana
  .\Import-Art.ps1 -Only screens   # only pictures for screens and menus, and sounds. Needs no Blender
  .\Import-Art.ps1 -Only look      # materials, light and level, without exporting or importing meshes
#>
param(
  [ValidateSet('all', 'map', 'plants', 'car', 'driver', 'drivers', 'round', 'screens', 'look')][string]$Only = 'all',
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
$jobs = @()
foreach ($kind in $sources.Keys) {
  if ($Only -notin 'all', $kind) { continue }
  # Clear old files first, so pieces removed from the art don't linger.
  $out = Join-Path $cache $kind
  if (Test-Path $out) { Remove-Item $out -Recurse -Force }
  Write-Host "Exporting $kind from Blender..."
  $jobs += Start-Tool $Blender @('-b', '-t', '2', (Join-Path $Art $sources[$kind]), '--python-exit-code', '1', '-P', (Join-Path $PSScriptRoot 'export_art.py'), '--', $kind, $cache) "export-$kind"
}
if ($Only -in 'all', 'drivers') {
  # Everybody but Nana. They all sit in the buggy the way she does.
  $crew = [ordered]@{ CaptainCrumbs = 'captain-crumbs'; BigTuna = 'big-tuna'; DJCoconut = 'dj-coconut'; Pinchy = 'pinchy'; ProfessorPuddle = 'professor-puddle'; TinaTorque = 'tina-torque'; LuckyLou = 'lucky-lou'; SirFloats = 'sir-floats'; Kevin = 'kevin-the-intern' }
  $out = Join-Path $cache 'drivers'
  if (Test-Path $out) { Remove-Item $out -Recurse -Force }
  Write-Host 'Exporting nine drivers from Blender...'
  foreach ($who in $crew.Keys) {
    Wait-Tool (Start-Tool $Blender @('-b', '-t', '2', (Join-Path $Art "drivers\$($crew[$who])\$($crew[$who]).blend"), '--python-exit-code', '1', '-P', (Join-Path $PSScriptRoot 'export_art.py'), '--', "driver:$who", $cache) "export-$who")
  }
}
if ($Only -in 'all', 'round') {
  # One after the other: these files carry large textures and the PC has 16 GB.
  $pieces = [ordered]@{ 'tower:WaterCannon' = 'water-cannon-upgrades\water-cannon-upgrades.blend'; 'tower:Freezer' = 'freezer\freezer.blend'; tank = 'water-tank\water-tank.blend'
    weapons = 'weapons-and-items\weapons.blend'; items = 'weapons-and-items\items.blend' }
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
  # A boss has one look per damage step. (Make their .glb with bosses/source/assemble.py if they are missing.)
  foreach ($b in @('SurfVan:Van', 'surf-van'), @('BoardGiant:Giant', 'board-giant')) { $g = Join-Path $Art "bosses\$($b[1]).glb"; if (Test-Path $g) { 0..3 | ForEach-Object { $looks += "$($b[0])$_=$g#*$_" } } }
  python -X utf8 (Join-Path $PSScriptRoot 'bake_crowd.py') $cache @looks
  if ($LASTEXITCODE) { throw 'Could not bake the surfers.' }
}
if ($Only -notin 'look', 'screens', 'drivers' -and -not (Test-Path "$cache\noise.png")) {
  $jobs += Start-Tool $Blender @('-b', '--python-exit-code', '1', '-P', (Join-Path $PSScriptRoot 'make_noise.py'), '--', "$cache\noise.png") 'noise'
}
if ($Only -notin 'screens', 'drivers') {
  $jobs += Start-Tool $Blender @('-b', '--python-exit-code', '1', '-P', (Join-Path $PSScriptRoot 'make_water.py'), '--', $cache) 'water'
  $jobs += Start-Tool $Blender @('-b', '--python-exit-code', '1', '-P', (Join-Path $PSScriptRoot 'make_birds.py'), '--', $cache) 'birds'
}
if ($Only -in 'all', 'map', 'plants') {
  $out = Join-Path $cache 'plants'
  if (Test-Path $out) { Remove-Item $out -Recurse -Force }
  $jobs += Start-Tool $Blender @('-b', '--factory-startup', '--python-exit-code', '1', '-P', (Join-Path $PSScriptRoot 'export_plants.py'), '--', (Join-Path $Art 'plants'), $cache) 'export-plants'
}
$jobs | ForEach-Object { Wait-Tool $_ }

$env:WB_ART = $Art
$env:WB_STAGES = @{ all = 'materials,plants,car,driver,drivers,meshes,crowd,round,screens,sounds,map'; round = 'crowd,round,screens,sounds'; screens = 'screens,sounds'; map = 'materials,plants,meshes,map'; plants = 'materials,plants,map'; car = 'car'; driver = 'driver'; drivers = 'drivers'; look = 'materials,map' }[$Only]
# Generated copies of the driver point at each other, so start those from nothing.
foreach ($pair in @('driver', 'Driver'), @('drivers', 'Drivers')) {
  $old = Join-Path $Game "Content\Art\$($pair[1])"
  if ($pair[0] -in ($env:WB_STAGES -split ',') -and (Test-Path $old)) { Remove-Item $old -Recurse -Force }
}
Write-Host "Building Unreal content ($env:WB_STAGES)..."
$log = Join-Path $Game 'Saved\Logs\ImportArt.log'
$p = Start-Tool "$Engine\Engine\Binaries\Win64\UnrealEditor-Cmd.exe" @($Project, "-ExecutePythonScript=$(Join-Path $PSScriptRoot 'build_content.py')", '-unattended', '-nosplash', '-RenderOffscreen', '-nosound', "-abslog=$log") 'content'
$p.Process.WaitForExit()
$lines = Get-Content $log | Select-String 'WB:|LogPython: Error'
$lines | ForEach-Object { $_.Line }
if ($lines -match 'FAILED' -or -not ($lines -match 'WB: OK')) { throw "Content build failed. See $log" }
Write-Host 'Done.'
