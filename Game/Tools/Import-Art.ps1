<#
.SYNOPSIS
  Rebuilds all game content from the art folder. Run it again whenever the art changes.
.EXAMPLE
  .\Import-Art.ps1                 # everything
  .\Import-Art.ps1 -Only map       # just the map: export, meshes and level
  .\Import-Art.ps1 -Map Redwater      # another map: its pieces, plants, paint and level. Tools/maps/Redwater.json says what's different there
  .\Import-Art.ps1 -Only round     # surfers, towers, tank, items, screens and sounds
  .\Import-Art.ps1 -Only drivers   # everybody who can sit in the buggy besides Nana
  .\Import-Art.ps1 -Only cars      # every car besides the buggy
  .\Import-Art.ps1 -Only car -NoBlender   # the files were exported on another computer and lie in Game\ArtCache
  .\Import-Art.ps1 -Only round -Anew   # every model and picture again, not only what is new. For when the import itself has changed
  .\Import-Art.ps1 -Only screens   # only pictures for screens and menus, and sounds. Needs no Blender
  .\Import-Art.ps1 -Only effects   # splashes, sand, fire and lightning: the picture strips. Needs no Blender
  .\Import-Art.ps1 -Only tide      # the level of Tower Defense: light and sky, and the paints of its merged towers, about two minutes. Needs no Blender, but ArtCache\map from an earlier import
  .\Import-Art.ps1 -Only modes     # everything Tower Defense and Road Trip need on top of the main game: pictures, songs, both levels and their paints. Needs Python for the songs and no Blender, but ArtCache\map from an earlier import
  .\Import-Art.ps1 -Only look      # materials, light and level, without exporting or importing meshes
