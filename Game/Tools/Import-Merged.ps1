<#
.SYNOPSIS
  Rebuilds the merged towers from the art: models, movements and what the car bumps into. Import-Art.ps1 has to have run once before.
.PARAMETER Anew
  Imports everything again, not only what is new. For when the import itself has changed.
.EXAMPLE
  .\Import-Merged.ps1                         # everything that changed
  .\Import-Merged.ps1 -Step export            # only one of: export (Blender), bake (Python), import (Unreal), one (Unreal: the same towers with one paint each and two more versions for far away)
  .\Import-Merged.ps1 -Files slushie-machine  # exports only this model again, then bakes and imports all
#>
param([ValidateSet('all', 'export', 'bake', 'import', 'one')][string]$Step = 'all', [string]$Art, [string]$Blender = 'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe', [string]$Engine = $env:UE_ROOT, [string[]]$Files = @(), [switch]$Anew)
$ErrorActionPreference = 'Stop'
. (Join-Path $PSScriptRoot 'Common.ps1')
if (-not $Art) { $Art = Join-Path $PSScriptRoot '..\..\art' }
$Art = (Resolve-Path $Art).Path
$cache = Join-Path $Game 'ArtCache'; $glb = Join-Path $cache 'merged\glb'
New-Item -ItemType Directory -Force $glb | Out-Null
if ($Step -in 'all', 'export') {
  Wait-Tool (Start-Tool $Blender (@('-b', '--factory-startup', '-t', '2', '--python-exit-code', '1', '-P', (Join-Path $PSScriptRoot 'export_merged.py'), '--', $Art, $glb) + $Files) 'export-merged')
  Export-BigMoves $Blender $Art -ForTowers | ForEach-Object { Copy-Item $_.FullName $glb -Force }
  Get-Content (Join-Path $Game 'Saved\Logs\export-merged.out.txt') | Select-String '^MERGED' | ForEach-Object { $_.Line }
}
if ($Step -in 'all', 'bake') {
  python -X utf8 (Join-Path $PSScriptRoot 'bake_merged.py') $glb (Join-Path $cache 'merged\baked'); if ($LASTEXITCODE) { throw 'Could not bake the merged towers.' }
}
if ($Step -in 'all', 'import', 'one') {
  $env:WB_ANEW = if ($Anew) { '1' } else { '' }
  $env:WB_MERGED = ''
  $Engine = Find-Engine $Engine
  $env:WB_ART = $Art
  # The towers with one paint are made from the imported ones, so they always follow.
  $jobs = @(@{ Script = 'build_merged.py'; Log = 'ImportMerged'; Good = 'WB: OK merged$' }, @{ Script = 'build_merged_one.py'; Log = 'ImportMergedOne'; Good = 'WB: OK merged one' })
  if ($Step -eq 'one') { $jobs = @($jobs[1]) }
  foreach ($job in $jobs) {
    $log = Join-Path $Game "Saved\Logs\$($job.Log).log"
    if (Test-Path $log) { Remove-Item $log }
    $p = Start-Tool "$Engine\Engine\Binaries\Win64\UnrealEditor-Cmd.exe" @($Project, "-ExecutePythonScript=$(Join-Path $PSScriptRoot $job.Script)", '-ini:Engine:[/Script/EngineSettings.GameMapsSettings]:EditorStartupMap=/Engine/Maps/Entry', '-unattended', '-nosplash', '-RenderOffscreen', '-nosound', "-abslog=$log") "$($job.Log)-content"
    $p.Process.WaitForExit()
    if (-not (Test-Path $log)) { throw "Unreal didn't start. See $($p.Log)" }
    $lines = @(Get-Content $log | Select-String 'WB:|LogPython: Error' | ForEach-Object { $_.Line }); $lines
    if (-not ($lines -match $job.Good)) { throw "Not finished. See $log" }
  }
}
Write-Host 'Done.'
