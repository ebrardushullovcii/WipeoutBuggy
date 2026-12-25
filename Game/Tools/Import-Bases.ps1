<#
.SYNOPSIS
  Brings what towers stand on where it's steep from art/tower-bases into the game. Import-Art.ps1 has to have run once before. Touches nothing else.
.PARAMETER Anew
  Imports everything again, not only what is new. For when the import itself has changed.
.EXAMPLE
  .\Import-Bases.ps1               # everything
  .\Import-Bases.ps1 -Step import  # only one of: export (Blender), import (Unreal)
#>
param([ValidateSet('all', 'export', 'import')][string]$Step = 'all', [string]$Art, [string]$Blender = 'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe', [string]$Engine = $env:UE_ROOT, [switch]$Anew)
$ErrorActionPreference = 'Stop'
. (Join-Path $PSScriptRoot 'Common.ps1')
if (-not $Art) { $Art = Join-Path $PSScriptRoot '..\..\art' }
$Art = (Resolve-Path $Art).Path
$glb = Join-Path $Game 'ArtCache\bases'
if ($Step -in 'all', 'export') {
  New-Item -ItemType Directory -Force $glb | Out-Null
  Wait-Tool (Start-Tool $Blender @('-b', '--factory-startup', '-t', '2', '--python-exit-code', '1', '-P', (Join-Path $PSScriptRoot 'export_bases.py'), '--', $Art, $glb) 'export-bases')
  Get-Content (Join-Path $Game 'Saved\Logs\export-bases.out.txt') | Select-String '^BASES' | ForEach-Object { $_.Line }
}
if ($Step -in 'all', 'import') {
  $env:WB_ANEW = if ($Anew) { '1' } else { '' }
  if (-not (Test-Path (Join-Path $glb 'bases.json'))) { throw "Nothing exported yet in $glb. Run it with -Step export first, or copy the folder over from a computer that has Blender." }
  # The same as Build-Content in Common.ps1, but with a script of its own.
  $Engine = Find-Engine $Engine
  $env:WB_ART = $Art
  $log = Join-Path $Game 'Saved\Logs\ImportBases.log'
  if (Test-Path $log) { Remove-Item $log }
  $p = Start-Tool "$Engine\Engine\Binaries\Win64\UnrealEditor-Cmd.exe" @($Project, "-ExecutePythonScript=$(Join-Path $PSScriptRoot 'build_bases.py')", '-ini:Engine:[/Script/EngineSettings.GameMapsSettings]:EditorStartupMap=/Engine/Maps/Entry', '-unattended', '-nosplash', '-RenderOffscreen', '-nosound', "-abslog=$log") 'ImportBases-content'
  $p.Process.WaitForExit()
  if (-not (Test-Path $log)) { throw "Unreal didn't start. See $($p.Log)" }
  $lines = @(Get-Content $log | Select-String 'WB:|LogPython: Error' | ForEach-Object { $_.Line })
  $lines
  if (-not ($lines -match 'WB: OK bases')) { throw "Not finished. See $log" }
}
Write-Host 'Done.'