#>
param(
  [ValidateSet('all', 'map', 'plants', 'car', 'cars', 'driver', 'drivers', 'round', 'screens', 'effects', 'look', 'tide', 'modes')][string]$Only = 'all',
  [string]$Map = 'Coast',
  [string]$Art = (Join-Path $PSScriptRoot '..\..\art'),
  [string]$Blender = 'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe',
  [string]$Engine = $env:UE_ROOT,
  [switch]$NoBlender,
  [switch]$Anew
)
$env:WB_ANEW = if ($Anew) { '1' } else { '' }
$ErrorActionPreference = 'Stop'
. (Join-Path $PSScriptRoot 'Common.ps1')
$Engine = Find-Engine $Engine
$Art = (Resolve-Path $Art).Path
$cache = Join-Path $Game 'ArtCache'
New-Item -ItemType Directory -Force $cache | Out-Null
if ($Map -ne 'Coast') {
  # Everything that isn't shared goes into folders with the map's name, so the coast stays as it is.
  if ($Only -notin 'all', 'map', 'plants', 'look') { throw "Only a map's own things can be imported for ${Map}: -Only map, plants or look." }
  $own = Get-Content (Join-Path $PSScriptRoot "maps\$Map.json") -Raw -Encoding UTF8 | ConvertFrom-Json
  if (-not $NoBlender -and $Only -in 'all', 'map') {
    $out = Join-Path $cache "map-$Map"
    if (Test-Path $out) { Remove-Item $out -Recurse -Force }
    Write-Host "Exporting $Map from Blender..."
    Wait-Tool (Start-Tool $Blender @('-b', '-t', '2', (Join-Path $Art $own.art), '--python-exit-code', '1', '-P', (Join-Path $PSScriptRoot 'export_art.py'), '--', 'map', $cache, $Map) "export-$Map")
    if ($Map -eq 'Dam') { python (Join-Path $PSScriptRoot 'close_seam.py') $out; if ($LASTEXITCODE) { throw 'The edge of the ground is still open.' } }  # the woods around it reach the ground's edge
  }
  if (-not $NoBlender -and $Only -in 'all', 'map', 'plants') {
    $out = Join-Path $cache "plants-$Map"
    if (Test-Path $out) { Remove-Item $out -Recurse -Force }
    Wait-Tool (Start-Tool $Blender @('-b', '--factory-startup', '-t', '2', '--python-exit-code', '1', '-P', (Join-Path $PSScriptRoot 'export_plants.py'), '--', (Join-Path $Art $own.plants_from), $cache, $Map) "export-plants-$Map")
  }
  $env:WB_MAP = $Map
  $stages = @{ all = 'paint,plants,meshes,map'; map = 'paint,plants,meshes,map'; plants = 'plants,map'; look = 'paint,map' }[$Only]
  Write-Host "Building $Map in Unreal ($stages)..."
  try { Build-Content $Engine $Art $stages "Import$Map" } finally { $env:WB_MAP = '' }
  Write-Host 'Done.'
  return
}
# Everything up to the stages below needs Blender. With -NoBlender, what another computer exported has to be in the cache already.
if (-not $NoBlender) {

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
  $cars = [ordered]@{ MonsterTruck = 'monster-truck\monster-truck.blend'; TowTruck = 'tow-truck\tow-truck.blend'; IceCreamTruck = 'ice-cream-truck\ice-cream-truck.blend'; Motorcycle = 'motorcycle\motorcycle.blend'; ShoppingCart = 'finds\shopping-cart.blend'; Lawnmower = 'lawnmower\lawnmower.blend'; BumperCar = 'bumper-car\bumper-car.blend'; SwanBoat = 'swan-boat\swan-boat.blend'; StretchLimo = 'stretch-limo\stretch-limo.blend'; Dragster = 'dragster\dragster.blend'; SnowCat = 'snow-cat\snow-cat.blend'; PopcornHarvester = 'popcorn-harvester\popcorn-harvester.blend'; RunawayPiano = 'runaway-piano\runaway-piano.blend'; LostLuggage = 'lost-luggage\lost-luggage.blend'; FlyingSaucer = 'flying-saucer\flying-saucer.blend' }
  foreach ($car in $cars.Keys) {
    Write-Host "Exporting $car from Blender..."
    Wait-Tool (Start-Tool $Blender @('-b', '-t', '2', (Join-Path $Art $cars[$car]), '--factory-startup', '--python-exit-code', '1', '-P', (Join-Path $PSScriptRoot 'export_cars.py'), '--', $car, $cache) "export-$car")
  }
}
if ($Only -in 'all', 'drivers') {
  # Everybody but Nana. They all sit in the buggy the way she does.
  $crew = [ordered]@{ CaptainCrumbs = 'captain-crumbs'; BigTuna = 'big-tuna'; DJCoconut = 'dj-coconut'; Pinchy = 'pinchy'; ProfessorPuddle = 'professor-puddle'; TinaTorque = 'tina-torque'; LuckyLou = 'lucky-lou'; SirFloats = 'sir-floats'; Kevin = 'kevin-the-intern'; Brrnard = 'brrnard'; ScaredyCrow = 'scaredy-crow'; BellaForte = 'bella-forte'; CaptainJetlag = 'captain-jetlag'; AuntieGravity = 'auntie-gravity' }
  $out = Join-Path $cache 'drivers'
  if (Test-Path $out) { Remove-Item $out -Recurse -Force }
  Write-Host "Exporting $($crew.Count) drivers from Blender..."
  foreach ($who in $crew.Keys) {
    Wait-Tool (Start-Tool $Blender @('-b', '-t', '2', (Join-Path $Art "drivers\$($crew[$who])\$($crew[$who]).blend"), '--python-exit-code', '1', '-P', (Join-Path $PSScriptRoot 'export_art.py'), '--', "driver:$who", $cache) "export-$who")
  }
}
if ($Only -in 'all', 'round') {
  # One after the other: these files carry large textures and the PC has 16 GB.
  $pieces = [ordered]@{ 'tower:WaterCannon' = 'water-cannon-upgrades\water-cannon-upgrades.blend'; 'tower:Freezer' = 'freezer\freezer.blend'
    'tower:GiantFan' = 'giant-fan\giant-fan.blend'; 'tower:LightningTower' = 'lightning-tower\lightning-tower.blend'
    'tower:RampTower' = 'ramp-tower\ramp-tower.blend'; 'tower:Decoy' = 'decoy-tower\decoy-tower.blend'; 'tower:Whirlpool' = 'whirlpool-tower\whirlpool-tower.blend'; 'tower:Lighthouse' = 'lighthouse-tower\lighthouse-tower.blend'; 'tower:LifeguardPost' = 'lifeguard-tower\lifeguard-tower.blend'; 'tower:UrchinNursery' = 'urchin-tower\urchin-tower.blend'
    'tower:MaxVolume' = 'speaker-tower\speaker-tower.blend'; 'tower:ShirtCannon' = 'shirt-tower\shirt-tower.blend'; 'tower:Bank' = 'bank-tower\bank-tower.blend'; 'tower:HermitCrab' = 'hermit-crab-tower\hermit-crab-tower.blend'; 'tower:Signpost' = 'signpost-tower\signpost-tower.blend'; tank = 'water-tank\water-tank.blend'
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
  foreach ($b in 'surf-van', 'board-giant', 'kite-captain', 'shark-rider', 'surfer-king\surfer-king', 'lord-thermidor\lord-thermidor', 'big-brenda\big-brenda', 'excess-baggage\excess-baggage', 'cuckoo-klaus\cuckoo-klaus', 'planet-gouda\planet-gouda') {
    $blend = Join-Path $Art "bosses\$b.blend"; if (-not (Test-Path $blend)) { continue }; $g = Join-Path $Art "bosses\$b.glb"
    if (-not (Test-Path $g) -or (Get-Item $g).LastWriteTime -lt (Get-Item $blend).LastWriteTime) { Wait-Tool (Start-Tool $Blender @('-b', '-t', '2', $blend, '--factory-startup', '--python-exit-code', '1', '-P', (Join-Path $PSScriptRoot 'export_boss.py')) "export-$(Split-Path $b -Leaf)") }
  }
  $looks += Get-BossLooks $Art
  python -X utf8 (Join-Path $PSScriptRoot 'bake_crowd.py') $cache @looks
  if ($LASTEXITCODE) { throw 'Could not bake the surfers.' }
  # That starts their files from nothing, so put their reactions to the car's weapons back in.
  $glbs = Join-Path $cache 'weapons\glb'
  if (Test-Path "$glbs\*.glb") { python -X utf8 (Join-Path $PSScriptRoot 'bake_reactions.py') $cache $Art $glbs; if ($LASTEXITCODE) { throw 'Could not bake the reactions.' } }
  # The newer enemies build on all of that, so they come last.
  foreach ($s in 'export', 'bake') { & (Join-Path $PSScriptRoot 'Import-Enemies.ps1') -Step $s -Art $Art -Blender $Blender }
}
if ($Only -in 'all', 'effects') {
  python -X utf8 (Join-Path $PSScriptRoot 'bake_effects.py') $cache $Art
  if ($LASTEXITCODE) { throw 'Could not copy the strips.' }
}
if ($Only -notin 'look', 'screens', 'effects', 'drivers', 'tide', 'modes' -and -not (Test-Path "$cache\noise.png")) {
  Add-Tool $Blender @('-b', '-t', '2', '--python-exit-code', '1', '-P', (Join-Path $PSScriptRoot 'make_noise.py'), '--', "$cache\noise.png") 'noise'
}
if ($Only -notin 'screens', 'effects', 'drivers', 'tide', 'modes') {
  Add-Tool $Blender @('-b', '-t', '2', '--python-exit-code', '1', '-P', (Join-Path $PSScriptRoot 'make_water.py'), '--', $cache) 'water'
  Add-Tool $Blender @('-b', '-t', '2', '--python-exit-code', '1', '-P', (Join-Path $PSScriptRoot 'make_birds.py'), '--', $cache) 'birds'
}
if ($Only -in 'all', 'map', 'plants') {
  $out = Join-Path $cache 'plants'
  if (Test-Path $out) { Remove-Item $out -Recurse -Force }
  Add-Tool $Blender @('-b', '--factory-startup', '-t', '2', '--python-exit-code', '1', '-P', (Join-Path $PSScriptRoot 'export_plants.py'), '--', (Join-Path $Art 'plants'), $cache) 'export-plants'
}
$jobs | ForEach-Object { Wait-Tool $_ }
}

