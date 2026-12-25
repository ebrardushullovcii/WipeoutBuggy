<#
.SYNOPSIS
  Gives the weapons, bosses, finds, items, cars, drivers and riders that are already imported their lighter versions for further away. Run it once, with the editor closed.
  New imports get theirs by themselves. It needs no Blender, and what has them already is left alone. See docs\speed-models.md.
.EXAMPLE
  .\Lighten-Models.ps1
  .\Lighten-Models.ps1 -Models Whale,StretchLimo   # only these, and anew. A folder means everything in it
#>
param([string[]]$Models = @(), [switch]$Anew, [string]$Engine = $env:UE_ROOT)
$ErrorActionPreference = 'Stop'
. (Join-Path $PSScriptRoot 'Common.ps1')
$Engine = Find-Engine $Engine; $log = Join-Path $Game 'Saved\Logs\LightenModels.log'
if (Test-Path $log) { Remove-Item $log }
$env:WB_MODELS = $Models -join ','; $env:WB_ANEW = if ($Anew) { '1' } else { '' }
$p = Start-Tool "$Engine\Engine\Binaries\Win64\UnrealEditor-Cmd.exe" @($Project, "-ExecutePythonScript=$(Join-Path $PSScriptRoot 'lighten_models.py')", '-unattended', '-nosplash', '-nullrhi', '-nosound', "-abslog=$log") 'LightenModels'
$p.Process.WaitForExit()
$env:WB_MODELS = ''; $env:WB_ANEW = ''
if (-not (Test-Path $log)) { throw "Unreal didn't start. See $($p.Log)" }
$lines = @(Get-Content $log | Select-String 'WB:|LogPython: Error' | ForEach-Object { $_.Line }); $lines
if (-not ($lines -match 'WB: OK lighter models')) { throw "Not finished. See $log" }
