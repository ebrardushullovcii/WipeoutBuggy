<#
.SYNOPSIS
  Rebuilds all game content from the private art repo. Run it again whenever the art changes.
.EXAMPLE
  .\Import-Art.ps1                 # everything
  .\Import-Art.ps1 -Only map       # just the map: export, meshes and level
  .\Import-Art.ps1 -Only look      # materials, light and level, without exporting or importing meshes
#>
param(
  [ValidateSet('all', 'map', 'car', 'driver', 'look')][string]$Only = 'all',
  [string]$Art = (Join-Path $PSScriptRoot '..\..\..\WipeoutBuggy-art'),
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
if ($Only -ne 'look' -and -not (Test-Path "$cache\noise.png")) {
  $jobs += Start-Tool $Blender @('-b', '--python-exit-code', '1', '-P', (Join-Path $PSScriptRoot 'make_noise.py'), '--', "$cache\noise.png") 'noise'
}
$jobs | ForEach-Object { Wait-Tool $_ }

$env:WB_STAGES = @{ all = 'materials,car,driver,meshes,map'; map = 'materials,meshes,map'; car = 'car'; driver = 'driver'; look = 'materials,map' }[$Only]
# Generated copies of the driver point at each other, so start those from nothing.
if ($env:WB_STAGES -match 'driver') {
  $old = Join-Path $Game 'Content\Art\Driver'
  if (Test-Path $old) { Remove-Item $old -Recurse -Force }
}
Write-Host "Building Unreal content ($env:WB_STAGES)..."
$log = Join-Path $Game 'Saved\Logs\ImportArt.log'
$p = Start-Tool "$Engine\Engine\Binaries\Win64\UnrealEditor-Cmd.exe" @($Project, "-ExecutePythonScript=$(Join-Path $PSScriptRoot 'build_content.py')", '-unattended', '-nosplash', '-RenderOffscreen', '-nosound', "-abslog=$log") 'content'
$p.Process.WaitForExit()
$lines = Get-Content $log | Select-String 'WB:|LogPython: Error'
$lines | ForEach-Object { $_.Line }
if ($lines -match 'FAILED' -or -not ($lines -match 'WB: OK')) { throw "Content build failed. See $log" }
Write-Host 'Done.'