if ($Only -in 'all', 'modes') {
  # The modes' songs and the game's own songs for maps and menus aren't in Git. A list beside them says how they sound now, so older ones are made again. Another processor may round differently, that's why a note remembers what was already made.
  $music = Join-Path $Art 'sound\music'
  foreach ($set in @{ List = 'mode-songs'; From = 'tide', 'trip', 'trip_lands' }, @{ List = 'own-songs'; From = 'recorded', 'own_songs' }) {
    $list = Join-Path $music "$($set.List).sha256"; $note = Join-Path $cache "$($set.List).txt"
    $now = (Get-FileHash $list).Hash
    $songs = @(Get-Content $list | Where-Object { $_ } | ForEach-Object { $sum, $name = $_ -split '\s+', 2; [pscustomobject]@{ Sum = $sum; File = Join-Path $music $name.TrimStart('*') } })
    $gone = @($songs | Where-Object { -not (Test-Path $_.File) })
    if (-not $gone -and (Test-Path $note) -and (Get-Content $note -Raw).Trim() -eq $now) { continue }
    if ($gone -or ($songs | Where-Object { (Get-FileHash $_.File).Hash -ne $_.Sum })) {
      Write-Host "Making the songs of $($set.List)..."
      $workers = $env:WORKERS; $env:WORKERS = '4'
      try { foreach ($song in $set.From) { & $(if ($env:WB_PYTHON) { $env:WB_PYTHON } else { 'python' }) -X utf8 (Join-Path $Art "sound\source\$song.py"); if ($LASTEXITCODE) { throw "$song.py failed. The songs need Python with numpy, scipy and numba (WB_PYTHON says which one), and recorded.py fetches its instruments once, 330 MB." } } }
      finally { $env:WORKERS = $workers }
      $gone = @($songs | Where-Object { -not (Test-Path $_.File) })
      if ($gone) { throw "These songs are still missing: $($gone.File -join ', ')" }
    }
    Set-Content $note $now
  }
}

