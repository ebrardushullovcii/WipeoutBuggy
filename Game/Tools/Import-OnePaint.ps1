<#
.SYNOPSIS
  Makes the versions with one paint, which the F1 menu can switch to. Import-Art.ps1 has to have run once before. Needs no Blender and changes nothing that's already there.
.PARAMETER Only
  What to make, comma separated: car, plants, tank, ground.
.PARAMETER NoNanite
  Leaves the buggy an ordinary model, so both ways can be compared.
.PARAMETER Python
  A Python with numpy and Pillow.
.EXAMPLE
  .\Import-OnePaint.ps1 -Only car
#>
param([string]$Only = 'car,plants,tank,ground', [switch]$NoNanite, [string]$Python = 'python', [string]$Engine = $env:UE_ROOT)
$ErrorActionPreference = 'Stop'
. (Join-Path $PSScriptRoot 'Common.ps1')
$names = @($Only.Split(',').Trim())
if ($names -contains 'car') {
  $car = Join-Path $Game 'ArtCache\car'
  if (-not (Test-Path (Join-Path $car 'Body.glb'))) { throw "The buggy's exported files aren't in $car. Copy them from a computer that has Blender." }
  & $Python (Join-Path $PSScriptRoot 'one_paint.py') $car (Join-Path $Game 'ArtCache\car-one')
  if ($LASTEXITCODE) { throw 'one_paint.py stopped. It needs numpy and Pillow.' }
}
$Engine = Find-Engine $Engine
$env:WB_ART = (Resolve-Path (Join-Path $PSScriptRoot '..\..\art')).Path
$env:WB_ONE = $names -join ','; $env:WB_ONE_NANITE = if ($NoNanite) { '0' } else { '1' }
$log = Join-Path $Game 'Saved\Logs\ImportOnePaint.log'
if (Test-Path $log) { Remove-Item $log }
$p = Start-Tool "$Engine\Engine\Binaries\Win64\UnrealEditor-Cmd.exe" @($Project, "-ExecutePythonScript=$(Join-Path $PSScriptRoot 'build_one_paint.py')", '-unattended', '-nosplash', '-RenderOffscreen', '-nosound', "-abslog=$log") 'ImportOnePaint-content'
$p.Process.WaitForExit()
if (-not (Test-Path $log)) { throw "Unreal didn't start. See $($p.Log)" }
$lines = @(Get-Content $log | Select-String 'WB:|LogPython: Error' | ForEach-Object { $_.Line })
$lines
foreach ($n in $names) { if (-not ($lines -match "WB: OK one paint $n")) { throw "$n isn't finished. See $log" } }
Write-Host 'Done.'
