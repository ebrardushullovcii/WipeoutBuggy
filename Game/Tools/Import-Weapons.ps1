<#
.SYNOPSIS
  Rebuilds the models, movements and sounds of the car's weapons and the loot from the art. Import-Art.ps1 has to have run once before.
.EXAMPLE
  .\Import-Weapons.ps1               # everything that changed
  .\Import-Weapons.ps1 -Step export  # only one of: export (Blender), bake (Python), import (Unreal)
#>
param([ValidateSet('all', 'export', 'bake', 'import')][string]$Step = 'all', [string]$Art, [string]$Blender = 'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe', [string]$Engine = $env:UE_ROOT, [string[]]$Files = @(), [string]$Stages = 'weapons,sounds')
$ErrorActionPreference = 'Stop'
. (Join-Path $PSScriptRoot 'Common.ps1')
if (-not $Art) { $Art = Join-Path $PSScriptRoot '..\..\art' }
$Art = (Resolve-Path $Art).Path
$cache = Join-Path $Game 'ArtCache'; $glb = Join-Path $cache 'weapons\glb'
New-Item -ItemType Directory -Force $glb | Out-Null
if ($Step -in 'all', 'export') {
  Wait-Tool (Start-Tool $Blender (@('-b', '--factory-startup', '-t', '2', '--python-exit-code', '1', '-P', (Join-Path $PSScriptRoot 'export_weapons.py'), '--', $Art, $glb) + $Files) 'export-weapons')
  Get-Content (Join-Path $Game 'Saved\Logs\export-weapons.out.txt') | Select-String '^WEAPONS' | ForEach-Object { $_.Line }
}
if ($Step -in 'all', 'bake') {
  python -X utf8 (Join-Path $PSScriptRoot 'bake_props.py') $glb (Join-Path $cache 'weapons\baked'); if ($LASTEXITCODE) { throw 'Could not bake the weapons.' }
  python -X utf8 (Join-Path $PSScriptRoot 'bake_reactions.py') $cache $Art $glb; if ($LASTEXITCODE) { throw 'Could not bake the reactions.' }
}
if ($Step -in 'all', 'import') {
  $Engine = Find-Engine $Engine
  $env:WB_ART = $Art; $env:WB_STAGES = $Stages
  $log = Join-Path $Game 'Saved\Logs\ImportWeapons.log'
  # Starts in an empty level. Opening the whole coast first would take several GB of memory for nothing.
  $p = Start-Tool "$Engine\Engine\Binaries\Win64\UnrealEditor-Cmd.exe" @($Project, "-ExecutePythonScript=$(Join-Path $PSScriptRoot 'build_content.py')", '-ini:Engine:[/Script/EngineSettings.GameMapsSettings]:EditorStartupMap=/Engine/Maps/Entry', '-unattended', '-nosplash', '-RenderOffscreen', '-nosound', "-abslog=$log") 'weapons-content'
  $p.Process.WaitForExit()
  $lines = Get-Content $log | Select-String 'WB:|LogPython: Error'
  $lines | ForEach-Object { $_.Line }
  if ($lines -match 'FAILED' -or -not ($lines -match 'WB: OK')) { throw "Import failed. See $log" }
}
Write-Host 'Done.'