$stages = @{ all = 'materials,plants,car,cars,driver,drivers,meshes,crowd,enemies,round,haze,screens,trip_pictures,trip_models,trip_lands,sounds,effects,map,tide,tidemerged,tidemarks'; modes = 'screens,trip_pictures,trip_models,trip_lands,sounds,tide,tidemerged,tidemarks'; tide = 'tide,tidemerged'; round = 'crowd,enemies,round,haze,screens,sounds'; screens = 'screens,sounds'; effects = 'effects'; map = 'materials,plants,meshes,map'; plants = 'materials,plants,map'; car = 'car'; cars = 'cars,driver'; driver = 'driver'; drivers = 'drivers'; look = 'materials,map' }[$Only]
# Generated copies of the driver point at each other, so start those from nothing.
foreach ($pair in @('driver', 'Driver'), @('drivers', 'Drivers')) {
  $old = Join-Path $Game "Content\Art\$($pair[1])"
  if ($pair[0] -in ($stages -split ',') -and (Test-Path $old)) { Remove-Item $old -Recurse -Force }
}
Write-Host "Building Unreal content ($stages)..."
Build-Content $Engine $Art $stages 'ImportArt'
if ($Only -in 'all', 'modes') {
  # Road Trip's level, with its ground, ice and water. It uses the coast's light and the paints from above.
  Write-Host "Building Road Trip's level..."
  $log = Join-Path $Game 'Saved\Logs\BuildBlank.log'
  if (Test-Path $log) { Remove-Item $log }
  Wait-Tool (Start-Tool "$Engine\Engine\Binaries\Win64\UnrealEditor-Cmd.exe" @($Project, "-ExecutePythonScript=$(Join-Path $PSScriptRoot 'build_blank.py')", '-ini:Engine:[/Script/EngineSettings.GameMapsSettings]:EditorStartupMap=/Engine/Maps/Entry', '-unattended', '-nosplash', '-RenderOffscreen', '-nosound', "-abslog=$log") 'build-blank')
  # An older level may still lie there, so the log has to be clean too.
  if (-not (Test-Path (Join-Path $Game 'Content\Maps\Blank.umap')) -or (Select-String -LiteralPath $log -Pattern 'LogPython: Error' -Quiet)) { throw "Road Trip's level wasn't built. See $log" }
  # Trees between the camera and the car fade. That needs the materials from before to know how, so content from an older import learns it here.
  if ($Only -eq 'modes' -and -not (Test-Path (Join-Path $Game 'Content\Art\Materials\MPC_TreeFade.uasset'))) { Build-Alone 'build_tree_fade.py' 'TreeFade' 'tree fade' }
  # Towers in the modes wear the same joined paints, and a thinned copy of them for when one stands in front of the car.
  if (Test-Path (Join-Path $Game 'Content\Art\TowerSkins')) {
    $skins = $env:WB_SKINS; $env:WB_SKINS = 'paints'
    try { Build-Alone 'build_tower_skins.py' 'TowerSkins' 'tower skins' } finally { $env:WB_SKINS = $skins }
    & (Join-Path $PSScriptRoot 'Import-TowerFade.ps1') -Engine $Engine
  } else { Write-Host "No joined towers here yet, so their paints were left alone. Tools\build_tower_skins.py makes them." }
}
Write-Host 'Done.'
