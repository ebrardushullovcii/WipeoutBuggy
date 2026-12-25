<#
.SYNOPSIS
  Brings the animals from art/wildlife into the game. Import-Art.ps1 has to have run once before. Touches nothing else.
.PARAMETER Anew
  Imports everything again, not only what is new. For when the import itself has changed.
.EXAMPLE
  .\Import-Wildlife.ps1               # everything
  .\Import-Wildlife.ps1 -Step import  # only one of: export (Blender), bake (Python), import (Unreal)
#>
param([ValidateSet('all', 'export', 'bake', 'import')][string]$Step = 'all', [string]$Art, [string]$Blender = 'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe', [string]$Engine = $env:UE_ROOT, [switch]$Anew)
$ErrorActionPreference = 'Stop'
. (Join-Path $PSScriptRoot 'Common.ps1')
if (-not $Art) { $Art = Join-Path $PSScriptRoot '..\..\art' }
$Art = (Resolve-Path $Art).Path
$animals = Join-Path $Art 'wildlife'; $baked = Join-Path $Game 'ArtCache\wildlife\baked'; $extra = Join-Path $Game 'ArtCache\wildlife\glb'
if ($Step -in 'all', 'export') {
  # The art's own export. It writes the GLB files beside the models and compares them with the originals.
  Wait-Tool (Start-Tool $Blender @('-b', '--factory-startup', '-t', '2', '--python-exit-code', '1', '-P', (Join-Path $animals 'export.py')) 'export-wildlife')
  Get-Content (Join-Path $Game 'Saved\Logs\export-wildlife.out.txt') | Select-String '^Round trip OK' | ForEach-Object { $_.Line }
  Wait-Tool (Start-Tool $Blender @('-b', '--factory-startup', '-t', '2', '--python-exit-code', '1', '-P', (Join-Path $PSScriptRoot 'export_wildlife.py'), '--', $Art, $extra) 'export-wildlife-more')
}
if ($Step -in 'all', 'bake') {
  New-Item -ItemType Directory -Force (Split-Path $baked) | Out-Null
  python -X utf8 (Join-Path $PSScriptRoot 'bake_wildlife.py') $animals $baked $extra; if ($LASTEXITCODE) { throw 'Could not bake the animals.' }
}
if ($Step -in 'all', 'import') {
  $env:WB_ANEW = if ($Anew) { '1' } else { '' }
  # The same as Build-Content in Common.ps1, but with a script of its own.
  $Engine = Find-Engine $Engine
  $env:WB_ART = $Art
  $log = Join-Path $Game 'Saved\Logs\ImportWildlife.log'
  if (Test-Path $log) { Remove-Item $log }
  $p = Start-Tool "$Engine\Engine\Binaries\Win64\UnrealEditor-Cmd.exe" @($Project, "-ExecutePythonScript=$(Join-Path $PSScriptRoot 'build_wildlife.py')", '-ini:Engine:[/Script/EngineSettings.GameMapsSettings]:EditorStartupMap=/Engine/Maps/Entry', '-unattended', '-nosplash', '-RenderOffscreen', '-nosound', "-abslog=$log") 'ImportWildlife-content'
  $p.Process.WaitForExit()
  if (-not (Test-Path $log)) { throw "Unreal didn't start. See $($p.Log)" }
  $lines = @(Get-Content $log | Select-String 'WB:|LogPython: Error' | ForEach-Object { $_.Line })
  $lines
  if (-not ($lines -match 'WB: OK wildlife')) { throw "Not finished. See $log" }
}
Write-Host 'Done.'
